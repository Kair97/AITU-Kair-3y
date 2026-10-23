/* HPC Week 7 - PGAS and UPC
 * Part 5: Parallel Vector Addition  C[i] = A[i] + B[i],  N = 1000
 *
 * A[i] = i, B[i] = 2i, so the result must be C[i] = 3i.
 * upc_forall gives iteration i to the thread that has affinity to &A[i]
 * (or &C[i]), so every thread only writes elements stored in its own partition.
 *
 * Compile:  upcc part5_vector_add.upc -o part5_vector_add
 * Run:      upcrun -n 4 ./part5_vector_add
 */
#include <stdio.h>
#include <upc.h>

#define N 1000

shared int A[N];
shared int B[N];
shared int C[N];

/* how many iterations each thread executed (one element per thread) */
shared int work[THREADS];

int main()
{
    int i;
    int my_iterations = 0;

    /* Part 5: initialization, iteration i runs on the owner of A[i] */
    upc_forall(i = 0; i < N; i++; &A[i])
    {
        A[i] = i;
        B[i] = 2 * i;
    }

    upc_barrier;

    /* Part 5: vector addition, iteration i runs on the owner of C[i] */
    upc_forall(i = 0; i < N; i++; &C[i])
    {
        C[i] = A[i] + B[i];
        my_iterations++;
    }

    work[MYTHREAD] = my_iterations;

    upc_barrier;

    if (MYTHREAD == 0)
    {
        printf("C[0]   = %d\n", C[0]);
        printf("C[10]  = %d\n", C[10]);
        printf("C[999] = %d\n", C[999]);

        /* verify C[i] = 3i for every element */
        int errors = 0;
        for (i = 0; i < N; i++)
            if (C[i] != 3 * i)
                errors++;
        printf("Check C[i] == 3*i for all %d elements: %s (%d errors)\n",
               N, errors == 0 ? "PASSED" : "FAILED", errors);

        /* show that the work was divided among the threads */
        for (i = 0; i < THREADS; i++)
            printf("Thread %d computed %d elements of C\n", i, work[i]);
    }

    return 0;
}
