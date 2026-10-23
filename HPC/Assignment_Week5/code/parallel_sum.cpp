#include <iostream>
#include <sstream>
#include <cstdlib>
#include <mpi.h>

int main(int argc, char* argv[]) {

    MPI_Init(&argc, &argv);

    int rank;
    int size;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    // Part 5: only process 0 defines N, then broadcasts it.
    // For Part 8, a larger N can be given on the command line,
    // for example: mpiexec -n 4 parallel_sum.exe 2000000000
    long long N = 0;

    if (rank == 0) {
        N = 10000000;
        if (argc > 1) {
            N = std::atoll(argv[1]);
        }
    }

    MPI_Bcast(&N, 1, MPI_LONG_LONG, 0, MPI_COMM_WORLD);

    // Part 8: start all processes together before timing
    MPI_Barrier(MPI_COMM_WORLD);
    double startTime = MPI_Wtime();

    // Divide the interval 1..N among the processes
    long long start = rank * N / size + 1;
    long long end = (rank + 1) * N / size;

    // Local sum with a loop (no formula)
    long long local_sum = 0;

    for (long long i = start; i <= end; ++i) {
        local_sum += i;
    }

    // Part 6: combine local sums on process 0
    long long total_sum = 0;

    MPI_Reduce(&local_sum, &total_sum, 1, MPI_LONG_LONG,
               MPI_SUM, 0, MPI_COMM_WORLD);

    double finishTime = MPI_Wtime();
    double elapsed = finishTime - startTime;

    std::ostringstream line;
    line << "Process " << rank << ": start = " << start
         << ", end = " << end << ", local sum = " << local_sum << "\n";
    std::cout << line.str();

    // Only process 0 prints the final result
    if (rank == 0) {

        long long expected = N * (N + 1) / 2;

        std::cout << std::endl;
        std::cout << "N = " << N << ", processes = " << size << std::endl;
        std::cout << "Total sum (MPI_Reduce): " << total_sum << std::endl;
        std::cout << "Formula N(N+1)/2:       " << expected << std::endl;
        std::cout << (total_sum == expected ? "Result is correct"
                                            : "Result is WRONG")
                  << std::endl;
        std::cout << "Time = " << elapsed << " seconds" << std::endl;
    }

    MPI_Finalize();

    return 0;
}
