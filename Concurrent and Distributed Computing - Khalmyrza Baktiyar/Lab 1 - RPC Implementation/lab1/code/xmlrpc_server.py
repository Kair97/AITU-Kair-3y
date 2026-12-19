"""Task 1: RPC with Python's built-in library. Run on node-b."""
from xmlrpc.server import SimpleXMLRPCServer


def add(a, b):
    print(f"  add({a!r}, {b!r}) was called")
    return a + b


def divide(a, b):
    return a / b


srv = SimpleXMLRPCServer(("0.0.0.0", 8000), logRequests=False, allow_none=True)
srv.register_function(add)
srv.register_function(divide)
print("XML-RPC server on port 8000")
srv.serve_forever()
