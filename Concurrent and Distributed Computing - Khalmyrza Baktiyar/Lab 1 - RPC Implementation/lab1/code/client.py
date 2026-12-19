"""Bank client. Run on node-a:  python3 /code/client.py node-b [--timeout 2] [--retries 0] [--n 10]"""
import argparse
from rpc_lib import RpcClient, RpcError, RpcTimeout

p = argparse.ArgumentParser()
p.add_argument("host")
p.add_argument("--timeout", type=float, default=2.0)
p.add_argument("--retries", type=int, default=0)
p.add_argument("--n", type=int, default=10, help="how many deposits of 100 to make")
args = p.parse_args()

bank = RpcClient(args.host, timeout=args.timeout, retries=args.retries)
# Reads are idempotent, so this "safe" client may retry as often as it likes.
# We use it to look at the balance before and after the experiment.
safe = RpcClient(args.host, timeout=10, retries=20, verbose=False)

# --- calls that look exactly like local function calls
print("add(2, 3)        =", safe.add(2, 3))
print("put('city', ...) =", safe.put("city", "Astana"))
print("get('city')      =", safe.get("city"))
try:
    safe.withdraw(50)
except RpcError as e:
    print("withdraw(50)     -> RpcError:", e)

# --- the experiment: n deposits of 100 with YOUR timeout and retry settings
start = safe.get_balance()
ok = gave_up = 0
for i in range(args.n):
    try:
        bank.deposit(100)
        ok += 1
    except RpcTimeout:
        gave_up += 1

end = safe.get_balance()
print(f"\ndeposits: {ok} succeeded, {gave_up} gave up")
print(f"balance went from {start} to {end}: +{end - start}")
print(f"client believes it added {ok * 100}")
