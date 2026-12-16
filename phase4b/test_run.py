"""Synthetic checks for the accepted JST R6 scoring rules."""

import unittest

import numpy as np
import pandas as pd

from .qc import masks, validate
from .run import (
    calendar_interval, concordance, decision, evaluate_windows, influence, ranked_inputs,
)
from .test_qc import fixture


class TestJSTScoring(unittest.TestCase):
    def test_lagged_yield_matured_benchmark_and_fx_path(self):
        frame = fixture()
        year = frame.year
        frame.loc[year.eq(1945), "eq_dp"] = 0.12
        frame.loc[year.eq(1946), "eq_dp"] = 0.90
        frame.loc[year.lt(1941), "eq_tr"] = np.nan
        frame.loc[year.between(1941, 1945), "eq_tr"] = 0.01
        frame.loc[year.eq(1946), "eq_tr"] = 2.0
        frame.loc[year.between(1947, 1951), "eq_tr"] = 0.15
        alternate = frame.assign(iso="AUS", country="Australia")
        alternate.loc[year.le(1946), "xrusd"] = 2.0
        alternate.loc[year.gt(1946), "xrusd"] = 2.5
        alternate.loc[year.eq(1947), "eq_tr_interp"] = 1
        panel = validate(pd.concat([frame, alternate], ignore_index=True), 2020)
        valuation, history, outcome, matched = ranked_inputs(panel, 5)
        self.assertAlmostEqual(valuation.loc[1946, "AUS"], 0.08)
        self.assertAlmostEqual(history.loc[1946, "AUS"], 1.01**5 - 1)
        self.assertAlmostEqual(outcome.loc[1946, "AUS"], 1.15**5 * 2 / 2.5 - 1)
        self.assertTrue(matched.loc[1946, "AUS"])
        self.assertFalse(ranked_inputs(panel, 5, True)[-1].loc[1946, "AUS"])
        self.assertTrue(matched.equals(masks(panel, 5)["matched"]))

    def test_ties_and_constant_forecast(self):
        self.assertEqual(concordance(np.array([0, 0, 1]), np.array([0, 1, 2])), 5 / 6)
        self.assertEqual(concordance(np.array([0, 0, 0]), np.array([0, 1, 2])), 0.5)
        self.assertEqual(concordance(np.array([0, 1, 2]), np.array([2, 1, 0])), 0)
        self.assertEqual(concordance(np.array([0, 1, 2]), np.array([1, 1, 1])), 0.5)

    def test_matched_pairs_and_equal_weight_per_calendar_window(self):
        columns = list("ABCDEFG")
        index = [1946, 1951, *range(1956, 2012, 5)]
        outcome = pd.DataFrame([np.arange(7)] * len(index), columns=columns, index=index)
        value = outcome.copy()
        value.loc[1951] = -value.loc[1951]
        history = outcome * 0
        allowed = outcome.lt(0)
        allowed.loc[1946, columns[:6]] = True
        allowed.loc[1951] = True
        result = evaluate_windows((value, history, outcome, allowed), 5)
        self.assertEqual(result["scored_calendar_windows"], 2)
        self.assertEqual(result["nominal_matched_country_windows"], 13)
        self.assertEqual(result["unordered_pairs"], 36)
        self.assertEqual(result["equal_window_means"]["paired_difference"], 0)
        self.assertEqual(influence(result)["range"], [-0.5, 0.5])

    def test_bootstrap_keeps_fixed_calendar_blocks_and_pool_weights(self):
        rows = [
            {"origin": 1946, "scored": True, "paired_difference": 0.0},
            {"origin": 1951, "scored": True, "paired_difference": 0.6},
            {"origin": 1956, "scored": False},
            {"origin": 1961, "scored": True, "paired_difference": -0.3},
            {"origin": 1966, "scored": False},
            {"origin": 1971, "scored": False},
        ]
        result = calendar_interval(rows, draws=200)
        self.assertEqual(result["block_window_counts"], {1946: 2, 1956: 1})
        np.testing.assert_allclose(result["interval_95"], [-0.3, 0.3])

    def test_effect_floor_and_minimum_support(self):
        panel = {"scored_calendar_windows": 12}
        for bounds, disposition in (
            ([0.05, 0.09], "supported"), ([0.02, 0.05], "inconclusive"),
            ([-0.15, 0.049], "unsupported")
        ):
            with self.subTest(bounds=bounds):
                result = decision(panel, {"interval_95": bounds, "scored_blocks": 6})
                self.assertEqual(result["disposition"], disposition)
                self.assertEqual(result["advances"], disposition == "supported")
        self.assertEqual(
            decision(panel, {"interval_95": [-0.15, 0.049], "scored_blocks": 5})["disposition"],
            "inconclusive",
        )
