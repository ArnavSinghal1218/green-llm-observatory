import csv
import re
import statistics as st
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent / "data" / "battery.csv"
rows = []
with path.open(encoding="ascii", errors="ignore") as f:
    for r in csv.DictReader(f):
        try:
            ts = re.sub(r"(\.\d{6})\d+", r"\1", r["utc"].strip()).replace("Z", "+00:00")
            rows.append((datetime.fromisoformat(ts).timestamp(),
                         float(r["discharge_mw"]) / 1000))
        except (ValueError, KeyError):
            pass

t0 = rows[0][0]
bins = {}
for t, w in rows:
    bins.setdefault(int((t - t0) // 60), []).append(w)
for m in sorted(bins):
    v = bins[m]
    print(f"minute {m:2d}: mean {st.mean(v):5.2f} W   min {min(v):5.2f}   max {max(v):5.2f}   n={len(v)}")