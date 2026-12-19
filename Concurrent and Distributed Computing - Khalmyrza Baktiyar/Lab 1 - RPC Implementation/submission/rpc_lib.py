"""A tiny RPC library: newline-delimited JSON over TCP, one connection per call.

Request : {"id": "<unique id>", "method": "deposit", "params": [100]}
Response: {"id": "<same id>", "result": 1100}   or   {"id": "...", "error": "message"}

The "id" is an idempotency token: it names the operation, not the attempt. AWS calls the same
idea a ClientToken (EC2 RunInstances), Stripe an Idempotency-Key.
"""
import json
import os
import random
import socket
import threading
import time
import uuid


class RpcError(Exception):
    """The server ran the call and reported an error (bad method, exception in the function)."""


class RpcTimeout(Exception):
    """No reply after all tries. The call may or may not have run on the server!"""


# ----------------------------------------------------------------------------- server

class RpcServer:
    def __init__(self, host="0.0.0.0", port=5000, delay=0.0, drop=0.0, dedup=False, persist=None,
                 quiet=False):
        self.addr = (host, port)
        self.delay = delay          # failure injection: reply is delayed up to this many seconds
        self.drop = drop            # failure injection: probability that the reply is never sent
        self.dedup = dedup          # Task 4: remember request ids and never run a call twice
        self.persist = persist      # Pair extension: file where state + done-table survive a crash
        self.quiet = quiet          # load test: do not print a line per call
        self.funcs = {}
        self.state = {}             # functions keep their data here (needed for the pair extension)
        self.done = {}              # request id -> reply that was already sent once
        self.lock = threading.Lock()
        if persist and os.path.exists(persist):
            # Pair extension: bring back the data and the done-table saved before the crash.
            # Update IN PLACE, because server.py already holds a reference to self.state.
            with open(persist) as f:
                saved = json.load(f)
            self.state.update(saved.get("state", {}))
            self.done.update(saved.get("done", {}))
            print(f"recovered {len(self.done)} finished requests from {persist}")

    def register(self, fn):
        self.funcs[fn.__name__] = fn
        return fn

    def serve_forever(self):
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(self.addr)
        s.listen()
        print(f"RPC server on port {self.addr[1]} | delay<={self.delay}s drop={self.drop} "
              f"dedup={self.dedup} persist={self.persist} quiet={self.quiet}")
        while True:
            conn, _ = s.accept()
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    def _handle(self, conn):
        with conn, conn.makefile("rw") as f:
            line = f.readline()
            if not line:
                return
            req = json.loads(line)
            reply = self._dispatch(req)
            time.sleep(random.uniform(0, self.delay))            # slow network / slow server
            if random.random() < self.drop:                       # lost reply
                if not self.quiet:
                    print(f"  [chaos] reply for {req['id'][:8]} dropped")
                return
            f.write(json.dumps(reply) + "\n")
            f.flush()

    def _dispatch(self, req):
        with self.lock:                      # one call at a time touches the data
            # Task 4: the id names the operation, so a second request with it is a retry.
            if self.dedup and req["id"] in self.done:
                if not self.quiet:
                    print(f"  duplicate {req['id'][:8]} -> sending saved reply, NOT running again")
                return self.done[req["id"]]

            # Task 2: server skeleton. req is already unmarshalled (json.loads in _handle).
            fn = self.funcs.get(req["method"])
            if fn is None:
                reply = {"id": req["id"], "error": f"no such method: {req['method']}"}
            else:
                try:
                    reply = {"id": req["id"], "result": fn(*req["params"])}
                except Exception as e:          # report the failure to the caller, keep serving
                    reply = {"id": req["id"], "error": f"{type(e).__name__}: {e}"}

            if not self.quiet:
                print(f"  ran {req['method']}{tuple(req['params'])} id={req['id'][:8]} -> {reply.get('result', reply.get('error'))}")
            if self.dedup:                      # Task 4: remember the reply for retries
                self.done[req["id"]] = reply
            if self.persist:
                self._save()
            return reply

    def _save(self):
        # Pair extension: write the whole snapshot to a temporary file, flush it to disk,
        # then atomically swap it in. A crash leaves either the old or the new file, never half.
        tmp = self.persist + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"state": self.state, "done": self.done}, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.persist)


# ----------------------------------------------------------------------------- client

class RpcClient:
    def __init__(self, host, port=5000, timeout=2.0, retries=0, verbose=True, jitter=True):
        self.addr = (host, port)
        self.verbose = verbose
        self.timeout = timeout
        self.retries = retries
        self.jitter = jitter        # Task 3: randomise the back-off (AWS "full jitter")

    def call(self, method, *params):
        # The id is created ONCE per call, outside the retry loop: every retry carries the same
        # idempotency token, so the server can recognise it as the same operation (Task 4).
        req = {"id": str(uuid.uuid4()), "method": method, "params": list(params)}
        data = json.dumps(req) + "\n"                   # marshalling: dict -> JSON text -> bytes
        tries = self.retries + 1
        for attempt in range(1, tries + 1):
            try:
                reply = self._send_once(data)
            except OSError as e:                        # timeout, refused, reset, closed early
                if self.verbose:
                    print(f"  {method} try {attempt} failed: {type(e).__name__}")
                if attempt == tries:
                    break
                backoff = min(2.0, 0.25 * 2 ** attempt)  # exponential, capped at 2 s
                time.sleep(random.uniform(0, backoff) if self.jitter else backoff)
                continue
            if "error" in reply:
                raise RpcError(reply["error"])
            return reply["result"]
        raise RpcTimeout(f"{method}: no reply after {tries} tries (it may still have run!)")

    def _send_once(self, data):
        """One try: new TCP connection, send one JSON line, read one JSON line back."""
        with socket.create_connection(self.addr, timeout=self.timeout) as s, \
                s.makefile("rw") as f:
            f.write(data)
            f.flush()
            line = f.readline()
        if not line:                                    # server closed without replying
            raise ConnectionError("server closed the connection without a reply")
        return json.loads(line)                         # unmarshalling: bytes -> JSON -> dict

    def __getattr__(self, name):            # the "stub": proxy.deposit(100) -> call("deposit", 100)
        if name.startswith("_"):
            raise AttributeError(name)
        return lambda *params: self.call(name, *params)
