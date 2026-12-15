"""Calendar-only feasibility. No external observations, fitting or new outcomes."""

import pandas as pd

import artifact
from phase2b.forecast import origins
from phase2c.run import SETTINGS
from phase2c.sources import META, NEED, ROOT, SRC, calendars


def run():
    p = artifact.load()
    ix = p.index
    t = origins(p)
    cal = calendars()
    records = []
    for family, names in NEED.items():
        for setting, (lag, d) in SETTINGS.items():
            e = t + d
            m = e + 20
            reasons = []
            for j, i in enumerate(t):
                failures = []
                if m[0] >= i:
                    failures.append("no_mature_prior")
                if m[j] >= len(ix):
                    failures.append("right_censored")
                for n in names:
                    for k in [0, 63] if n in NEED["B"] else [0]:
                        src = cal[SRC[n]["calendar"]]
                        obs = src[src.searchsorted(ix[i - k]) - lag]
                        if obs < pd.Timestamp(SRC[n]["start"]):
                            failures.append(n + "_coverage")
                        elif i - k + 1 - ix.searchsorted(obs, side="right") > 5:
                            failures.append(n + "_stale")
                reasons.append("|".join(failures))
            df = pd.DataFrame({"origin": ix[t], "m": m, "reason": reasons})
            train = (m + 5 < t[ix[t].year == 2012][0]) & (df.reason == "")
            score = (
                (df.origin.dt.year >= 2012)
                & (df.reason == "")
                & (ix[m.clip(max=len(ix) - 1)].year == ix[t].year)
            )
            blocked = [
                n
                for n in names
                if META["rights"][SRC[n]["provider"]]["status"] != "cleared"
            ]
            records.append(
                [
                    family,
                    setting,
                    "rights_pending" if blocked else "requires_qc",
                    "|".join(blocked),
                    train.sum(),
                    df.loc[train, "origin"].min(),
                    df.reason.str.contains("coverage").sum(),
                    df.reason.str.contains("stale").sum(),
                    score.sum(),
                ]
            )
    pd.DataFrame(
        records,
        columns=[
            "family",
            "setting",
            "status",
            "blocked_inputs",
            "possible_train_2012",
            "first_train_origin",
            "precoverage",
            "stale",
            "possible_eval",
        ],
    ).to_csv(ROOT / "calendar_budget.csv", index=False)


if __name__ == "__main__":
    run()
