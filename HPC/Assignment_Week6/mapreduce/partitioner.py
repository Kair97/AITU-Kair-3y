#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 5: Partitioning
# partition(k) = (sum of ASCII codes of the characters of k) mod R,  R = 2 reducers
# Usage:  python3 partitioner.py data science parallel computer hadoop reduce
#    or:  python3 mapper.py < input.txt | python3 partitioner.py --stream
import sys

NUM_REDUCERS = 2


def partition(key):
    return sum(ord(c) for c in key) % NUM_REDUCERS


if len(sys.argv) > 1 and sys.argv[1] == "--stream":
    # Read word<TAB>value pairs and tag each one with its reducer
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        word, value = line.split("\t")
        print(f"R{partition(word)}\t{word}\t{value}")
else:
    keys = sys.argv[1:] or ["data", "science", "parallel", "computer", "hadoop", "reduce"]
    print(f"{'Key':<10} {'ASCII sum':>9}  {'sum mod 2':>9}  Reducer")
    for key in keys:
        s = sum(ord(c) for c in key)
        print(f"{key:<10} {s:>9}  {s % NUM_REDUCERS:>9}  R{partition(key)}")
