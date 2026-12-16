import unittest
from datetime import date

import numpy as np
import pandas as pd

from .data import TRIALS, features, major, panel
from .qc import add
from .run import ALPHA, draws, groups, predict, score


class TestProxy(unittest.TestCase):
    def setUp(self):
        idx = pd.date_range("1950-01-02", periods=420, freq="D")
        self.p = pd.DataFrame(
            0.0,
            index=idx[idx.weekday != 6],
            columns=["market", "bill", "large", "small", "curve"],
        )
        self.p.curve = np.arange(len(self.p))

    def test_clock(self):
        p = self.p
        a = panel(p, features(p), 20, 1, 0)
        t = a.t.iloc[0]
        p.iloc[t + 21, 0] = -0.05
        b = panel(p, features(p), 20, 1, 0)
        self.assertEqual(b.y.iloc[0], 1)
        self.assertEqual(b.hit.iloc[0], t + 21)
        self.assertTrue(b.prior[b.t <= t + 21].isna().all())
        self.assertEqual(b.curve.iloc[0], t - 7)
        self.assertEqual(b.origin.dt.weekday.max(), 0)
        self.assertEqual(panel(p, features(p), 20, 2, 1).curve.iloc[0], t - 8)
        p.iloc[t + 21, 0] = 0
        p.iloc[t + 1, 0] = -0.1
        self.assertEqual(panel(p, features(p), 20, 1, 0).y.iloc[0], 0)

    def test_quarantine(self):
        rows = {}
        for year in (2003, 2022):
            add(rows, date(year, 1, 1), ["bad"], ["x"])
        self.assertFalse(rows)
        self.p.index = self.p.index + pd.DateOffset(years=54)
        with self.assertRaises(ValueError):
            panel(self.p, features(self.p), 20, 1, 0)

    def test_cluster(self):
        a, b = groups(
            [np.arange(15) < 3, (np.arange(15) >= 2) & (np.arange(15) < 6)], 15
        )
        self.assertEqual(a, [(0, 6)])
        self.assertEqual(b, [(6, 11), (11, 15)])
        np.testing.assert_allclose(draws(np.ones(57)), 1)
        self.assertEqual(len(TRIALS), 11)
        self.assertAlmostEqual(ALPHA * len(TRIALS), 0.05)

    def test_resets(self):
        v = np.array([100, 70, 85, 70, 60])
        self.assertEqual(major(v, False)["declines"], 2)
        self.assertEqual(major(v, True)["declines"], 1)

    def test_train_only(self):
        a = pd.DataFrame(
            {"excess": np.linspace(-0.1, 0.1, 200), "vol": np.linspace(-5, -3, 200)}
        )
        b = a.iloc[:10].copy()
        p = predict(a, b, "dist", ["vol"])
        b.excess = 999
        np.testing.assert_allclose(p, predict(a, b, "dist", ["vol"]))
        self.assertTrue((np.diff(p, axis=1) >= 0).all())
        self.assertTrue((score(np.zeros(len(b)), p) >= 0).all())
