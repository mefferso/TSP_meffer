import unittest

import numpy as np
import pandas as pd

from phase2c_free.run import CAL, OUT, align


class TestFree(unittest.TestCase):
    def test_no_release_day_or_fallback(self):
        t = np.array([CAL.get_loc("2020-06-08")])
        s = pd.Series(1.0, index=CAL)
        s.loc["2020-06-04"] = np.nan
        x, r = align(CAL, t, s, 2)
        self.assertEqual(r.iloc[0].assumed_release, pd.Timestamp("2020-06-05"))
        self.assertTrue(x.isna().all().all())
        self.assertEqual(r.iloc[1].observation, CAL[t[0] - 65])

    def test_receipts(self):
        r = pd.read_csv(OUT / "endpoints.csv")
        f = pd.read_csv(OUT / "forecasts.csv")
        self.assertTrue(
            ((r.observation < r.assumed_release) & (r.assumed_release < r.cutoff)).all()
        )
        self.assertTrue(
            ((f.maturity < "2022-01-01") & (f.prior_maturity < f.origin)).all()
        )
        self.assertFalse(f.duplicated(["setting", "origin"]).any())
        paired = f.merge(r, on=["setting", "origin"])
        self.assertEqual(len(paired), 2 * len(f))
        self.assertTrue(paired.reason.eq("ok").all())
        fits = pd.read_csv(OUT / "fits.csv")
        self.assertTrue((fits.last_m + 5 < fits.boundary).all())
        for row in pd.read_csv(OUT / "summary.csv").itertuples():
            z = f[f.setting == row.setting]
            self.assertEqual(len(z), row.n)
            self.assertEqual(z.y.sum(), row.events)

            def ll(p, z=z):
                p = p.clip(0.01, 0.99)
                return -(z.y * np.log(p) + (1 - z.y) * np.log1p(-p)).mean()

            self.assertAlmostEqual(ll(z.nav) - ll(z.external), row.gain)
