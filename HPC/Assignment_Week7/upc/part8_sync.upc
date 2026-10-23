/* HPC Week 7 - PGAS and UPC
 * Part 8: Synchronization
 *
 * Every thread writes its own element result[MYTHREAD] (local write).
 * Thread 0 then reads ALL elements, including the ones written by other
 * threads, so it must wait at upc_barrier until every thread has written.
 * Expected output: 0, 10, 20, 30 (with 4 threads).
 *
 * Compile:  upcc part8_sync.upc -o part8_sync
 * Run:      upcrun -n 4 ./part8_sync
 */
#include <stdio.h>
#include <upc.h>

shared int result[THREADS];

int main()
{
    result[MYTHREAD] = MYTHREAD * 10;

    /* Synchronization: no thread continues until all threads arrive here,
       so every result[i] has been written before thread 0 reads it. */
    upc_barrier;

    if (MYTHREAD == 0)
    {
        for (int i = 0; i < THREADS; ++i)
        {
            printf("result[%d] = %d\n",
                   i, result[i]);
        }
    }

    return 0;
}
