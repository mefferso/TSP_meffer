"""Synthetic checks only. No historical artifact required."""

import unittest

import numpy as np
import pandas as pd
from scipy.special import expit

from phase2b.forecast import (
    base,
    design,
    fit,
    loss,
    origins,
    panel,
    quantile_fit,
    receipts,
    recovery,
    split,
)
from phase2b.verify import (
    calibration,
    discrimination,
    episodes,
    indices,
    nonoverlap,
    reliability,
)


class Clock(unittest.TestCase):
    def setUp(self):
        ix = pd.bdate_range("2003-06-02", "2021-12-31").difference(
            pd.to_datetime(["2012-01-02", "2012-01-03"])
        )
        self.p = pd.DataFrame(100.0, index=ix, columns=["C", "G"])
        self.t = ix.get_loc("2012-01-04")

    def test_clock(self):
        p, t = self.p, self.t
        self.assertIn(t, origins(p))
        p.iloc[t + 2, 0] = 95
        a = panel(p)
        b = panel(p, delay=2)
        first = a[a.t == t].iloc[0]
        self.assertEqual(first.m, t + 21)
        self.assertEqual(first.hit, t + 2)
        self.assertEqual(first.y, 1)
        self.assertEqual(b.loc[b.t == t, "y"].item(), 0)
        self.assertEqual(a.loc[a.t > t].iloc[0].prior, 0)
        self.assertTrue((a.m < len(p)).all())
        self.assertTrue((a.dropna().prior_maturity < a.dropna().origin).all())
        self.assertEqual(a.loc[a.t > t + 21].iloc[0].prior, 1)
        with self.assertRaises(ValueError):
            receipts(p, np.array([len(p) - 20]), 1, 20)

    def test_split(self):
        a = panel(self.p)
        a.loc[a.year == 2011, "m"] = self.t - 5
        train, test = split(a, 2012)
        self.assertFalse((train.year == 2011).any())
        self.assertTrue((test.maturity.dt.year == 2012).all())
        self.assertLess(train.m.max() + 5, test.t.min())

    def test_quarantine(self):
        self.p.loc[pd.Timestamp("2022-01-01")] = 100
        with self.assertRaises(ValueError):
            panel(self.p)

    def test_recovery(self):
        p, t = self.p, self.t
        p.iloc[t : t + 50, 0] = 90
        p.iloc[t + 3, 0] = 95
        p.iloc[t + 4, 0] = 80
        p.iloc[t + 60 :, 0] = 89
        a = recovery(p)
        self.assertEqual(a.outcome.tolist(), [1, 0])
        self.assertGreater(a.t.iloc[1], a.m.iloc[0])

    def test_episode_merging(self):
        f = pd.DataFrame(
            {
                "e": [0, 3, 6, 11, 16, 21, 26],
                "m": [5, 8, 11, 16, 21, 26, 31],
                "hit": [2, 7, 10, 12, -1, -1, 29],
                "y": [1, 1, 1, 1, 0, 0, 1],
            }
        )
        masks, quiet = episodes(f, 5)
        self.assertEqual([m.sum() for m in masks], [4, 1])
        self.assertEqual(quiet, 2)
        self.assertTrue((np.diff(nonoverlap(f).e) >= 5).all())


class Scores(unittest.TestCase):
    def test_fit(self):
        x = np.column_stack([np.ones(8), np.arange(8.0) - 3.5])
        y = np.array([0, 0, 0, 1, 0, 1, 1, 1])
        p, status = fit(x, y, x, 1)
        self.assertEqual(status, "ok")
        b = np.linalg.lstsq(x, np.log(p / (1 - p)), rcond=None)[0]
        np.testing.assert_allclose(x.T @ (p - y) / 8 + [0, b[1]], 0, atol=1e-8)
        pred, status = fit(x, y * 0, x, 1)
        self.assertEqual(status, "one_class")
        np.testing.assert_allclose(pred, base(y * 0))

    def test_quantiles_and_scaling(self):
        x = pd.DataFrame({"v": [1.0, 2.0, 3.0]})
        a, b = design(x, x * 100, ["v"])
        self.assertAlmostEqual(a[:, 1].mean(), 0)
        self.assertGreater(b[:, 1].min(), 50)
        np.testing.assert_allclose(
            quantile_fit(a, np.array([1, 2, 3]), a, 0.5), [1, 2, 3]
        )

    def test_scores(self):
        y = np.array([0, 1, 0, 1])
        np.testing.assert_allclose(loss(y, 1 - y), -np.log(0.01))
        np.testing.assert_allclose(discrimination(y, np.ones(4)), [0.5, 0.5])
        np.testing.assert_allclose(discrimination(y, y), [1, 1])
        self.assertEqual(reliability(y, y), [])
        q = np.linspace(0.01, 0.99, 101)
        bins = reliability(q > 0.5, q)
        self.assertEqual(sum(r[0] for r in bins), 101)
        self.assertGreaterEqual(min(r[0] for r in bins), 20)

    def test_calibration(self):
        y = np.r_[np.arange(10) < 2, np.arange(10) < 8].astype(float)
        q = np.repeat([0.2, 0.8], 10)
        np.testing.assert_allclose(calibration(y, q)[0], [0, 1], atol=1e-7)
        self.assertTrue(np.isnan(calibration(y, expit(y * 0))).all())

    def test_paired(self):
        idx = indices(100, 13)
        self.assertEqual(idx.shape, (5000, 100))
        self.assertTrue((np.diff(idx[:, :13], axis=1) == 1).all())


