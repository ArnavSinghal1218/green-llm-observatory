import argparse
import csv
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

#URL = "http://localhost:11434/api/generate"
URL = "http://127.0.0.1:11434/api/generate"
MODEL = "gemma3:1b"
DATA_DIR = Path(__file__).resolve().parent / "data"

SENTENCES = [
    "The committee met on Tuesday to review the annual budget.",
    "Heavy rain is expected across the region this weekend.",
    "The new library opens its doors to visitors next month.",
    "A local bakery won an award for its sourdough bread.",
    "Engineers tested the bridge under several different loads.",
    "The museum added three paintings to its permanent collection.",
    "Farmers reported a strong harvest of apples this autumn.",
    "The train service was delayed because of a signal fault.",
    "Students organised a charity concert for the hospital.",
    "The city council approved plans for a new cycling path.",
    "A famous author gave a talk about writing and memory.",
    "Volunteers planted two hundred trees along the river.",
]
TOPICS = [
    "a lighthouse keeper", "a robot learning to paint",
    "a village that never sees rain", "two friends on a mountain trail",
    "a lost cat in a big city", "an old clock repairer",
]


def now():
    return datetime.now(timezone.utc)


def build(workload):
    uid = random.randint(100000, 999999)  # unique start prevents prompt reuse
    if workload == "short_short":
        return (f"[{uid}] Classify the sentiment of this review as exactly one "
                "word: positive, negative, or neutral.\n\nReview: The battery "
                "lasts two days and the screen is gorgeous.", 8)
    if workload == "long_in_short_out":
        text = " ".join(random.choices(SENTENCES, k=60))
        return (f"[{uid}] Read the text below, then answer with one word: does "
                f"it mention weather, yes or no?\n\n{text}", 5)
    topic = random.choice(TOPICS)
    return (f"[{uid}] Write a detailed story of at least 300 words about "
            f"{topic}.", 300)


def call(prompt, num_predict):
    t0 = now()
    r = requests.post(
        URL,
        json={"model": MODEL, "prompt": prompt, "stream": False,
              "keep_alive": "15m",
              "options": {"temperature": 0, "num_predict": num_predict}},
        timeout=600,
    )
    r.raise_for_status()
    return t0, now(), r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workload", required=True,
                    choices=["short_short", "long_in_short_out", "short_long_out"])
    ap.add_argument("--settle", type=int, default=150)
    ap.add_argument("--idle", type=int, default=120)
    #ap.add_argument("--idle", type=int, default=240)
    ap.add_argument("--run", type=int, default=480)
    args = ap.parse_args()

    DATA_DIR.mkdir(exist_ok=True)
    stamp = now().strftime("%Y%m%dT%H%M%SZ")
    calls_path = DATA_DIR / f"calls_{args.workload}_{stamp}.csv"
    phases_path = DATA_DIR / f"phases_{args.workload}_{stamp}.csv"
    phases = []

    print("Warming up the model (not measured)...")
    call("Say ready.", 3)
    print(f"Settling: {args.settle} s - hands off the laptop")
    time.sleep(args.settle)

    print(f"Idle (before): {args.idle} s - leave the laptop alone")
    s = now(); time.sleep(args.idle); phases.append(("idle_before", s, now()))

    print(f"Workload {args.workload}: {args.run} s")
    s = now()
    n = tin = tout = 0
    with calls_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["workload", "t_start_utc", "t_end_utc",
                    "input_tokens", "output_tokens", "eval_s"])
        end = time.time() + args.run
        while time.time() < end:
            prompt, num_predict = build(args.workload)
            t0, t1, d = call(prompt, num_predict)
            w.writerow([args.workload, t0.isoformat(), t1.isoformat(),
                        d.get("prompt_eval_count"), d.get("eval_count"),
                        round(d.get("eval_duration", 0) / 1e9, 3)])
            f.flush()
            n += 1
            tin += d.get("prompt_eval_count") or 0
            tout += d.get("eval_count") or 0
    phases.append(("workload", s, now()))

    print(f"Idle (after): {args.idle} s - leave the laptop alone")
    s = now(); time.sleep(args.idle); phases.append(("idle_after", s, now()))

    with phases_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["phase", "start_utc", "end_utc"])
        for name, a, b in phases:
            w.writerow([name, a.isoformat(), b.isoformat()])

    print(f"Done. calls={n} input_tokens={tin} output_tokens={tout}")


if __name__ == "__main__":
    main()