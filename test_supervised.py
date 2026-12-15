"""Synthetic acceptance controls based on Dom's #4 counterexample."""

import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd

import artifact
from study import development
from supervised import Window, _build, _fit, _folds, evaluate
from validation import nested


class Temporal(unittest.TestCase):
    def setUp(self):
        ix = pd.bdate_range(end="2022-01-12", periods=104)
        self.archive = pd.DataFrame(
            {k: np.arange(len(ix)) + 100.0 for k in "CSIG"}, index=ix
        )
        self.p = development(self.archive)
        self.dates = self.p.index
        self.rows = _build(self.p, 3, 2, 1, 4)
        self.config = {
            "average": 3,
            "momentum": 2,
            "delay": 1,
            "holding": 4,
            "inner": Window(15, 3, 3, 1),
            "outer": Window(45, 5, 5, 2),
            "penalties": [0.1, 1.0],
        }

    def test_dom_mutation(self):
        changed = self.archive.copy()
        changed.loc["2022":] *= 2

        def score(frame):
            data = artifact._select(frame.to_csv().encode())
            expected = self.p.to_csv().encode()
            self.assertEqual(data, expected)
            dates = b"\n".join(r[:10] for r in expected.splitlines()[1:])
            with TemporaryDirectory() as d:
                path = Path(d) / "dev.csv"
                path.write_bytes(data)
                with patch.multiple(
                    artifact,
                    ARTIFACT=path,
                    CONTENT=sha256(expected).hexdigest(),
                    CALENDAR=sha256(dates).hexdigest(),
                ):
                    return evaluate(**self.config)

        left = score(self.archive)
        self.assertGreater(len(left), 1)
        self.assertEqual(left, score(changed))

    def test_untrusted_horizon(self):
        with self.assertRaises(ValueError):
            nested(self.p.C.to_frame("y"), [0], self.fail, {}, {"horizon": 1})
        for key in ("inner", "outer"):
            with self.assertRaises(ValueError):
                evaluate(**{**self.config, key: {"horizon": 1}})
        with self.assertRaises(ValueError):
            list(_folds(self.rows, self.dates, self.config["outer"], 1, 1))

    def test_metadata(self):
        for name in ("origin", "available", "entry", "maturity"):
            for broken in (self.rows.drop(columns=name), self.rows.copy()):
                if name in broken:
                    broken.loc[broken.index[-1], name] = pd.NaT
                with self.assertRaises(ValueError):
                    list(_folds(broken, self.dates, self.config["outer"], 1, 4))
            forged = self.rows.copy()
            forged.loc[forged.index[0], name] = self.dates[12]
            with self.assertRaises(ValueError):
                list(_folds(forged, self.dates, self.config["outer"], 1, 4))
        bad = self.rows.copy()
        bad.loc[bad.index[-1], "maturity"] = pd.Timestamp("2022-01-01")
        with self.assertRaises(ValueError):
            list(_folds(bad, self.dates, self.config["outer"], 1, 4))

    def test_delay_and_censoring(self):
        for delay in (1, 3, 5):
            rows = _build(self.p, 3, 2, delay, 4)
            self.assertEqual(rows.index[-1], self.dates[-1 - delay - 4])
            self.assertEqual(rows.maturity.iloc[-1], self.dates[-1])
            self.assertEqual(rows.available.iloc[0], self.dates[3])
            self.assertEqual(rows.entry.iloc[0], self.dates[2 + delay])
            self.assertAlmostEqual(rows.y.iloc[0], (106 + delay) / (102 + delay) - 1)
        with self.assertRaises(ValueError):
            _build(self.archive, 3, 2, 1, 4)
        for d, h in [(0, 1), (1, 0), (1, 100), (True, 2)]:
            with self.assertRaises(ValueError):
                _build(self.p, 3, 2, d, h)

    def test_both_levels(self):
        def check(pool, w):
            parts = list(_folds(pool, self.dates, w, 1, 4))
            self.assertTrue(parts)
            for a, b, c in parts:
                for left, right in ((a, b), (b, c)):
                    last = self.dates.get_loc(left.maturity.max())
                    first = self.dates.get_loc(right.index.min())
                    self.assertEqual(first - last, w.embargo + 1)
            return parts

        for train, _, _ in check(self.rows, self.config["outer"]):
            pool = train.loc[train.maturity <= train.index[-1]]
            for _, _, test in check(pool, self.config["inner"]):
                self.assertLessEqual(test.maturity.max(), train.index[-1])
        a, b, _ = check(self.rows, Window(15, 3, 3, 0, True))[0]
        self.assertLess(a.maturity.max(), b.index.min())
        self.assertEqual(self.rows.maturity.iloc[len(a)], b.index.min())

    def test_train_only(self):
        a, _, _ = next(_folds(self.rows, self.dates, self.config["outer"], 1, 4))
        other = self.p.copy()
        other.loc[other.index > a.maturity.max(), "C"] *= 12
        b = _build(other, 3, 2, 1, 4).loc[a.index]
        for x, y in zip(_fit(a, 1.0), _fit(b, 1.0), strict=True):
            np.testing.assert_array_equal(x, y)
        np.testing.assert_allclose(_fit(a, 1.0)[0], a[["trend", "momentum"]].mean())

    @unittest.skipUnless(artifact.ARTIFACT.exists(), "run artifact.py first")
    def test_pinned_calendar(self):
        raw = artifact.ARTIFACT.read_bytes()
        lines = raw.splitlines(keepends=True)
        with self.assertRaisesRegex(ValueError, "posting session"):
            artifact.verify(b"".join(lines[:10] + lines[11:]))
        with self.assertRaisesRegex(ValueError, "checksum"):
            artifact.verify(raw.replace(b"Date", b"DATE", 1))
        p = artifact.load().loc["2005":]
        self.assertEqual(len(p), 4248)
        self.assertEqual(p.index[-1], pd.Timestamp("2021-12-31"))
