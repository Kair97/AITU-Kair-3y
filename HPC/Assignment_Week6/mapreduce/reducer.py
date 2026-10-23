#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 2: Word Count reducer
# Input must be sorted by key (done by `sort`, which simulates shuffle and sort),
# so all pairs with the same word arrive one after another.
# Output: word<TAB>total_count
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

        # update count
        current_count += count

    else:

        # output previous word if necessary
        if current_word is not None:
            print(f"{current_word}\t{current_count}")

        # start counting a new word
        current_word = word
        current_count = count

# output the final word
if current_word is not None:
    print(f"{current_word}\t{current_count}")
