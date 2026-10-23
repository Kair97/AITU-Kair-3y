#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 4: Combiner
# Local aggregation on ONE mapper's sorted output, before the global shuffle.
# Same logic as the reducer: summation is associative and commutative,
# so partial sums can be summed again later by the reducer.
import sys

current_word = None
current_count = 0

for line in sys.stdin:

    line = line.strip()
    if not line:
        continue

    word, count = line.split("\t")
    count = int(count)

    if word == current_word:
        current_count += count
    else:
        if current_word is not None:
            print(f"{current_word}\t{current_count}")
        current_word = word
        current_count = count

if current_word is not None:
    print(f"{current_word}\t{current_count}")
