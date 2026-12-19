"""Bank service exposed over RPC. Run on node-b:  python3 /code/server.py [--delay 3] [--drop 0.3] [--dedup]"""
import argparse
import time
from rpc_lib import RpcServer

p = argparse.ArgumentParser()
p.add_argument("--port", type=int, default=5000)
p.add_argument("--delay", type=float, default=0.0, help="max random delay before replying (seconds)")
p.add_argument("--drop", type=float, default=0.0, help="probability that a reply is lost (0..1)")
p.add_argument("--dedup", action="store_true", help="remember request ids, never run a call twice")
p.add_argument("--persist", default=None, help="file to save state + done-table (pair extension)")
p.add_argument("--work", type=float, default=0.0, help="seconds of work per deposit, done while holding the lock")
p.add_argument("--quiet", action="store_true", help="do not print a line per call (load test)")
args = p.parse_args()

srv = RpcServer(port=args.port, delay=args.delay, drop=args.drop, dedup=args.dedup, persist=args.persist,
                quiet=args.quiet)
state = srv.state                       # all data lives here so it can be saved to disk
state.setdefault("balance", 0)
state.setdefault("store", {})


@srv.register
def add(a, b):
    return a + b


@srv.register
def put(key, value):                    # idempotent: doing it twice changes nothing
    state["store"][key] = value
    return True


@srv.register
def get(key):                           # idempotent: only reads
    return state["store"].get(key)


@srv.register
def deposit(amount):                    # NOT idempotent: doing it twice adds twice
    time.sleep(args.work)               # simulated work (e.g. a disk write); runs inside the server lock
    state["balance"] += amount
    return state["balance"]


@srv.register
def get_balance():
    return state["balance"]


srv.serve_forever()
