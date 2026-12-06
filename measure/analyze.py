import csv
import re
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
LAG = 70           # seconds the battery meter can lag behind real power
TRIM_BEFORE = 20   # seconds ignored at the start of the first idle phase


def parse(ts):
    ts = re.sub(r"(\.\d{6})\d+", r"\1", ts.strip()).replace("Z", "+00:00")
    return datetime.fromisoformat(ts).timestamp()


def load_battery(folder):
    rows = []
    for path in sorted(folder.glob("battery*.csv")):
        with path.open(encoding="ascii", errors="ignore") as f:
            for r in csv.DictReader(f):
                try:
                    rows.append((parse(r["utc"]), float(r["discharge_mw"]) / 1000,
                                 r["discharging"].strip().lower() == "true"))
                except (ValueError, KeyError):
                    continue
    rows.sort()
    return rows


def mean_between(rows, a, b):
    v = [w for t, w, _ in rows if a <= t < b]
    return st.mean(v) if len(v) >= 30 else None


def integrate_extra(rows, a, b, base):
    """Energy above the baseline in Wh (sample-and-hold) between a and b."""
    win = [(t, w) for t, w, _ in rows if a <= t < b]
    if len(win) < 30:
        return None
    total = sum((w1 - base) * (t2 - t1) for (t1, w1), (t2, _) in zip(win, win[1:]))
    return total / 3600


def analyze_trial(rows, calls_path):
    phases_path = calls_path.with_name(calls_path.name.replace("calls_", "phases_", 1))
    if not phases_path.exists():
        return None
    with phases_path.open(encoding="utf-8") as f:
        ph = {r["phase"]: (parse(r["start_utc"]), parse(r["end_utc"]))
              for r in csv.DictReader(f)}
    with calls_path.open(encoding="utf-8") as f:
        calls = list(csv.DictReader(f))

    ib_s, ib_e = ph["idle_before"]
    w_s, w_e = ph["workload"]
    ia_s, ia_e = ph["idle_after"]
    base_b = mean_between(rows, ib_s + TRIM_BEFORE, ib_e)
    base_a = mean_between(rows, ia_s + LAG, ia_e)
    if base_b is None or base_a is None:
        print(f"{calls_path.name}: not enough battery samples, skipped")
        return None

    base = (base_b + base_a) / 2
    end = w_e + LAG
    e = integrate_extra(rows, w_s, end, base)
    e_lo = integrate_extra(rows, w_s, end, max(base_b, base_a))
    e_hi = integrate_extra(rows, w_s, end, min(base_b, base_a))
    if None in (e, e_lo, e_hi):
        print(f"{calls_path.name}: not enough battery samples, skipped")
        return None

    tin = sum(int(c["input_tokens"] or 0) for c in calls)
    tout = sum(int(c["output_tokens"] or 0) for c in calls)
    on_battery = all(d for t, _, d in rows if w_s <= t < end)
    print(f"\n{calls_path.name}")
    print(f"  baseline before {base_b:5.2f} W | after {base_a:5.2f} W | drift {abs(base_b - base_a):4.2f} W")
    print(f"  calls={len(calls)} input_tokens={tin} output_tokens={tout} "
          f"window={(end - w_s):.0f}s on_battery={on_battery}")
    print(f"  extra energy {e:.3f} Wh (range {e_lo:.3f} to {e_hi:.3f} from the baseline choice)")
    return {"name": calls_path.name, "x_in": tin / 1000, "x_out": tout / 1000,
            "e": e, "e_lo": e_lo, "e_hi": e_hi, "base_b": base_b, "base_a": base_a}


def fit(trials, key):
    s11 = sum(t["x_in"] ** 2 for t in trials)
    s12 = sum(t["x_in"] * t["x_out"] for t in trials)
    s22 = sum(t["x_out"] ** 2 for t in trials)
    y1 = sum(t["x_in"] * t[key] for t in trials)
    y2 = sum(t["x_out"] * t[key] for t in trials)
    det = s11 * s22 - s12 * s12
    if abs(det) < 1e-9:
        return None
    return (y1 * s22 - y2 * s12) / det, (y2 * s11 - y1 * s12) / det


def main():
    folder = DATA / (sys.argv[1] if len(sys.argv) > 1 else "")
    rows = load_battery(folder)
    print(f"folder: {folder}  battery samples: {len(rows)}")
    trials = [t for cp in sorted(folder.glob("calls_*.csv"))
              if (t := analyze_trial(rows, cp))]
    if len(trials) < 2:
        print("\nNot enough usable trials to fit.")
        return

    centre, low, high = fit(trials, "e"), fit(trials, "e_lo"), fit(trials, "e_hi")
    print("\nFit: extra energy = a * input_tokens/1000 + b * generated_tokens/1000")
    print(f"  a = {centre[0]:.4f} Wh per 1,000 input tokens "
          f"(range {min(low[0], high[0]):.4f} to {max(low[0], high[0]):.4f})")
    print(f"  b = {centre[1]:.4f} Wh per 1,000 generated tokens "
          f"(range {min(low[1], high[1]):.4f} to {max(low[1], high[1]):.4f})")
    print(f"  b / a = {centre[1] / centre[0]:.1f}")
    for t in trials:
        pred = centre[0] * t["x_in"] + centre[1] * t["x_out"]
        print(f"  {t['name'][:34]:34} measured {t['e']:.3f}  fitted {pred:.3f}  "
              f"({100 * (t['e'] - pred) / pred:+.0f}%)")


if __name__ == "__main__":
    main()