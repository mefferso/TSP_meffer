"""Regression checks on the authorized NAV file and aggregate outputs."""

import unittest
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

import artifact
from phase2a.paths import CHECKSUM, CONTROLS, TRIALS, execute, matches, plans, schedule
from phase2a.run import OUT, bootstrap, decide, summarize


@unittest.skipUnless(artifact.ARTIFACT.exists(), "requires development artifact")
class NavTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = artifact.load()
        cls.targets = plans(cls.p)

    def test_prefix(self):
        prior = plans(self.p.loc[:"2011"])
        for name, (_, orders) in prior.items():
            pd.testing.assert_frame_equal(orders, self.targets[name][1].loc[:"2011"])

    def test_targets(self):
        self.assertEqual(set(self.targets), set(CONTROLS + TRIALS + ["combo"]))
        for _, orders in self.targets.values():
            np.testing.assert_allclose(orders.sum(axis=1), 1)
            np.testing.assert_allclose(100 * orders, (100 * orders).round())
        self.assertTrue(set(self.targets["grad"][1].C) == {0, 0.25, 0.5, 0.75, 1})
        d = self.targets["grad"][1].index[42]
        hist = self.p.loc[:d]
        expected = np.mean(
            [
                hist.C.iloc[-1] / hist.C.iloc[-1 - h]
                > hist.G.iloc[-1] / hist.G.iloc[-1 - h]
                for h in (21, 63, 126, 252)
            ]
        )
        self.assertEqual(self.targets["grad"][1].loc[d, "C"], expected)
        prior = hist.C.iloc[:-1].resample("ME").last()
        self.assertEqual(
            self.targets["Faber"][1].loc[d, "C"],
            float(prior.iloc[-1] > prior.iloc[-10:].mean()),
        )

    def test_order_filters(self):
        x = pd.Series(
            [0.25, 0.75, 0.5, 0, 0.75, 0], index=pd.bdate_range("2017-04-03", periods=6)
        )
        self.assertEqual(list(schedule(x, "band")), list(x.index[[1, 3, 4, 5]]))
        self.assertEqual(list(schedule(x, "budget")), list(x.index[[0]]))
        x.iloc[0] = 1
        self.assertEqual(list(schedule(x, "budget")), list(x.index[[0, 2]]))

    def test_embargo(self):
        ix = self.p.loc["2005":].index
        a = pd.DataFrame({"risk": 0.4}, index=ix)
        start = ix.searchsorted("2008-01-01")
        a.iloc[start - 6 :] = 0.9
        plan, t = matches(a)
        self.assertEqual(t[2008], 40)
        self.assertGreater(t[2009], 40)
        self.assertEqual(plan[1].index.min(), ix[start])

    def test_accounting(self):
        p = self.p.loc["2005":]
        log = execute(p, self.targets["gradDaily"], 1)
        m = summarize(log, p, 2008)
        self.assertEqual(m["blocked"], 1560)
        self.assertEqual(m["denied"], 1560)
        self.assertAlmostEqual(
            m["terminal"],
            10000 * log.wealth.iloc[-1] / log.loc[:"2007"].wealth.iloc[-1],
        )
        self.assertGreater(m["missed_after_denial"], 0)

    def test_bootstrap(self):
        r = self.p.C.pct_change().dropna().iloc[:100]
        b = bootstrap(pd.DataFrame({"a": r, "b": r}), 1, draws=20)
        np.testing.assert_array_equal(b.a, b.b)
        self.assertGreater(b.a.std(), 0)

    def test_gate(self):
        row = {
            k: 0.005
            for k in [
                "edge",
                "secondary_edge",
                "delay",
                "short",
                "long",
                "no_crisis",
                "no_best",
                "rolling_median",
            ]
        }
        row.update(eras_won=2, dd_gain=0.2)
        self.assertEqual(decide(row, "grad")[0], "advance")
        row["no_best"] = 0
        self.assertEqual(decide(row, "grad"), ("risk_only", "no_best"))

    def test_publication(self):
        self.assertEqual(sha256(Path("results.csv").read_bytes()).hexdigest(), CHECKSUM)
        ledger = pd.read_csv(OUT / "ledger.csv").set_index("name")
        self.assertEqual(ledger.loc["combo", "decision"], "skipped")
        paths = pd.read_csv(OUT / "performance.csv")
        self.assertEqual(len(paths), 154)
        self.assertFalse(paths.duplicated(["name", "start", "variant"]).any())
        for n in TRIALS:
            self.assertEqual(
                set(paths[paths.name == n].variant), {"base", "delay", "short", "long"}
            )
            self.assertEqual(decide(ledger.loc[n], n)[0], ledger.loc[n, "decision"])
