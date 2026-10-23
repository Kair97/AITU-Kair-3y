#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 6: Inverted Index mapper
# Each input line: <document ID> <text>
# Emits one (word, document ID) pair per word:  word<TAB>docID
import sys
import re

for line in sys.stdin:

    line = line.strip()
    if not line:
        continue

    parts = line.split(None, 1)          # first token = document ID, rest = text
    doc_id = parts[0]
    text = parts[1].lower() if len(parts) > 1 else ""

    for word in re.findall(r"[a-z0-9']+", text):
        print(f"{word}\t{doc_id}")
