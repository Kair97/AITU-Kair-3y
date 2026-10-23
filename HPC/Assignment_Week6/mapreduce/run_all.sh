#!/usr/bin/env bash
# HPC Week 6 - MapReduce: runs every pipeline from the assignment and saves the outputs.
# Works in Git Bash (Windows), WSL/Ubuntu and macOS.   Usage:  bash run_all.sh
cd "$(dirname "$0")"
export LC_ALL=C            # byte-order sort, same result on every machine

# python3 on Linux/macOS, python on Windows
if python3 --version >/dev/null 2>&1; then PY=python3; else PY=python; fi

mkdir -p outputs
run() { echo; echo "\$ $1"; eval "$1"; }

{
echo "===== HPC Week 6 MapReduce - run log ====="
echo "Python: $($PY --version 2>&1)"

echo; echo "===== Part 2: Word Count ====="
run "$PY mapper.py < input.txt"
run "$PY mapper.py < input.txt > outputs/map_output.txt"
run "cat outputs/map_output.txt | wc -l"
run "$PY mapper.py < input.txt | sort"
run "$PY mapper.py < input.txt | sort > outputs/sorted_output.txt"
run "$PY mapper.py < input.txt | sort | $PY reducer.py"
run "$PY mapper.py < input.txt | sort | $PY reducer.py > outputs/output.txt"

echo; echo "===== Part 3: Follow the data flow (colors.txt) ====="
run "$PY mapper.py < colors.txt | tee outputs/colors_map_output.txt"
run "$PY mapper.py < colors.txt | sort | tee outputs/colors_sorted.txt"
run "$PY mapper.py < colors.txt | sort | $PY reducer.py | tee outputs/colors_output.txt"

echo; echo "===== Part 4: Combiner ====="
run "$PY mapper.py < part1.txt | sort | $PY combiner.py > outputs/combined1.txt"
run "$PY mapper.py < part2.txt | sort | $PY combiner.py > outputs/combined2.txt"
run "cat outputs/combined1.txt"
run "cat outputs/combined2.txt"
run "cat outputs/combined1.txt outputs/combined2.txt | sort | $PY reducer.py | tee outputs/combiner_final_output.txt"
echo; echo "# Check: same result WITHOUT the combiner"
run "cat part1.txt part2.txt | $PY mapper.py | sort | $PY reducer.py"
echo; echo "# Record counts"
run "$PY mapper.py < part1.txt > outputs/map1_output.txt"
run "$PY mapper.py < part2.txt > outputs/map2_output.txt"
run "wc -l outputs/map_output.txt"
run "wc -l outputs/map1_output.txt outputs/map2_output.txt"
run "wc -l outputs/combined1.txt outputs/combined2.txt"

echo; echo "===== Part 5: Partitioning (2 reducers) ====="
run "$PY partitioner.py data science parallel computer hadoop reduce | tee outputs/partition_table.txt"
run "$PY mapper.py < input.txt | sort | $PY partitioner.py --stream > outputs/partitioned_pairs.txt"
run "grep -c '^R0' outputs/partitioned_pairs.txt"
run "grep -c '^R1' outputs/partitioned_pairs.txt"

echo; echo "===== Part 6: Inverted Index ====="
run "$PY index_mapper.py < documents.txt | tee outputs/index_map_output.txt"
run "$PY index_mapper.py < documents.txt | sort | $PY index_reducer.py"
run "$PY index_mapper.py < documents.txt | sort | $PY index_reducer.py > outputs/inverted_index_output.txt"
echo; echo "===== DONE - all outputs are in the outputs/ folder ====="
} 2>&1 | tee outputs/run_log.txt
