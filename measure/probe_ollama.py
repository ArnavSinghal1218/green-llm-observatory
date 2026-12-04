import requests

URL = "http://localhost:11434/api/generate"

PROMPT = (
    "Classify the sentiment of this review as exactly one word: "
    "positive, negative, or neutral.\n\n"
    "Review: The battery lasts two days and the screen is gorgeous."
)


def probe(model, prompt):
    r = requests.post(
        URL,
        json={"model": model, "prompt": prompt, "stream": False,
              "options": {"temperature": 0}},
        timeout=300,
    )
    r.raise_for_status()
    d = r.json()
    return {
        "model": model,
        "input_tokens": d.get("prompt_eval_count"),
        "output_tokens": d.get("eval_count"),
        "total_s": round(d["total_duration"] / 1e9, 2),
        "answer": d["response"].strip()[:60],
    }


if __name__ == "__main__":
    print(probe("gemma3:1b", PROMPT))