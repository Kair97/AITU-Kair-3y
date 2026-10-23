#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 6: Inverted Index reducer
# Input: sorted word<TAB>docID pairs.
# Output: word<TAB>doc1,doc4,...  (each document ID printed only once per word)
import sys

current_word = None
docs = []

for line in sys.stdin:

    line = line.strip()
    if not line:
        continue

    word, doc_id = line.split("\t")

    if word == current_word:
        if doc_id not in docs:          # do not repeat the same document
            docs.append(doc_id)
    else:
        if current_word is not None:
            print(f"{current_word}\t{','.join(docs)}")
        current_word = word
        docs = [doc_id]

if current_word is not None:
    print(f"{current_word}\t{','.join(docs)}")
