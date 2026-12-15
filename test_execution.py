import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd

from study import features, rounded_percentages, run, simulate, weights


class Execution(unittest.TestCase):
    def setUp(self):
        dates = pd.bdate_range("2021-01-20", periods=14)
        self.p = pd.DataFrame(1.0, index=dates, columns=list("CSIG"))
        self.c = json.loads(Path("experiment.json").read_text())
        self.c.update(start="2021-01-25", average=2, momentum=2)

    def test_gate(self):
        bad = [0.333, 0.333, 0.334, 0]
        c = [1, 0, 0, 0]
        empty = self.p.iloc[:0]
        target = pd.DataFrame([bad], index=self.p.index[:1], columns=self.p.columns)
        for args in [(bad, empty, c), (c, empty, bad), (c, target, c)]:
            with self.assertRaises(ValueError):
                simulate(self.p, args[0], args[1], election=args[2])
        for w in [[0.5, 0.49, 0, 0], [0.5, 0.51, 0, 0], [0.500001, 0.499999, 0, 0]]:
            with self.assertRaises(ValueError):
                weights(w)
        weights([0.1 + 0.2, 0.7, 0, 0])
        self.p.iloc[1:, 0] = 1.05
        log = simulate(self.p, [0.5, 0, 0, 0.5], empty)
        self.assertAlmostEqual(log.risk.iloc[-1], 0.525 / 1.025)

    def test_rounding(self):
        for w, result in [
            ([1 / 3] * 3 + [0], [34, 33, 33, 0]),
            ([0.333, 0.333, 0.334, 0], [33, 33, 34, 0]),
            ([0, 0.005, 0.005, 0.99], [0, 1, 0, 99]),
        ]:
            pct = rounded_percentages(w)
            np.testing.assert_array_equal(pct, result)
            self.assertEqual(pct.sum(), 100)
            weights(pct / 100)

    def test_independent_election(self):
        self.c.update(monthly=500, election=[1, 0, 0, 0])
        self.p.loc["2021-02-02":, "C"] = 2
        with TemporaryDirectory() as d, patch("study.CACHE", Path(d)):
            report = run(self.p, self.c)
            self.assertEqual(report.loc["S", "terminal"], 11000)
            del self.c["election"]
            with self.assertRaises(ValueError):
                run(self.p, self.c)

    def test_lookbacks(self):
        for key in ("average", "momentum"):
            for bad in (-2, 0, True, False, np.bool_(True), 2.0, 1.5, None, "2"):
                config = {**self.c, key: bad}
                with self.assertRaises(ValueError):
                    features(self.p, config["average"], config["momentum"])
                with self.assertRaises(ValueError):
                    run(self.p, config)

    def test_prefix(self):
        self.p["C"] = np.arange(14) + 1.0
        other = self.p.copy()
        other.iloc[9:, 0] *= 7
        for lag in (1, 2, 5):
            pd.testing.assert_frame_equal(
                features(self.p, lag, lag).iloc[:9], features(other, lag, lag).iloc[:9]
            )
