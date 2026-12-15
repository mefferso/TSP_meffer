import json
import unittest
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from acquire import validate
from artifact import ARTIFACT, load
from study import G, allowed, development, features, metrics, run, simulate
from validation import ablations, blocks, folds, holm, nested

C, S, I, _ = np.eye(4)


class Tests(unittest.TestCase):
    def setUp(self):
        self.p = pd.DataFrame(
            1.0, index=pd.bdate_range("2010-01-26", periods=10), columns=list("CSIG")
        )

    def orders(self, *targets):
        return pd.DataFrame(
            targets, index=self.p.index[: len(targets)], columns=self.p.columns
        )

    def test_delay(self):
        self.p.C = 2.0 ** np.arange(10)
        log = simulate(self.p, G, self.orders(C), delay=2, capital=1)
        self.assertEqual(log.wealth.iloc[-1], 128)
        self.assertEqual(log.trades.iloc[2], 1)
        with self.assertRaises(ValueError):
            simulate(self.p, G, self.orders(C), delay=0)

    def test_posting_month(self):
        log = simulate(self.p, G, self.orders(C, S, I, I, C, S, G))
        self.assertEqual(log.blocked.tolist()[:8], [0, 0, 0, 1, 0, 0, 1, 0])
        self.assertEqual(log.trades.sum(), 5)

    def test_boundary(self):
        self.assertTrue(allowed(pd.Timestamp("2008-04-30"), 2, C, S))
        day = pd.Timestamp("2008-05-01")
        self.assertFalse(allowed(day, 2, C, S))
        self.assertTrue(allowed(day, 2, C, 0.7 * C + 0.3 * G))
        self.assertFalse(allowed(day, 2, C, 0.7 * S + 0.3 * G))

    def test_cash(self):
        log = simulate(self.p, C, self.orders(), monthly=500)
        self.assertEqual(metrics(log)["CAGR"], 0)
        self.assertEqual(log.wealth.iloc[-1], 10500)

    def test_qc(self):
        for bad in [
            self.p.iloc[::-1],
            self.p * 0,
            self.p * np.nan,
            pd.concat([self.p, self.p]),
        ]:
            with self.assertRaises(ValueError):
                validate(bad)
        with self.assertRaises(ValueError):
            simulate(self.p, C, self.orders(C + S))

    def test_future(self):
        a = features(self.p, 2, 3)
        self.p.iloc[-1] = 9
        pd.testing.assert_frame_equal(a.iloc[:-1], features(self.p, 2, 3).iloc[:-1])
        self.p.index = pd.date_range("2021-12-29", periods=10)
        self.assertEqual(len(development(self.p)), 3)
        with self.assertRaises(ValueError):
            simulate(self.p, C, self.orders())
        with self.assertRaises(ValueError):
            list(folds(self.p.index, 1, 1, 1, 1))

    def test_quarantine(self):
        self.p.index = pd.date_range("2021-12-23", periods=10)
        for action in (
            lambda: development(self.p, "2022-01-02"),
            lambda: features(self.p, 2, 3),
            lambda: metrics(self.p),
            lambda: next(ablations(self.p)),
            lambda: next(blocks(self.p, 2)),
            lambda: next(blocks(np.arange(10), 2)),
            lambda: next(nested(self.p, [1], self.fail, {}, {})),
            lambda: features(self.p.iloc[::-1], 2, 3),
        ):
            with self.assertRaisesRegex(ValueError, "development|holdout"):
                action()

    def test_folds(self):
        idx = pd.date_range("2000", periods=80)
        for rolling in (True, False):
            splits = list(folds(idx, 20, 5, 5, 3, 2, rolling))
            self.assertEqual(len(splits[1][0]), 20 if rolling else 25)
            for a, b, c in splits:
                self.assertEqual((b.min() - a.max()).days, 6)
                self.assertEqual((c.min() - b.max()).days, 6)

        with self.assertRaises(ValueError):
            list(nested(pd.DataFrame(index=idx), [1, 2], self.fail, {}, {}))

    def test_inference(self):
        np.testing.assert_allclose(holm([0.01, 0.03, 0.02]), [0.03, 0.04, 0.04])
        self.assertEqual(len(list(ablations(self.p))), 5)
        sample = next(blocks(pd.Series(np.arange(10), index=self.p.index), 2))
        np.testing.assert_equal(
            sample, next(blocks(pd.Series(np.arange(10), index=self.p.index), 2))
        )
        np.testing.assert_equal(sample[1::2] - sample[::2], 1)

    @unittest.skipUnless(ARTIFACT.exists(), "run artifact.py first")
    def test_reference(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        with TemporaryDirectory() as folder, patch("study.CACHE", Path(folder)):
            actual = run(load(), json.loads(Path("experiment.json").read_text()))
        np.testing.assert_allclose(actual.loc["C", "terminal"], 56164.71506635)
        self.assertEqual(actual.loc["trend", "blocked"], 29)
        self.assertEqual(len(actual), 6)
        raw = actual.to_csv(float_format="%.8f").encode()
        self.assertEqual(
            sha256(raw).hexdigest(),
            "fd5ee50bd57205b0dedfaf6b6dbbd9aa66ca2fb070577a0b5e94cd568d2b44b6",
        )


class Acquisition(unittest.TestCase):
    def test_cache_and_incremental(self):
        from io import BytesIO
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from acquire import catalog, fetch

        entry = next(d for d in catalog() if d["id"] == "SPY")

        def payload(values):
            data = {
                "meta": {
                    "symbol": "SPY",
                    "dataGranularity": "1d",
                    "exchangeTimezoneName": "UTC",
                },
                "timestamp": [946857600 + 86400 * i for i in range(len(values))],
                "indicators": {
                    "quote": [{"close": values, "volume": values}],
                    "adjclose": [{"adjclose": values}],
                },
            }
            return BytesIO(json.dumps({"chart": {"result": [data]}}).encode())

        with (
            TemporaryDirectory() as folder,
            patch("acquire.CACHE", Path(folder)),
            patch(
                "acquire.urlopen",
                side_effect=[payload([1, 2]), payload([1, 2, 3]), payload([1, 9, 3])],
            ) as request,
        ):
            fetch(entry)
            fetch(entry)
            self.assertEqual(request.call_count, 1)
            self.assertEqual(len(fetch(entry, True)), 3)
            with self.assertRaises(ValueError):
                fetch(entry, True)
            self.assertEqual(fetch(entry).close.tolist(), [1, 2, 3])
            (Path(folder) / "SPY.csv").write_text(",close\n2000-01-03,9\n")
            with self.assertRaises(ValueError):
                fetch(entry)
