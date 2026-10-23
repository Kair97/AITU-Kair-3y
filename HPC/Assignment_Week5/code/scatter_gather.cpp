#include <iostream>
#include <sstream>
#include <mpi.h>

int main(int argc, char* argv[]) {

    MPI_Init(&argc, &argv);

    int rank;
    int size;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (size != 4) {
        if (rank == 0) {
            std::cout << "Please run this program with exactly 4 processes"
                      << std::endl;
        }
        MPI_Finalize();
        return 0;
    }

    int A[4] = {0, 0, 0, 0};
    int result[4] = {0, 0, 0, 0};

    // Only process 0 has the full input array
    if (rank == 0) {
        A[0] = 10;
        A[1] = 20;
        A[2] = 30;
        A[3] = 40;
    }

    // Each process receives one element
    int myValue = 0;
    MPI_Scatter(A, 1, MPI_INT, &myValue, 1, MPI_INT, 0, MPI_COMM_WORLD);

    int newValue = myValue * (rank + 1);

    std::ostringstream line;
    line << "Process " << rank << ": received " << myValue
         << ", " << myValue << " x " << (rank + 1)
         << " = " << newValue << "\n";
    std::cout << line.str();

    // Collect the modified values back on process 0
    MPI_Gather(&newValue, 1, MPI_INT, result, 1, MPI_INT,
               0, MPI_COMM_WORLD);

    if (rank == 0) {
        std::cout << std::endl << "Final array on process 0: {";
        for (int i = 0; i < 4; ++i) {
            std::cout << result[i];
            if (i < 3) {
                std::cout << ", ";
            }
        }
        std::cout << "}" << std::endl;
    }

    MPI_Finalize();

    return 0;
}
