#include <iostream>
#include <sstream>
#include <mpi.h>

int main(int argc, char* argv[]) {

    MPI_Init(&argc, &argv);

    int rank;
    int size;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    // Calculate a value using the rank
    int x = (rank + 1) * (rank + 1);

    // Print rank and result (one complete line per process)
    std::ostringstream line;
    line << "Process " << rank << ": x = (" << rank << " + 1)^2 = "
         << x << "\n";
    std::cout << line.str();

    MPI_Finalize();

    return 0;
}
