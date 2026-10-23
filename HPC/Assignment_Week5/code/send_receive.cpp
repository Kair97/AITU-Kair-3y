#include <iostream>
#include <mpi.h>

int main(int argc, char* argv[]) {

    MPI_Init(&argc, &argv);

    int rank;
    int size;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (size != 2) {
        if (rank == 0) {
            std::cout << "Please run this program with exactly 2 processes"
                      << std::endl;
        }
        MPI_Finalize();
        return 0;
    }

    const int TAG = 0;

    if (rank == 0) {

        int value = 100;

        // Send value to process 1
        MPI_Send(&value, 1, MPI_INT, 1, TAG, MPI_COMM_WORLD);

        std::cout << "Process 0 sent value " << value
                  << " to process 1" << std::endl;
    }
    else if (rank == 1) {

        int value;

        // Receive value from process 0
        MPI_Recv(&value, 1, MPI_INT, 0, TAG, MPI_COMM_WORLD,
                 MPI_STATUS_IGNORE);

        std::cout << "Process 1 received value " << value
                  << " from process 0" << std::endl;

        value = value * 2;

        std::cout << "Result = "
                  << value
                  << std::endl;
    }

    MPI_Finalize();

    return 0;
}
