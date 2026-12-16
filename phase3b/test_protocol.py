"""Synthetic clock, dependence and portfolio accounting checks."""

import unittest

import numpy as np
import pandas as pd

from .portfolio import NEUTRAL, book, matched_orders, orders_for, period_metrics
from .predictive import disjoint, weekly_interval, weekly_windows


def synthetic_nav(index):
    row = np.arange(len(index))
    return pd.DataFrame(
        {"C": 10 * 1.002**row, "S": 10 * 1.001**row, "I": 10.0, "G": 10.0},
        index=index,
    )


class TestProtocol(unittest.TestCase):
    def test_weekly_clock_and_cutoff(self):
        nav = synthetic_nav(pd.bdate_range("2007-09-01", "2008-03-31"))
        one = weekly_windows(nav, 1)
        two = weekly_windows(nav, 2)
        origin = one.origin.iloc[0]
        self.assertEqual(origin, pd.Timestamp("2008-01-07"))
        self.assertEqual(one.entry.iloc[0], origin + pd.offsets.BDay())
        self.assertEqual(two.entry.iloc[0], origin + pd.offsets.BDay(2))
        self.assertEqual(one.maturity.iloc[0], origin + pd.offsets.BDay(21))
        self.assertAlmostEqual(one.spread.iloc[0], 1.002**20 - 1.001**20)
        self.assertFalse(one.weak.any())
        self.assertTrue((one.maturity <= nav.index[-1]).all())
        selected = disjoint(one)
        self.assertTrue(
            (selected.entry.iloc[1:].to_numpy() >= selected.maturity.iloc[:-1].to_numpy()).all()
        )
        nav.index += pd.DateOffset(years=15)
        with self.assertRaises(ValueError):
            weekly_windows(nav, 1)

    def test_joint_bootstrap_with_gaps(self):
        weak = np.tile([True, False], 24)
        windows = pd.DataFrame(
            {"week": np.r_[np.arange(24), np.arange(26, 50)], "weak": weak, "spread": weak * 0.03}
        )
        for length in (8, 26):
            result = weekly_interval(windows, length, 31032, draws=289)
            self.assertEqual(result["valid_draws"], 289)
            np.testing.assert_allclose(result["bounds"], [0.03, 0.03])
        windows["weak"] = True
        self.assertEqual(weekly_interval(windows, 26, 31032, draws=289)["valid_draws"], 0)

    def test_trade_at_close_and_apply_monthly_quota(self):
        nav = synthetic_nav(pd.bdate_range("2008-05-01", periods=10))
        orders = orders_for(nav.index[[0, 1, 2, 9]], [0.4, 0.6, 0.4, 0.6])
        ledger, requests = book(nav, NEUTRAL, orders, 1)
        expected_pre_trade_s = 0.5 * 1.001 / 1.0015
        self.assertAlmostEqual(ledger["return"].iloc[1], 0.0015)
        self.assertAlmostEqual(ledger.opening_s.iloc[2], 0.4)
        self.assertAlmostEqual(ledger.turnover.iloc[1], abs(0.4 - expected_pre_trade_s))
        self.assertEqual([r[1] for r in requests], ["filled", "filled", "blocked", "out_of_range"])

    def test_exposure_match_honors_prior_year_embargo(self):
        index = pd.bdate_range("2005-01-03", "2007-01-03")
        candidate = pd.DataFrame({"opening_s": 0.375}, index=index)
        candidate.loc["2006":, "opening_s"] = 0.9
        final_five = index[index.year == 2005][-5:]
        candidate.loc[final_five, "opening_s"] = 1
        origins = index[~index.to_period("M").duplicated()]
        orders, targets = matched_orders(candidate, origins)
        self.assertEqual(targets[2005], 0.50)
        self.assertEqual(targets[2006], 0.38)
        np.testing.assert_allclose(orders.loc["2006", "S"], 0.38)

    def test_period_cagr_excludes_incoming_return_at_rebasing_close(self):
        ledger = pd.DataFrame(
            {
                "wealth": [10000, 10100, 10302],
                "return": [0.01, 0.01, 0.02],
                "opening_s": [0.5, 0.5, 0.5],
                "turnover": 0.0,
                "risk": 1.0,
                "trades": 0,
                "blocked": 0,
            },
            index=pd.to_datetime(["2007-12-31", "2008-01-02", "2008-01-03"]),
        )
        positive_months = pd.Series([True], index=pd.period_range("2008-01", periods=1, freq="M"))
        rebase = ledger.index[0]
        elapsed_days = (ledger.index[-1] - rebase).days
        expected_cagr = (10302 / 10000) ** (365.2425 / elapsed_days) - 1
        original = period_metrics(ledger, positive_months, 0.0302, [])
        ledger.loc[rebase, "return"] = 0.0
        self.assertEqual(original, period_metrics(ledger, positive_months, 0.0302, []))
        self.assertAlmostEqual(original["cagr"], expected_cagr)
