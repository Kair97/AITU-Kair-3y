#!/usr/bin/env python3
# HPC Week 6 - MapReduce, Part 2: Word Count mapper
# Reads text from standard input and emits one (word, 1) pair per word,
# tab-separated:  word<TAB>1
import sys
import re

for line in sys.stdin:

    line = line.strip().lower()

    words = re.findall(r"[a-z0-9']+", line)

    for word in words:

        # Output the intermediate key-value pair
        print(f"{word}\t1")
