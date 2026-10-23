/* HPC Week 7 - PGAS and UPC
 * Part 6: Observing Data Affinity
 *
 * shared int A[16] uses the DEFAULT block size (1), so the elements are
 * dealt to the threads cyclically: A[0]->T0, A[1]->T1, A[2]->T2, A[3]->T3, A[4]->T0 ...
 * upc_threadof(&A[i]) returns the thread that has affinity to A[i].
 *
 * Compile:  upcc part6_affinity.upc -o part6_affinity
 * Run:      upcrun -n 4 ./part6_affinity
 */
#include <stdio.h>
#include <upc.h>

shared int A[16];

int main()
{
    if (MYTHREAD == 0)
    {
        for (int i = 0; i < 16; ++i)
        {
            printf("A[%d] has affinity to thread %d\n",
                   i,
                   (int)upc_threadof(&A[i]));
        }
    }

    return 0;
}
