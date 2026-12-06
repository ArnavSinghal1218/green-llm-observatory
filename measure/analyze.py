import csv
import re
import statistics as st
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
#TRIM_START = {"idle_before": 10, "workload": 10, "idle_after": 20}  # seconds ignored
TRIM_START = {"idle_before": 20, "workload": 10, "idle_after": 20}

def parse(ts):
    ts = re.sub(r"(\.\d{6})\d+", r"\1", ts.strip()).replace("Z", "+00:00")
    return datetime.fromisoformat(ts)


def load_battery():
    rows = []
    for path in sorted(DATA.glob("battery*.csv")):
        with path.open(encoding="ascii", errors="ignore") as f:
            for r in csv.DictReader(f):
                try:
                    rows.append((parse(r["utc"]).timestamp(),
                                 float(r["discharge_mw"]) / 1000,
                                 r["discharging"].strip().lower() == "true"))
                except (ValueError, KeyError):
                    continue
    rows.sort()
    return rows


def phase_stats(rows, start, end, trim):
    a, b = start.timestamp() + trim, end.timestamp()
    win = [(w, dis) for t, w, dis in rows if a <= t <= b]
    if len(win) < 100:
        return None
    vals = [w for w, _ in win]
    return {"mean_w": st.mean(vals), "std_w": st.pstdev(vals), "n": len(vals),
            "on_battery": all(d for _, d in win)}


def main():
    rows = load_battery()
    print(f"battery samples loaded: {len(rows)}")
    out_rows = []
    for calls_path in sorted(DATA.glob("calls_*.csv")):
        phases_path = DATA / calls_path.name.replace("calls_", "phases_", 1)
        if not phases_path.exists():
            continue
        with phases_path.open(encoding="utf-8") as f:
            phases = {r["phase"]: (parse(r["start_utc"]), parse(r["end_utc"]))
                      for r in csv.DictReader(f)}
        with calls_path.open(encoding="utf-8") as f:
            calls = list(csv.DictReader(f))

        s = {name: phase_stats(rows, a, b, TRIM_START[name])
             for name, (a, b) in phases.items()}
        if any(v is None for v in s.values()):
            print(f"{calls_path.name}: not enough battery samples, skipped")
            continue

        base = (s["idle_before"]["mean_w"] + s["idle_after"]["mean_w"]) / 2
        drift = abs(s["idle_before"]["mean_w"] - s["idle_after"]["mean_w"])
        delta = s["workload"]["mean_w"] - base
        w_start, w_end = phases["workload"]
        seconds = (w_end - w_start).total_seconds()
        energy_wh = delta * seconds / 3600
        tin = sum(int(c["input_tokens"] or 0) for c in calls)
        tout = sum(int(c["output_tokens"] or 0) for c in calls)
        per_1k = energy_wh / ((tin + tout) / 1000) if tin + tout else float("nan")

        print(f"\n{calls_path.name}")
        for name in ("idle_before", "workload", "idle_after"):
            x = s[name]
            print(f"  {name:12} mean {x['mean_w']:5.2f} W  std {x['std_w']:4.2f}  n={x['n']}")
        print(f"  baseline {base:.2f} W | drift between idles {drift:.2f} W | "
              f"extra power {delta:.2f} W")
        print(f"  calls={len(calls)} input_tokens={tin} output_tokens={tout} "
              f"seconds={seconds:.0f}")
        print(f"  extra energy {energy_wh:.3f} Wh  ->  {per_1k:.3f} Wh per 1,000 tokens")
        print(f"  signal clearly above drift: {delta > 2 * drift} | "
              f"always on battery: {all(v['on_battery'] for v in s.values())}")
        out_rows.append([calls_path.name, round(base, 3), round(drift, 3),
                         round(delta, 3), round(energy_wh, 4), tin, tout,
                         round(per_1k, 4)])

    if out_rows:
        path = DATA / "summary.csv"
        new = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["trial_file", "baseline_w", "drift_w", "extra_w",
                            "extra_wh", "input_tokens", "output_tokens",
                            "wh_per_1k_tokens"])
            w.writerows(out_rows)


if __name__ == "__main__":
    main()