#!/usr/bin/env bash
# HPC Week 7 - PGAS / UPC: compiles every program with upcc and runs it with 4 UPC threads.
# Needs Berkeley UPC (upcc, upcrun) in PATH - see ../README.txt.   Usage:  bash run_all.sh
cd "$(dirname "$0")"
export PATH="$HOME/berkeley_upc/opt/bin:/cygdrive/c/Users/orynb/berkeley_upc/opt/bin:$PATH"
N=4
mkdir -p outputs

run() { echo "\$ $*"; "$@"; echo; }

{
echo "===== HPC Week 7 UPC - run log ====="
echo "upcc: $(command -v upcc)"
upcc --version 2>&1 | head -n 3
echo

for prog in part4_hello part5_vector_add part6_affinity part8_sync part3_blocking part7_local_access; do
    echo "===== $prog ====="
    run upcc "$prog.upc" -o "$prog" || { echo "COMPILE FAILED: $prog"; continue; }
    run upcrun -n $N "./$prog" | tee "outputs/$prog.txt"
done

echo "===== part4_hello, second and third run (order is not guaranteed) ====="
run upcrun -n $N ./part4_hello | tee outputs/part4_hello_run2.txt
run upcrun -n $N ./part4_hello | tee outputs/part4_hello_run3.txt
echo "===== DONE ====="
} 2>&1 | tee outputs/run_log.txt
