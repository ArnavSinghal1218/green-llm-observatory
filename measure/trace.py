import csv
import re
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def parse(ts):
    ts = re.sub(r"(\.\d{6})\d+", r"\1", ts.strip()).replace("Z", "+00:00")
    return datetime.fromisoformat(ts).timestamp()


rows = []
for p in sorted(DATA.glob("battery*.csv")):
    with p.open(encoding="ascii", errors="ignore") as f:
        for r in csv.DictReader(f):
            try:
                rows.append((parse(r["utc"]), float(r["discharge_mw"]) / 1000))
            except (ValueError, KeyError):
                pass

with (DATA / sys.argv[1]).open(encoding="utf-8") as f:
    for ph in csv.DictReader(f):
        a, b = parse(ph["start_utc"]), parse(ph["end_utc"])
        print(ph["phase"])
        t = a
        while t < b:
            v = [w for ts, w in rows if t <= ts < t + 10]
            if v:
                print(f"  +{int(t - a):4d}s  mean {st.mean(v):5.2f}  min {min(v):5.2f}  max {max(v):5.2f}")
            t += 10