"""The only bridge between frozen acquisition and development execution."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path

import pandas as pd

ARTIFACT = Path("development/CSIG.csv")
CONTENT = "aa9dfd29c2c48baf01bd4446b889608ec2186cc912c7a0116763b332c0012074"
CALENDAR = "dae534d1616b5a57ea0ac5561c5e2b7e83bbf1453bdd6c6c4be0ef5f394b2a9f"


def verify(raw):
    dates = b"\n".join(row[:10] for row in raw.splitlines()[1:])
    if sha256(dates).hexdigest() != CALENDAR:
        raise ValueError("unexplained posting session change")
    if sha256(raw).hexdigest() != CONTENT:
        raise ValueError("development artifact checksum")
    return pd.read_csv(BytesIO(raw), index_col=0, parse_dates=True)


def load():
    return verify(ARTIFACT.read_bytes())


def _select(raw):
    header, *rows = raw.splitlines(keepends=True)
    return header + b"".join(r for r in rows if r[:10] < b"2022-01-01")


def prepare():
    import json

    from acquire import CACHE, catalog, fetch

    CACHE.mkdir(exist_ok=True)
    path = CACHE / "TSP.csv"
    if not path.exists():
        fetch(next(catalog()))
    raw = path.read_bytes()
    manifest = json.loads(Path("snapshot.json").read_text())
    if sha256(raw).hexdigest() != manifest["sha256"]:
        raise ValueError("unrecognized archive")
    selected = _select(raw)
    verify(selected)
    ARTIFACT.parent.mkdir(exist_ok=True)
    tmp = ARTIFACT.with_suffix(".tmp")
    tmp.write_bytes(selected)
    tmp.replace(ARTIFACT)


if __name__ == "__main__":
    prepare()
