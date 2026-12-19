"""Task 1: call functions on node-b as if they were local. Run on node-a:  python3 /code/xmlrpc_client.py node-b"""
import sys
import xmlrpc.client

proxy = xmlrpc.client.ServerProxy(f"http://{sys.argv[1]}:8000/", allow_none=True)

print("add(2, 3)              =", proxy.add(2, 3))
print("add('hello ', 'world') =", proxy.add("hello ", "world"))
try:
    proxy.divide(1, 0)
except xmlrpc.client.Fault as e:
    print("divide(1, 0)           -> Fault:", e.faultString)

# What actually travelled over the network for add(2, 3)? (marshalling)
print("\nThe request for add(2, 3) on the wire:")
print(xmlrpc.client.dumps((2, 3), "add"))
