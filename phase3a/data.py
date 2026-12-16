import json
from pathlib import Path

import numpy as np
import pandas as pd

from phase2b.verify import episodes, nonoverlap

from . import qc

PRIVATE = Path("private3a")
OUT = Path(__file__).parent / "results"
FEATURES = [
    "r20",
    "r63",
    "r252",
    "fraction",
    "delta",
    "vol",
    "down",
    "depth",
    "duration",
    "size",
]
Q = np.array([0.1, 0.5, 0.9])
TRIALS = (
    [("event", 20)]
    + [(k, h) for h in (20, 5, 60) for k in ("positive", "mean", "dist")]
    + [("curve", 20)]
)


def load():
    PRIVATE.mkdir(exist_ok=True)
    pins = json.loads(OUT.with_name("pins.json").read_text())
    files = {}
    for key, info in pins.items():
        path = PRIVATE / (key + ".zip")
        qc.fetch(info["url"], path)
        if qc.hashfile(path) != info["bytes_sha256"]:
            raise ValueError("snapshot changed " + key)
        files[key] = path
    b = qc.board_sdmx(
        files["BOARD_H15"], "H15", {"long": "RIFLGFCY10_N.B", "short": "RIFLGFCY02_N.B"}
    )[0]
    rates = pd.DataFrame({k: qc.col(v, k) for k, v in b.items()}, dtype=float)
    rates.index = pd.to_datetime(rates.index)
    for prefix in ("", "FIZ_"):
        u = qc.ff(files[prefix + "US"], "US")[0]["factors"]
        s = qc.ff(files[prefix + "US_SIZE"], "US_SIZE")[0]["vw"]
        if list(u[1]) != list(s[1]):
            raise ValueError("calendar")
        p = (
            pd.DataFrame(
                {
                    k: qc.col(block, k)
                    for block, k in [
                        (u, "Mkt-RF"),
                        (u, "RF"),
                        (s, "Hi 30"),
                        (s, "Lo 30"),
                    ]
                },
                dtype=float,
            )
            / 100
        )
        p.index = pd.to_datetime(p.index)
        p.columns = ["market", "bill", "large", "small"]
        p.market += p.bill
        if (
            len(p) != len(u[1])
            or p.isna().any().any()
            or (p <= -1).any().any()
            or p.index.max().year > 2002
        ):
            raise ValueError("invalid returns")
        p["curve"] = rates.long - rates.short
        p.to_pickle(PRIVATE / (prefix + "panel.pkl"))


def features(p):
    l = np.log1p(p.market)
    x = pd.DataFrame(index=p.index)
    for h in [20, 63, 252]:
        x["r" + str(h)] = l.rolling(h).sum()
    x["fraction"] = (l > 0).rolling(63).mean()
    x["delta"] = x.r20.diff(20)
    for name, v in [("vol", l), ("down", l.clip(upper=0))]:
        x[name] = np.log(np.sqrt(v.pow(2).rolling(20).mean()).clip(lower=1e-6))
    c = l.cumsum()
    x["depth"] = 1 - np.exp(c - c.rolling(252).max())
    x["duration"] = c.rolling(252).apply(lambda a: a[::-1].argmax(), raw=True)
    x["size"] = (np.log1p(p.large) - np.log1p(p.small)).rolling(63).sum()
    x["curve"] = p.curve.shift(7)
    return x


def panel(p, x, h, delay, lag):
    idx = p.index
    if idx.max().year > 2002 or not idx.is_monotonic_increasing or not idx.is_unique:
        raise ValueError("clock")
    t = np.flatnonzero(~idx.isocalendar().duplicated(["year", "week"]))
    t = t[(t >= 252) & (t + delay + h < len(p))]
    e = t + delay
    m = e + h
    a = x.iloc[t - lag].reset_index(drop=True).copy()
    a["t"], a["e"], a["m"] = t, e, m
    a["origin"], a["year"], a["end"] = idx[t], idx[t].year, idx[m].year
    c = (1 + p.drop(columns="curve")).cumprod()

    def gross(v):
        v = v.to_numpy()
        return v[m] / v[e]

    a["excess"] = gross(c.market) - gross(c.bill)
    a["relative"] = gross(c.large) - gross(c.small)
    if h == 20:
        v = c.market.to_numpy()
        hits = v[e[:, None] + np.arange(1, 21)] <= v[e, None] * 0.95
        a["y"] = hits.any(1).astype(int)
        a["hit"] = np.where(a.y, e + 1 + hits.argmax(1), -1)
        j = m.searchsorted(t - lag) - 1
        a["prior"] = np.where(j >= 0, a.y.to_numpy()[j], np.nan)
    return a


