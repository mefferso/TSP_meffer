"""Phase 1.5 independent audit. Run from pinned checkout root with PYTHONPATH=.
No actual observations after 2021 enter any return calculation here.
Optional calendar check: pip install exchange_calendars==4.13.1.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from study import development, features
from validation import ablations, blocks, folds, holm, nested


def synthetic():
    # Intentional negative controls: assert these failures at 4efa032, not desired behavior.
    x = pd.DataFrame({"C": np.arange(100, 200, dtype=float)}, index=pd.bdate_range("2018-01-01", periods=100))
    y = x.copy()
    y.iloc[2, 0] += 100
    a, b = (features(z, 3, -2).momentum.iloc[0] for z in (x, y))
    assert a != b
    assert (features(x, 3, 0).momentum == 0).all()
    print("Negative-lookback counterexample:", a, b)
    ix = pd.bdate_range(end="2022-01-12", periods=104)
    p = pd.Series(np.arange(len(ix)) + 100., index=ix)
    q = p.copy()
    q.loc["2022":] *= 2
    inner = dict(train=15, valid=3, test=3, horizon=1)
    outer = dict(train=45, valid=5, test=5, horizon=1)

    def labels(z):
        return development((z.shift(-5) / z - 1).to_frame("y"))

    def result(z):
        return list(nested(labels(z), [0], lambda _, a, b: b.y.mean(), inner, outer))[-1][-1]

    assert not np.isclose(result(p), result(q))
    print("Synthetic final score after changing only quarantined inputs:", result(p), result(q))
    dev = labels(p).index
    a, b, c = next(folds(dev, **outer))
    crossing = [sum(dev.get_loc(o) + 5 >= dev.get_loc(right[0]) for o in left)
                for left, right in ((a, b), (b, c))]
    assert crossing == [4, 4]
    print("Label crossings at first train/validation and validation/test boundaries:", crossing)
    frame = pd.DataFrame(np.arange(40).reshape(10, 4), index=ix[:10], columns=list("CSIG"))
    sample = next(blocks(frame[["C", "S"]], 4, draws=1, seed=99))
    assert (sample[:, 1] - sample[:, 0] == 1).all()
    assert all(np.diff(sample[i:i+4, 0]).tolist() == [4]*3 for i in (0, 4))
    np.testing.assert_allclose(holm([.04, .001, .2, .04]), [.12, .004, .2, .12])
    assert [len(v.columns) for _, v in ablations(frame)] == [4, 3, 3, 3, 3]
    print("Paired contiguous blocks, Holm order/ties, and ablation shape: PASS")


def reconciliation(path, calendar):
    p = pd.read_csv(path, index_col=0, parse_dates=True)
    ix = p.index
    assert ix.is_monotonic_increasing and ix.is_unique
    print("Archive metadata only:", len(ix), ix[0].date(), ix[-1].date())
    if calendar:
        import exchange_calendars as ec
        sessions = ec.get_calendar("XNYS", start=ix.min(), end=ix.max()).sessions
        absent = sessions.difference(ix)
        oct2 = {pd.Timestamp(f"{y}-10-01") + pd.DateOffset(weekday=0) + pd.Timedelta(days=7)
                for y in range(ix[0].year, ix[-1].year + 1)}
        vet = set()
        for y in range(ix[0].year, ix[-1].year + 1):
            d = pd.Timestamp(f"{y}-11-11")
            if d.dayofweek != 5:
                vet.add(d + pd.Timedelta(days=int(d.dayofweek == 6)))
        other = set(absent) - oct2 - vet
        print("XNYS sessions, absent, unexpected, October/Veterans, other:",
              len(sessions), len(absent), len(ix.difference(sessions)),
              len(set(absent) & oct2), len(set(absent) & vet), sorted(d.date() for d in other))
    p = development(p)
    assert p.index[-1] == pd.Timestamp("2021-12-31")
    # FRTIB December 2021 performance review, TSP Net Returns table: C/S/I/G.
    ref = {1:[28.68,12.45,11.45,1.38], 3:[26.02,23.80,13.87,1.53],
           5:[18.44,15.27,9.90,1.96], 10:[16.57,15.06,8.38,1.93]}
    for n, official in ref.items():
        actual = 100 * ((p.iloc[-1] / p.loc[:str(2021-n)].iloc[-1])**(1/n) - 1)
        delta_bp = 100 * (actual[list("CSIG")].to_numpy() - official)
        assert (np.abs(delta_bp) < 0.5).all()
        print(n, "years: mirror %", actual.round(5).to_dict(), "delta bp C/S/I/G", delta_bp.round(3))
    dec = 100 * (p.iloc[-1] / p.loc[:"2021-11"].iloc[-1] - 1)
    np.testing.assert_allclose(dec[list("CSI")], [4.48,.58,5.10], rtol=0, atol=.005)
    print("December 2021 reconciliation:", dec[list("CSI")].round(5).to_dict())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", type=Path)
    ap.add_argument("--calendar", action="store_true")
    args = ap.parse_args()
    synthetic()
    if args.prices:
        reconciliation(args.prices, args.calendar)