class PublishedForecasts(unittest.TestCase):
    """Check exported evidence independently of the fitting code."""

    @classmethod
    def setUpClass(cls):
        from phase2b.run import OUT

        cls.out = OUT
        cls.f = pd.read_csv(OUT / "forecasts.csv")
        cls.scores = pd.read_csv(OUT / "scores.csv")
        cls.fits = pd.read_csv(OUT / "fits.csv")

    def test_clocks(self):
        for tag, f in self.f.groupby("panel"):
            self.assertTrue((f.prior_maturity < f.origin).all())
            self.assertTrue((f.origin < f.available).all())
            self.assertTrue((f.available <= f.entry).all())
            self.assertTrue((f.e - f.t == (2 if tag == "delay" else 1)).all())
            self.assertTrue((f.m - f.e == (60 if tag == "severe" else 20)).all())
            self.assertTrue((f.origin.str[:4] == f.maturity.str[:4]).all())
            self.assertTrue((f.maturity < "2022-01-01").all())
            self.assertTrue(f.origin.is_unique)

    def test_scores_and_support(self):
        f = self.f.query("panel=='primary'")
        self.assertEqual((len(f), int(f.y.sum())), (478, 46))
        for row in self.scores.query("panel=='primary'").itertuples():
            p = f[row.model].clip(0.01, 0.99)
            self.assertAlmostEqual(((p - f.y) ** 2).mean(), row.brier)
            self.assertAlmostEqual(
                -(f.y * np.log(p) + (1 - f.y) * np.log1p(-p)).mean(), row.logloss
            )
        counts = pd.read_csv(self.out / "counts.csv").query("panel=='primary'").iloc[0]
        self.assertEqual((counts.episodes, counts.quiet), (16, 74))
        self.assertEqual(
            pd.read_csv(self.out / "decision.csv").verdict.item(), "inconclusive"
        )

    def test_asof_and_labels(self):
        import artifact

        if not artifact.ARTIFACT.exists():
            self.skipTest("requires authorized artifact")
        p = artifact.load()
        for row in self.fits.itertuples():
            self.assertLess(
                p.index.get_loc(row.last_maturity) + 5,
                p.index.get_loc(row.first_origin),
            )
        c = p.C.to_numpy()
        g = p.G.to_numpy()
        for row in self.f.itertuples():
            self.assertEqual(str(p.index[row.m].date()), row.maturity)
            self.assertAlmostEqual(
                c[row.m] / c[row.e] - g[row.m] / g[row.e], row.excess
            )
            if row.panel == "favorable":
                self.assertEqual(row.y, row.excess > 0.01)
            else:
                floor = 0.90 if row.panel == "severe" else 0.95
                self.assertEqual(
                    row.y, c[row.e + 1 : row.m + 1].min() <= c[row.e] * floor
                )

    def test_budget(self):
        self.assertEqual(len(self.fits), 4 * 3 * (13 * 3 + 10))
        self.assertTrue(self.fits.query("stage=='outer'").status.eq("ok").all())
        self.assertEqual(set(self.fits.query("status!='ok'").panel), {"severe"})
        self.assertEqual(set(self.fits.penalty), {0.1, 1, 10})
        for row in self.fits.query("stage=='outer' & model=='C'").itertuples():
            f = self.f.loc[(self.f.panel == row.panel) & (self.f.year == row.year)]
            np.testing.assert_allclose(f.A, (row.events + 0.5) / (row.n_train + 1))
            np.testing.assert_allclose(f.blend, (f.A + f.D) / 2)
