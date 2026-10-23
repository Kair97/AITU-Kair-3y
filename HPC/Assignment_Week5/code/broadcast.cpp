#include <iostream>
#include <sstream>
#include <mpi.h>

int main(int argc, char* argv[]) {

    MPI_Init(&argc, &argv);

    int rank;
    int size;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    long long N = 0;

    if (rank == 0) {
        N = 10000000;
    }

    // Before the broadcast only process 0 knows N
    std::ostringstream before;
    before << "Before broadcast, process " << rank << ": N = " << N << "\n";
    std::cout << before.str();

    // All processes call MPI_Bcast; process 0 is the root
    MPI_Bcast(&N, 1, MPI_LONG_LONG, 0, MPI_COMM_WORLD);

    // Wait so that all "before" lines are printed first
    MPI_Barrier(MPI_COMM_WORLD);

    std::ostringstream after;
    after << "Process " << rank << ": N = " << N << "\n";
    std::cout << after.str();

    MPI_Finalize();

    return 0;
}