def panels():
    for setting in ["core", "entry", "legacy", "lag", "early"]:
        p = pd.read_pickle(
            PRIVATE / ("FIZ_panel.pkl" if setting == "legacy" else "panel.pkl")
        )
        early = setting == "early"
        p = p.loc[:"1962"] if early else p.loc["1963":]
        x = features(p)
        frames = {
            h: panel(p, x, h, 1 + int(setting == "entry"), int(setting == "lag"))
            for h in (5, 20, 60)
        }
        for kind, h in TRIALS:
            if early and kind == "curve":
                continue
            cols = FEATURES + ({"event": ["prior"], "curve": ["curve"]}.get(kind, []))
            a = frames[h].dropna(subset=cols)
            for era, start, stop in (
                [("stress", 1937, 1962)]
                if early
                else [
                    ("discovery", 1980 if kind == "curve" else 1973, 1989),
                    ("confirmation", 1990, 2002),
                ]
            ):
                splits = []
                for yr in range(start, stop + 1):
                    cut = p.index.searchsorted(pd.Timestamp(yr, 1, 1))
                    train = a[a.m + 5 < cut]
                    test = a[(a.year == yr) & (a.end == yr)]
                    if len(train) < 150 or test.empty:
                        raise ValueError((setting, kind, yr, len(train)))
                    if (
                        kind in ["event", "positive", "curve"]
                        and (train.y if kind == "event" else train.excess > 0).nunique()
                        != 2
                    ):
                        raise ValueError("single class")
                    splits.append((train, test))
                yield {"setting": setting, "era": era, "kind": kind, "h": h}, splits


def support(z, kind):
    b = nonoverlap(z)
    pos = (b.excess > 0).sum()
    out = {
        "n": len(z),
        "effective": len(b),
        "positive_nonoverlap": pos,
        "supported": len(b) >= 50
        and (kind not in ("positive", "curve") or min(pos, len(b) - pos) >= 20),
    }
    if kind == "event":
        masks, quiet = episodes(z, 20)
        out.update(
            events=z.y.sum(),
            episodes=len(masks),
            quiet=quiet,
            supported=len(masks) >= 20 and quiet >= 30,
        )
    return out


def major(v, ath):
    peak = low = v[0]
    starts = []
    active = False
    for i, c in enumerate(v):
        if not active:
            peak = max(peak, c)
            if c <= 0.85 * peak:
                active = True
                low = c
                starts.append((i, peak))
        else:
            low = min(low, c)
            if c >= (peak if ath else low * 1.2):
                peak = c
                active = False
    full = [v[i + 1 : i + 253].max() >= p for i, p in starts if i + 252 < len(v)]
    return {"declines": len(starts), "complete": len(full), "recovered": sum(full)}


def audit():
    OUT.mkdir(exist_ok=True)
    rows = []
    sizes = []
    for meta, splits in panels():
        z = pd.concat([test for _, test in splits])
        rows.append(
            {
                **meta,
                **support(z, meta["kind"]),
                "min_train": min(len(a) for a, _ in splits),
            }
        )
        if (
            meta["kind"] == "mean"
            and meta["h"] == 20
            and meta["setting"] in ["core", "early"]
        ):
            for up, g in z.groupby(z.r63 > 0):
                sizes.append(
                    {
                        "era": meta["era"],
                        "up": up,
                        "n": len(g),
                        "effective": len(nonoverlap(g)),
                        "large_minus_small": g.relative.mean(),
                    }
                )
    pd.DataFrame(rows).to_csv(OUT / "support.csv", index=False)
    pd.DataFrame(sizes).to_csv(OUT / "size.csv", index=False)
    rows = []
    for vintage in ["", "FIZ_"]:
        p = pd.read_pickle(PRIVATE / (vintage + "panel.pkl"))
        for start, end in [
            ("1926", "1962"),
            ("1963", "1972"),
            ("1973", "1989"),
            ("1990", "2002"),
        ]:
            a = p.loc[start:end]
            for ath in [False, True]:
                rows.append(
                    dict(
                        vintage=vintage or "current",
                        first=a.index.min(),
                        last=a.index.max(),
                        sessions=len(a),
                        saturdays=sum(a.index.weekday == 5),
                        max_gap=a.index.to_series().diff().dt.days.max(),
                        curve=a.curve.count(),
                        ath=ath,
                        **major((1 + a.market).cumprod().to_numpy(), ath),
                    )
                )
    pd.DataFrame(rows).to_csv(OUT / "coverage.csv", index=False)


if __name__ == "__main__":
    load()
    audit()
