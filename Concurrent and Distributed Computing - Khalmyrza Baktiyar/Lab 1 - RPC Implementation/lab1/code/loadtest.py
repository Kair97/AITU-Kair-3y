"""Task 6: load test. Run on node-a:  python3 /code/loadtest.py node-b --threads 16 --requests 2000

T threads share N requests. Each thread has its own RpcClient (your rpc_lib) and sends calls
back to back. At the end it prints throughput, latency and how many deposits the server really applied.
"""
import argparse
import statistics
import threading
import time
from rpc_lib import RpcClient, RpcTimeout

p = argparse.ArgumentParser()
p.add_argument("host")
p.add_argument("--threads", type=int, default=4)
p.add_argument("--requests", type=int, default=1000)
p.add_argument("--method", choices=["deposit", "get_balance"], default="deposit")
p.add_argument("--timeout", type=float, default=2.0)
p.add_argument("--retries", type=int, default=0)
p.add_argument("--no-jitter", action="store_true", help="back off without randomness")
args = p.parse_args()

safe = RpcClient(args.host, timeout=30, retries=20, verbose=False)
start_balance = safe.get_balance()          # fails here with NotImplementedError until Task 2 is done

latencies, gave_up = [], 0
remaining = args.requests
lock = threading.Lock()


def worker():
    global remaining, gave_up
    rpc = RpcClient(args.host, timeout=args.timeout, retries=args.retries, verbose=False,
                    jitter=not args.no_jitter)
    call = (lambda: rpc.deposit(1)) if args.method == "deposit" else rpc.get_balance
    while True:
        with lock:
            if remaining == 0:
                return
            remaining -= 1
        t0 = time.perf_counter()
        try:
            call()
            ms = (time.perf_counter() - t0) * 1000
            with lock:
                latencies.append(ms)
        except RpcTimeout:
            with lock:
                gave_up += 1


t0 = time.perf_counter()
threads = [threading.Thread(target=worker) for _ in range(args.threads)]
for t in threads:
    t.start()
for t in threads:
    t.join()
elapsed = time.perf_counter() - t0

ok = len(latencies)
q = statistics.quantiles(latencies, n=100, method="inclusive") if ok >= 2 else [0] * 99
print(f"threads={args.threads} requests={args.requests} method={args.method} "
      f"timeout={args.timeout} retries={args.retries} jitter={not args.no_jitter}")
print(f"time        {elapsed:8.2f} s")
print(f"throughput  {ok / elapsed:8.0f} successful calls/s")
print(f"latency ms  mean {statistics.fmean(latencies) if ok else 0:.1f}   p50 {q[49]:.1f}   "
      f"p99 {q[98]:.1f}   max {max(latencies, default=0):.1f}")
print(f"calls       {ok} succeeded, {gave_up} gave up")
if args.method == "deposit":
    time.sleep(args.timeout + 1)            # let calls the client gave up on finish on the server
    applied = safe.get_balance() - start_balance
    print(f"server      applied {applied} deposits for {args.requests} requested "
          f"({applied - args.requests:+d})")
