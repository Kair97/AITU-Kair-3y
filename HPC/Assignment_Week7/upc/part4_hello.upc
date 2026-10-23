/* HPC Week 7 - PGAS and UPC
 * Part 4: First UPC Program (thread identification)
 *
 * Every UPC thread runs this same program (SPMD).
 * MYTHREAD = index of the current thread (0 .. THREADS-1)
 * THREADS  = total number of UPC threads
 *
 * Compile:  upcc part4_hello.upc -o part4_hello
 * Run:      upcrun -n 4 ./part4_hello
 */
#include <stdio.h>
#include <upc.h>

int main()
{
    printf("Hello from thread %d of %d\n",
           MYTHREAD, THREADS);

    return 0;
}
