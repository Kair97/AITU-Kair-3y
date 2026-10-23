/* HPC Week 7 - PGAS and UPC
 * Part 3: Blocking and Affinity (extra check for the Part 3 table)
 *
 * shared [4] int A[32]: block size 4, so
 * thread(i) = floor(i / 4) mod THREADS
 * This program prints the real affinity reported by upc_threadof().
 *
 * Compile:  upcc part3_blocking.upc -o part3_blocking
 * Run:      upcrun -n 4 ./part3_blocking
 */
#include <stdio.h>
#include <upc.h>

shared [4] int A[32];

int main()
{
    if (MYTHREAD == 0)
    {
        printf("Block size = %d, THREADS = %d\n", (int)upc_blocksizeof(A), THREADS);
        for (int start = 0; start < 32; start += 4)
        {
            printf("A[%2d]-A[%2d] has affinity to thread %d\n",
                   start, start + 3, (int)upc_threadof(&A[start]));
        }
        printf("A[2]  -> thread %d\n", (int)upc_threadof(&A[2]));
        printf("A[6]  -> thread %d\n", (int)upc_threadof(&A[6]));
        printf("A[13] -> thread %d\n", (int)upc_threadof(&A[13]));
        printf("A[22] -> thread %d\n", (int)upc_threadof(&A[22]));
    }

    return 0;
}
