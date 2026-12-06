import time
import requests

for host in ("localhost", "127.0.0.1"):
    t = time.time()
    for _ in range(5):
        requests.post(
            f"http://{host}:11434/api/generate",
            json={"model": "gemma3:1b", "prompt": "Say ok", "stream": False,
                  "options": {"num_predict": 2}},
            timeout=120,
        )
    print(host, round((time.time() - t) / 5, 2), "s per call")