/* HPC Week 7 - PGAS and UPC
 * Part 7: Local and Non-Local Access (extra check for the Part 7 tables)
 *
 * shared int A[THREADS]: element A[i] has affinity to thread i.
 * An access is LOCAL for a thread if upc_threadof(&A[i]) == MYTHREAD,
 * otherwise it is NON-LOCAL (remote).
 *
 * Compile:  upcc part7_local_access.upc -o part7_local_access
 * Run:      upcrun -n 4 ./part7_local_access
 */
#include <stdio.h>
#include <upc.h>

shared int A[THREADS];

int main()
{
    /* print the view of thread 0 first, then thread 2 */
    for (int viewer = 0; viewer < THREADS; viewer += 2)
    {
        if (MYTHREAD == viewer)
        {
            printf("Thread %d:\n", MYTHREAD);
            for (int i = 0; i < THREADS; ++i)
            {
                printf("  A[%d] -> %s\n", i,
                       upc_threadof(&A[i]) == MYTHREAD ? "local" : "non-local");
            }
            fflush(stdout);
        }
        upc_barrier;
    }

    return 0;
}
