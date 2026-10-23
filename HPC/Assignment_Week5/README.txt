HPC Lab 5 (MPI) - how to build and run on Windows
=================================================

ONE-TIME SETUP (5 minutes)
1. Install BOTH files of Microsoft MPI (search "Microsoft MPI download"):
     msmpisetup.exe   (runtime: mpiexec)
     msmpisdk.msi     (SDK: mpi.h and msmpi.lib)
2. Close VS Code completely and open it again (so it sees the new paths).
   You also need g++ - the one from Dev-C++ is found automatically.

BUILD
   Double-click build.bat   (or in VS Code: Ctrl+Shift+B)
   It compiles the 6 programs in the code folder into the bin folder.

RUN AND TAKE SCREENSHOTS (Win+Shift+S)
   part1.bat             -> Figure 1 (1, 2 and 4 processes)
   part1_second_run.bat  -> Figure 2 (order changes)
   part2.bat             -> Figure 3
   part3.bat             -> Figure 4
   part4.bat             -> Figure 5
   part5_6.bat           -> Figure 6
   part7.bat             -> Figure 7
   part8.bat             -> Figure 8 + Table 5 (copy the three Time values)
   In VS Code: Terminal -> Run Task... -> choose the part.

FILL THE REPORT
   HPC_Lab5_MPI_Report_TEMPLATE.docx: paste each screenshot into its box,
   fill Table 5 (speedup = time with 1 process / time with p processes),
   replace [number] in the Introduction with your number of CPU cores
   (part8.bat prints it), then File -> Save As -> PDF.

IF A WINDOWS FIREWALL WINDOW APPEARS: click Allow.
