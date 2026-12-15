"""No licensed data or historical model fits. Synthetic session tests."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd

from phase2b.forecast import panel
from phase2c.run import gates, matched, run, verify
from phase2c.sources import H, L, T, V, align, endpoint, fetch, normalize


class ExternalClock(unittest.TestCase):
    def setUp(self):
        self.nav = pd.bdate_range("2010-01-04", periods=130)
        self.s = pd.Series(np.arange(130) + 1.0, index=self.nav)

    def test_approval_before_io(self):
        with (
            patch("phase2c.sources.urlopen") as mock,
            patch("phase2c.run.artifact.load") as nav,
        ):
            with self.assertRaises(PermissionError):
                fetch("VIX")
            with self.assertRaises(PermissionError):
                run()
            mock.assert_not_called()
            nav.assert_not_called()

    def test_date_gate(self):
        from hashlib import sha256

        from phase2c.sources import SRC

        raw = (
            b"DATE,CLOSE\n06/02/2003,9\n06/11/2004,11\n10/05/2012,12\n01/05/2022,bad\n"
        )
        expected = b"date,close\n2003-06-02,9.0000000000\n2004-06-11,11.0000000000\n2012-10-05,12.0000000000\n"
        with patch.dict(SRC["VIX"], qc_sha256=sha256(expected).hexdigest()):
            self.assertEqual(normalize(raw, "VIX").tolist(), [12])
            with self.assertRaises(ValueError):
                normalize(raw.replace(b",12", b",13"), "VIX")

    def test_missing_vs_holiday(self):
        nav = self.nav
        s = {"VIX": self.s.drop(nav[99])}
        bad, r = endpoint(nav, 100, nav, 1, ["VIX"], s)
        self.assertTrue(np.isnan(bad[0]))
        self.assertEqual(r[-1], "VIX_missing")
        ok, r = endpoint(nav, 100, nav.delete(99), 1, ["VIX"], s)
        self.assertEqual(ok, [99])
        self.assertEqual(r[2], 2)
        self.assertEqual(endpoint(nav, 100, nav[:95], 1, ["VIX"], s)[1][-1], "stale")
        self.assertEqual(endpoint(nav, 100, nav[:96], 1, ["VIX"], s)[1][-1], "ok")

    def test_credit_endpoints(self):
        nav = self.nav
        for lag in (1, 2):
            x, r = align(
                nav,
                np.array([100]),
                "B",
                lag,
                {"SIFMA_US": nav},
                {"BAA10Y": self.s**2, "AAA10Y": self.s},
            )
            self.assertEqual(r.observed.tolist(), [nav[100 - lag], nav[37 - lag]])
            z = 101 - lag
            self.assertEqual(x[L].iloc[0], z * z - z)
            self.assertEqual(x[H].iloc[0], z * z - z - (z - 63) ** 2 + (z - 63))
        x, _ = align(
            nav,
            np.array([100]),
            "B",
            1,
            {"SIFMA_US": nav},
            {"BAA10Y": self.s, "AAA10Y": self.s.drop(nav[36])},
        )
        self.assertTrue(pd.isna(x[H].iloc[0]))
        self.assertEqual(x[L].iloc[0], 0)

    def test_same_session_and_launch(self):
        nav = self.nav
        s = {"VIX": self.s, "VIX3M": self.s.drop(nav[99]) * 2}
        for name in ("A", "D"):
            x, _ = align(nav, np.array([100]), name, 1, {"XNYS": nav}, s)
            if name == "D":
                self.assertTrue(x.isna().all().all())
            else:
                self.assertEqual(x[V].item(), np.log(100))
        x, _ = align(nav, np.array([100]), "D", 2, {"XNYS": nav}, s)
        self.assertEqual(x[T].item(), np.log(0.5))
        ix = pd.bdate_range("2009-09-14", periods=10)
        x, _ = align(
            ix,
            np.array([4, 5]),
            "D",
            1,
            {"XNYS": ix},
            {k: pd.Series(2.0, index=ix) for k in s},
        )
        self.assertTrue(pd.isna(x[T].iloc[0]))
        self.assertEqual(x[T].iloc[1], 0)

    def test_open_during_tsp_closure(self):
        nav = self.nav.delete(99)
        values, r = endpoint(nav, 99, self.nav, 1, ["VIX"], {"VIX": self.s})
        self.assertEqual(values, [100])
        self.assertEqual(r[2], 1)


class Matched(unittest.TestCase):
    def test_folds_and_gates(self):
        rng = np.random.default_rng(22)
        dates = pd.bdate_range("2003-06-02", "2021-12-31")
        p = pd.DataFrame(
            {"C": 100 * np.exp(rng.normal(0, 0.012, len(dates)).cumsum()), "G": 100.0},
            index=dates,
        )
        a = panel(p)
        x = pd.DataFrame(
            {V: rng.normal(size=len(a)), T: rng.normal(size=len(a))}, index=a.origin
        )
        x.loc[:"2009-09-17", T] = np.nan
        x.loc[x.index[-24], T] = np.nan
        f, log, coverage, ok = matched(a, x, "D")
        self.assertNotIn(x.index[-24], f.origin.tolist())
        self.assertTrue(coverage.reason.eq("see_endpoints").any())
        outer = log.query("stage=='outer'")
        self.assertTrue((outer.last_m + 5 < outer.boundary).all())
        self.assertTrue((outer.last_inner_m + 5 < outer.boundary).all())
        self.assertTrue((outer.groupby("year").train_n.nunique() == 1).all())
        self.assertEqual(set(outer.model), {"vol", "nav", "level", "external"})
        ref = f.assign(C=f.nav)
        summary, scores, bins, _ = verify(f, "D", ref, ok)
        self.assertEqual(summary["reference"], "level")
        self.assertAlmostEqual(summary["same_dates_nav"], summary["refit_nav"])
        self.assertGreaterEqual(bins.n.min(), 20)
        self.assertTrue(scores.n.eq(len(f)).all())
        rows = pd.DataFrame(
            [
                {
                    **summary,
                    "family": family,
                    "setting": setting,
                    "episodes": 16,
                    "p": 0.01,
                }
                for family in "ABCD"
                for setting in ("primary", "delay", "source")
            ]
        )
        result = gates(rows)
        self.assertTrue(result.decision.eq("inconclusive").all())
        np.testing.assert_allclose(result.holm, 0.04)
        from phase2c.charts import render

        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            result.to_csv(dest / "ranked.csv", index=False)
            pd.concat(
                [bins.assign(family=k, setting="primary") for k in "ABCD"]
            ).to_csv(dest / "bins.csv", index=False)
            render(dest)
            self.assertTrue((dest / "calibration.png").exists())
