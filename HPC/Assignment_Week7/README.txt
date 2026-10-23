HPC Week 7 - PGAS and UPC Exercise
(assignment: ..\hpc_w7.pdf, install guide: ..\berkeley_upc_installation_guide.pdf)
==================================================================================

EVERYTHING IS ALREADY DONE. What to upload:

   1. HPC_W7_PGAS_UPC_Report.pdf   <- the report (all tables + all answers + code + real outputs)
   2. HPC_W7_Submission.zip        <- the .upc programs + their real outputs

   If the teacher wants a Word file instead of PDF, upload HPC_W7_PGAS_UPC_Report.docx.

Submission list from the assignment -> file:
   1. first UPC thread-identification program -> upc\part4_hello.upc
   2. parallel vector addition program        -> upc\part5_vector_add.upc
   3. data-affinity experiment                -> upc\part6_affinity.upc
   4. synchronization experiment              -> upc\part8_sync.upc
   5. completed affinity / memory tables      -> in the report (Parts 2, 3, 6, 7, 9, 11)
   6. answers to all questions                -> in the report
   Extra: upc\part3_blocking.upc and upc\part7_local_access.upc print the real affinity
          for the Part 3 and Part 7 tables.  upc\outputs\ = real outputs with 4 threads.


UPC IS ALREADY INSTALLED ON THIS LAPTOP
---------------------------------------
WSL (Ubuntu) is not installed on this laptop, so Berkeley UPC 2022.10.0 was built
inside CYGWIN (a Linux-like terminal for Windows, no admin rights needed), using
exactly the steps of the install guide (configure CC=gcc CXX=g++ --prefix=$HOME/berkeley_upc,
make, make install, PATH += $HOME/berkeley_upc/opt/bin).

   Cygwin is in:            C:\Users\orynb\cygwin64
   Berkeley UPC is in:      C:\Users\orynb\berkeley_upc     (upcc and upcrun are in opt\bin)
   Build files / source:    C:\Users\orynb\hpc\w7
   PATH for every Cygwin terminal is set in C:\Users\orynb\cygwin64\etc\profile.d\berkeley_upc.sh

HOW TO RUN THE PROGRAMS (defence / screenshots)
   1. Double-click  open_upc_terminal.bat  (in this folder).
      A Cygwin terminal opens already inside the upc folder, with upcc in PATH.
   2. Type:
        upcc part4_hello.upc -o part4_hello
        upcrun -n 4 ./part4_hello

        upcc part5_vector_add.upc -o part5_vector_add
        upcrun -n 4 ./part5_vector_add

        upcc part6_affinity.upc -o part6_affinity
        upcrun -n 4 ./part6_affinity

        upcc part8_sync.upc -o part8_sync
        upcrun -n 4 ./part8_sync

      or just:   bash run_all.sh      (compiles + runs everything, saves outputs\)

   NOTE: Berkeley UPC's upcc sends the UPC code to the official Berkeley online
   translator (upc-translator.lbl.gov) and then compiles the result with gcc locally.
   So compiling needs INTERNET. Running (upcrun) does not.


IF YOU EVER NEED TO INSTALL IT ON ANOTHER PC (the official way from the guide)
------------------------------------------------------------------------------
Windows: open PowerShell AS ADMINISTRATOR ->  wsl --install  -> reboot -> open "Ubuntu", then:
   sudo apt update
   sudo apt install build-essential make perl wget ca-certificates
   mkdir -p ~/hpc/w7 && cd ~/hpc/w7
   wget https://upc.lbl.gov/download/release/berkeley_upc-2022.10.0.tar.gz
   tar -xzf berkeley_upc-2022.10.0.tar.gz
   mkdir -p bupc-build && cd bupc-build
   ../berkeley_upc-2022.10.0/configure CC=gcc CXX=g++ --prefix="$HOME/berkeley_upc"
   make -j2
   make install
   echo 'export PATH="$HOME/berkeley_upc/opt/bin:$PATH"' >> ~/.bashrc
   source ~/.bashrc
   which upcc upcrun


KEY ANSWERS (to remember for the defence)
-----------------------------------------
PGAS = Partitioned Global Address Space. Affinity = which thread's memory stores the item.
shared int x;          -> 1 copy, thread 0
shared int y[THREADS]; -> y[i] on thread i (default block size = 1, cyclic)
int z;                 -> private, 4 copies (one per thread)
shared [4] int A[32];  -> thread = floor(i/4) mod 4:  A[2]->T0, A[6]->T1, A[13]->T3, A[22]->T1
Vector add: C[i] = 3i (C[0]=0, C[10]=30, C[999]=2997), each of 4 threads computes 250 elements
upc_forall 4th expression = affinity: iteration i runs on the thread that owns &C[i]
Barrier: thread 0 must wait until all threads wrote result[] -> prints 0, 10, 20, 30
Pointers: p1 private->private, p2 private->shared, p3 shared->private, p4 shared->shared
upc_all_alloc = collective; upc_global_alloc = called by one thread; free with upc_free
MPI = explicit messages; UPC = direct one-sided access to remote shared data; OpenMP = one memory
