"""Send concurrent requests to a running service and report latency.

    python scripts/loadtest.py --requests 500 --workers 10
"""
import argparse
import json
import os
import random
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:8600")
parser.add_argument("--requests", type=int, default=500)
parser.add_argument("--workers", type=int, default=10)
parser.add_argument("--variety", action="store_true")
args = parser.parse_args()
key = os.environ["BRIGHTNEST_API_KEYS"].split(",")[0].strip()


def one(_):
    body = {"basket": random.sample(["85123A", "22423", "85099B", "47566", "84879", "21212"], 2),
            "variety": args.variety}
    request = urllib.request.Request(args.url + "/v1/recommendations", json.dumps(body).encode(),
                                     {"X-API-Key": key})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except OSError:
        status = 0
    return status, (time.perf_counter() - start) * 1000


start = time.perf_counter()
with ThreadPoolExecutor(args.workers) as pool:
    results = list(pool.map(one, range(args.requests)))
elapsed = time.perf_counter() - start
times = sorted(ms for status, ms in results if status == 200)
pick = lambda q: round(times[int(q * (len(times) - 1))], 1) if times else None
print(json.dumps({"requests": len(results), "workers": args.workers, "ok": len(times),
                  "failed": len(results) - len(times), "per_second": round(len(results) / elapsed, 1),
                  "p50_ms": pick(0.5), "p95_ms": pick(0.95), "p99_ms": pick(0.99)}))
