"""Synthetic checks for the frozen source and coverage rules."""

import hashlib
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from .qc import annual_usd_gross, archive, masks, origin_years, validate


def fixture():
    years = range(1870, 2021)
    return pd.DataFrame(
        {
            "iso": "USA",
            "country": "USA",
            "year": years,
            "eq_dp": 0.04,
            "eq_tr": 0.08,
            "xrusd": 1.0,
            "eq_dp_interp": np.nan,
            "eq_tr_interp": np.nan,
            "eq_capgain_interp": np.nan,
        }
    )


class TestJSTQC(unittest.TestCase):
    def test_checksum_rejects_source_drift_before_cache_publish(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.write_bytes(b"edition receipt")
            cache = root / "cache"
            cache.mkdir()
            spec = {
                "filename": "edition",
                "bytes": len(b"edition receipt"),
                "sha256": hashlib.sha256(b"edition receipt").hexdigest(),
                "url": source.as_uri(),
            }
            path = archive(cache, spec, fetch=True)
            self.assertEqual(archive(cache, spec, fetch=False), path)
            path.write_bytes(b"edition changed")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                archive(cache, spec, fetch=True)
            self.assertEqual(path.read_bytes(), b"edition changed")
            path.unlink()
            source.write_bytes(b"edition changed")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                archive(cache, spec, fetch=True)
            self.assertEqual(list(cache.iterdir()), [])

    def test_currency_conversion_uses_previous_over_current_quote(self):
        local = pd.Series([0.2, 0.2, 0.0, 0.2])
        current = pd.Series([2.4, 1.6, 1.0, 2.0])
        previous = pd.Series([2.0, 2.0, 1.0, np.nan])
        result = annual_usd_gross(local, current, previous)
        np.testing.assert_allclose(result, [1.0, 1.5, 1.0, np.nan])

    def test_reject_quarantined_and_duplicate_keys(self):
        frame = fixture()
        frame.loc[frame.index[-1], "year"] = 2022
        with self.assertRaisesRegex(ValueError, "cutoff"):
            validate(frame, 2020)
        frame = fixture()
        with self.assertRaisesRegex(ValueError, "country-year"):
            validate(pd.concat([frame, frame.iloc[:1]]), 2020)

    def test_strict_valuation_warmup_counts_only_before_lagged_year(self):
        frame = fixture()
        frame.loc[frame.year.lt(1926), "eq_dp"] = np.nan
        base = masks(validate(frame.copy(), 2020), 5)
        self.assertFalse(base["valuation_eligible"].loc[1946, "USA"])
        self.assertTrue(base["valuation_eligible"].loc[1947, "USA"])
        frame.loc[frame.year.eq(1926), "eq_dp_interp"] = 1
        strict = masks(validate(frame, 2020), 5, strict=True)
        self.assertFalse(strict["valuation_eligible"].loc[1947, "USA"])
        self.assertTrue(strict["valuation_eligible"].loc[1948, "USA"])

    def test_maturity_embargo_and_closure(self):
        frame = fixture()
        frame.loc[frame.year.lt(1941), "eq_tr"] = np.nan
        frame.loc[frame.year.eq(1948), "eq_tr_interp"] = 1
        panel = validate(frame, 2020)
        base = masks(panel, 5)
        strict = masks(panel, 5, strict=True)
        self.assertFalse(base["benchmark_eligible"].loc[1945, "USA"])
        self.assertTrue(base["benchmark_eligible"].loc[1946, "USA"])
        self.assertTrue(base["matched"].loc[1946, "USA"])
        self.assertTrue(base["closure_outcome"].loc[1946, "USA"])
        self.assertFalse(strict["matched"].loc[1946, "USA"])
        self.assertTrue(strict["matched"].loc[1951, "USA"])
        for missing_year, column in ((1951, "xrusd"), (1953, "xrusd"), (1953, "eq_tr")):
            with self.subTest(year=missing_year, column=column):
                incomplete = panel.copy()
                incomplete.loc[("USA", missing_year), column] = np.nan
                self.assertFalse(masks(incomplete, 5)["matched"].loc[1951, "USA"])

    def test_fixed_calendar(self):
        five = list(origin_years(2020, 5))
        ten = list(origin_years(2020, 10))
        self.assertEqual((five[0], five[-1], len(five)), (1946, 2011, 14))
        self.assertEqual((ten[0], ten[-1], len(ten)), (1946, 2006, 13))
