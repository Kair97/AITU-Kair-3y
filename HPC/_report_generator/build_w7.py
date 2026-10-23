"""Builds Assignment_Week7/HPC_W7_PGAS_UPC_Report.docx from the real UPC code and outputs."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from reportlib import Report

W7 = os.path.join(os.path.dirname(__file__), "..", "Assignment_Week7")
UPC = os.path.join(W7, "upc")


def rd(*parts):
    with open(os.path.join(UPC, *parts), encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r\n", "\n").strip("\n")


def out(name):
    """Terminal output of one program run, as saved by run_all.sh (starts with '$ upcrun ...')."""
    return rd("outputs", name + ".txt")


def compile_and_run(prog):
    return f"$ upcc {prog}.upc -o {prog}\n" + out(prog)


log = rd("outputs", "run_log.txt")
version = re.search(r"This is upcc.*?version ([\d.]+)", log, re.S)
version = version.group(1) if version else "2022.10.0"

r = Report()
r.title_page("Lab 7: PGAS and UPC Exercise",
             "Partitioned Global Address Space programming with Unified Parallel C",
             "21 October 2026")

# ------------------------------------------------------------------ Intro
r.h1("Introduction")
r.p("The goal of this lab was to understand the Partitioned Global Address Space (PGAS) programming "
    "model and to practice it with Unified Parallel C (UPC). In OpenMP all threads share one memory, "
    "and in MPI every process has its own memory and data is exchanged only through explicit "
    "messages. PGAS is in between: all threads see one global address space, but this space is "
    "divided into partitions, and every shared object physically lives in the partition of one "
    "thread (its affinity). In this lab I examined shared and private variables, calculated and "
    "observed data affinity, distributed loop iterations with upc_forall, and synchronized threads "
    "with upc_barrier.")
r.p(f"I used Berkeley UPC {version}, installed by following the course installation guide "
    "(download the source, configure with gcc/g++, make, make install, add opt/bin to PATH). On my "
    "Windows laptop I built it inside Cygwin, which provides the same Linux tools (bash, gcc, make, "
    "perl) as the recommended Ubuntu/WSL environment. Programs are compiled with upcc and started "
    "with upcrun, where -n gives the number of UPC threads:")
r._box("upcc program.upc -o program\nupcrun -n 4 ./program")
r._para(line=1.0)
r.p("Every source file starts with a comment that names its exercise part. To make building and "
    "running easier I wrote a script, run_all.sh, which compiles all programs and runs each of them "
    "with four threads, saving the output in the outputs folder.")
r.output("Berkeley UPC installation check",
         "$ which upcc\n" + re.search(r"upcc: (.*)", log).group(1) +
         "\n$ upcc --version\n" + "\n".join(
             l for l in log.split("===== part4_hello =====")[0].splitlines()[2:] if l.strip()))

# ------------------------------------------------------------------ Part 1
r.h1("Part 1. Understanding the PGAS Model")
r.p("Consider a program running with four threads T0, T1, T2, T3. Every thread has private memory, "
    "and part of the data belongs to the partitioned global address space.")
r.qa([
    ("What does PGAS stand for?", "Partitioned Global Address Space."),
    ("What is meant by a global address space?",
     "All threads can refer to the same shared variables and arrays by name, index or pointer, as in "
     "shared-memory programming, no matter in which physical memory the data is stored. Any thread can "
     "read or write any shared location with ordinary assignments."),
    ("Why is the global address space described as partitioned?",
     "Because the shared space is divided into parts, one part per thread. Each part is physically "
     "located in the local memory of one thread (on a cluster, on that thread's node)."),
    ("What is meant by the affinity of a shared data item?",
     "Affinity is the thread whose partition physically stores the shared item, i.e. its “owner”. "
     "For this thread access to the item is cheap; for the others it is more expensive."),
    ("What is a local memory access?",
     "An access by a thread to its own private data or to shared data that has affinity to this thread. "
     "It is an ordinary fast memory load or store."),
    ("What is a non-local memory access?",
     "An access by a thread to shared data that has affinity to another thread. It may require "
     "communication through the network (a remote get or put), so it has much higher latency."),
    ("Can a UPC thread access shared data that has affinity to another thread?",
     "Yes. Any thread can read or write any element of the shared space directly, for example "
     "x = A[5]; the compiler and runtime perform the remote access automatically. It is only slower than "
     "a local access."),
    ("What important difference exists between non-local access in MPI and non-local access in a PGAS model?",
     "In MPI a process cannot read another process's memory; the data must be sent with explicit "
     "messages in which both sides participate (MPI_Send/MPI_Recv). In PGAS a non-local access is an "
     "ordinary expression on a shared variable: the communication is implicit and one-sided, and the "
     "owner thread does not have to do anything."),
])

# ------------------------------------------------------------------ Part 2
r.h1("Part 2. Shared and Private Variables")
r.p("THREADS = 4, declarations: `shared int x;` `shared int y[THREADS];` `int z;`")
r.qa([
    ("How many copies of x exist?", "One. A shared scalar exists only once, for all threads."),
    ("Which thread has affinity to x?", "Thread 0. Shared scalars are always allocated in thread 0's partition."),
    ("How many elements does y contain?", "THREADS = 4 elements: y[0], y[1], y[2], y[3]."),
    ("Which thread has affinity to each element of y?",
     "With the default block size 1 the elements are distributed cyclically: y[i] has affinity to "
     "thread i (y[0] → T0, y[1] → T1, y[2] → T2, y[3] → T3)."),
    ("How many copies of z exist?",
     "Four. z is an ordinary (private) C variable, so every thread has its own copy."),
    ("Is z shared between the four threads?",
     "No. Each thread can access only its own copy of z; the other threads cannot see it."),
])
r.table("Shared and private variables (THREADS = 4)", ["Variable", "Shared / Private", "Affinity"],
        [["x", "Shared", "Thread 0"],
         ["y[0]", "Shared", "Thread 0"],
         ["y[1]", "Shared", "Thread 1"],
         ["y[2]", "Shared", "Thread 2"],
         ["y[3]", "Shared", "Thread 3"],
         ["z", "Private", "Each thread has its own copy (T0, T1, T2, T3)"]], [1800, 2600, 4955])

# ------------------------------------------------------------------ Part 3
r.h1("Part 3. Blocking and Affinity")
r.p("For `shared [4] int A[32];` with THREADS = 4 the affinity is thread(i) = ⌊i / 4⌋ mod 4. "
    "Blocks of 4 consecutive elements are dealt to the threads in round-robin order.")
r.table("Affinity of the blocks of A (block size 4)", ["Array Elements", "⌊i/4⌋ mod 4",
                                                       "Thread with Affinity"],
        [["A[0]–A[3]", "0 mod 4 = 0", "Thread 0"],
         ["A[4]–A[7]", "1 mod 4 = 1", "Thread 1"],
         ["A[8]–A[11]", "2 mod 4 = 2", "Thread 2"],
         ["A[12]–A[15]", "3 mod 4 = 3", "Thread 3"],
         ["A[16]–A[19]", "4 mod 4 = 0", "Thread 0"],
         ["A[20]–A[23]", "5 mod 4 = 1", "Thread 1"],
         ["A[24]–A[27]", "6 mod 4 = 2", "Thread 2"],
         ["A[28]–A[31]", "7 mod 4 = 3", "Thread 3"]], [3100, 3100, 3155])
r.p("To check the calculation I wrote a small extra program that prints the real affinity with "
    "upc_threadof(). Its output agrees with the table.")
r.code("part3_blocking.upc", rd("part3_blocking.upc"))
r.output("Real affinity of the blocked array (4 threads)", compile_and_run("part3_blocking"))
r.qa([
    ("Which thread has affinity to A[2]?", "⌊2/4⌋ = 0, 0 mod 4 = 0 → thread 0."),
    ("Which thread has affinity to A[6]?", "⌊6/4⌋ = 1, 1 mod 4 = 1 → thread 1."),
    ("Which thread has affinity to A[13]?", "⌊13/4⌋ = 3, 3 mod 4 = 3 → thread 3."),
    ("Which thread has affinity to A[22]?", "⌊22/4⌋ = 5, 5 mod 4 = 1 → thread 1."),
    ("Why might the choice of block size affect program performance?",
     "The block size decides which thread owns which elements, and therefore how many accesses of the "
     "algorithm are local and how many are remote. If a thread works on neighbouring elements (for "
     "example A[i] and A[i+1] in a stencil), large blocks keep them on the same thread, while block "
     "size 1 puts every neighbour on another thread. Blocks that are too large cause load imbalance "
     "(some threads own much more data, or none), and contiguous blocks also allow efficient bulk "
     "transfers."),
])

# ------------------------------------------------------------------ Part 4
r.h1("Part 4. First UPC Program")
r.p("The program prints the thread number and the total number of threads. I ran it with four UPC "
    "threads three times to compare the order of the messages.")
r.code("part4_hello.upc", rd("part4_hello.upc"))
r.output("Output of part4_hello with 4 UPC threads (first run)", compile_and_run("part4_hello"))
r.output("Second and third runs with 4 threads",
         out("part4_hello_run2") + "\n" + out("part4_hello_run3"))
r.table("Messages printed by each thread", ["Thread", "Printed Message"],
        [[str(t), f"Hello from thread {t} of 4"] for t in range(4)], [2000, 7355])
order_runs = []
for name in ("part4_hello", "part4_hello_run2", "part4_hello_run3"):
    order_runs.append(", ".join(re.findall(r"Hello from thread (\d+)", out(name))))
r.p("The order of the lines in the three runs was: " + "; ".join(order_runs) + ". " +
    ("The order changed between the runs." if len(set(order_runs)) > 1 else
     "In these runs the order happened to be the same, but it is not guaranteed: the threads run "
     "concurrently and print independently."))
r.qa([
    ("What does MYTHREAD represent?",
     "The index of the thread that executes the code, from 0 to THREADS−1 (like the rank in MPI)."),
    ("What does THREADS represent?",
     "The total number of UPC threads running the program (like the communicator size in MPI). Here it "
     "is set at run time by upcrun -n 4."),
    ("Does every UPC thread execute the same program?",
     "Yes. UPC uses the SPMD model (Single Program, Multiple Data): every thread runs the whole main() "
     "function; the threads behave differently only through conditions on MYTHREAD."),
    ("Is the order of the printed messages guaranteed?",
     "No. The threads run concurrently and are scheduled independently, so the order of the output "
     "lines may change from run to run."),
    ("In what way is this execution model similar to MPI?",
     "Both are SPMD: a fixed number of copies of the same program are started at launch (upcrun is "
     "like mpirun), each copy has its own ID (MYTHREAD / rank) and knows the total number (THREADS / "
     "size), and each has its own private variables. The program decides the work of each copy from "
     "its ID."),
])

# ------------------------------------------------------------------ Part 5
r.h1("Part 5. Parallel Vector Addition")
r.p("The program uses three shared arrays of N = 1000 elements, initializes A[i] = i and "
    "B[i] = 2i, and calculates C[i] = A[i] + B[i] with upc_forall. The affinity expression &C[i] "
    "makes iteration i run on the thread that owns C[i]. I added a check of all 1000 elements and a "
    "shared counter array that shows how many elements each thread calculated.")
r.code("part5_vector_add.upc", rd("part5_vector_add.upc"))
r.output("Output of part5_vector_add with 4 UPC threads", compile_and_run("part5_vector_add"))
r.p("The output confirms that C[i] = 3i: C[0] = 0, C[10] = 30, C[999] = 2997, and all 1000 elements "
    "passed the check. Each of the four threads calculated 250 elements.")
r.h2("Questions")
r.qa([
    ("Can different values of Cᵢ be calculated independently?",
     "Yes. C[i] depends only on A[i] and B[i], there are no dependencies between iterations, so all "
     "elements can be computed in parallel in any order."),
    ("What is the purpose of upc_forall?",
     "It is a work-sharing parallel loop: it distributes the iterations among the threads so that "
     "every iteration is executed by exactly one thread, chosen by the affinity expression."),
    ("What does the fourth expression of upc_forall specify?",
     "The affinity expression, which decides which thread executes iteration i. If it is a "
     "pointer-to-shared such as &C[i], the iteration is executed by the thread that has affinity to "
     "C[i]; if it is an integer, by thread (value mod THREADS); if it is `continue`, every thread "
     "executes all iterations."),
    ("Why is distributing work according to data affinity potentially useful?",
     "Then every thread works mostly on data stored in its own partition, so the accesses are local "
     "and no communication is needed. A, B and C have the same layout, so in this program every "
     "access in the addition loop is local. If the data is evenly distributed, the work is also "
     "balanced."),
    ("Does every thread calculate all N elements?",
     "No. Each thread calculates only the elements that have affinity to it: N / THREADS = 1000 / 4 = "
     "250 elements, as the output shows."),
])

# ------------------------------------------------------------------ Part 6
r.h1("Part 6. Observing Data Affinity")
r.p("For `shared int A[16];` with four threads, thread 0 prints upc_threadof(&A[i]) for every "
    "element.")
r.code("part6_affinity.upc", rd("part6_affinity.upc"))
r.output("Output of part6_affinity with 4 UPC threads", compile_and_run("part6_affinity"))
aff = dict(re.findall(r"A\[(\d+)\] has affinity to thread (\d+)", out("part6_affinity")))
r.table("Affinity of the elements of A (from the output)", ["Element", "Thread with Affinity"],
        [[f"A[{i}]", f"Thread {aff.get(str(i), '?')}"] for i in range(8)], [3000, 6355])
r.qa([
    ("What is the default block size of a UPC shared array?",
     "1. Without a layout qualifier the elements are distributed cyclically, one element per thread."),
    ("Does the distribution repeat after all threads receive one block?",
     "Yes. After A[0]–A[3] have been given to threads 0–3, A[4] goes to thread 0 again: the "
     "pattern repeats round-robin, thread = i mod THREADS (A[8] → T0, …, A[15] → T3)."),
    ("Would accessing an element having affinity to MYTHREAD normally be considered local or non-local?",
     "Local."),
])

# ------------------------------------------------------------------ Part 7
r.h1("Part 7. Local and Non-Local Access")
r.p("For `shared int A[THREADS];` with THREADS = 4, element A[i] has affinity to thread i. An access "
    "is local for a thread only if the element has affinity to that thread.")
r.table("Accesses from the point of view of thread 0", ["Access", "Local / Non-local"],
        [["A[0]", "Local"], ["A[1]", "Non-local"], ["A[2]", "Non-local"], ["A[3]", "Non-local"]],
        [3000, 6355])
r.table("Accesses from the point of view of thread 2", ["Access", "Local / Non-local"],
        [["A[0]", "Non-local"], ["A[1]", "Non-local"], ["A[2]", "Local"], ["A[3]", "Non-local"]],
        [3000, 6355])
r.p("I checked the tables with a short program in which threads 0 and 2 compare upc_threadof(&A[i]) "
    "with MYTHREAD:")
r.code("part7_local_access.upc", rd("part7_local_access.upc"))
r.output("Output of part7_local_access with 4 UPC threads", compile_and_run("part7_local_access"))
r.qa([
    ("Why can excessive non-local accesses reduce performance?",
     "Every non-local access needs communication through the interconnect: its latency is microseconds "
     "instead of nanoseconds for local memory, and it adds runtime overhead. Fine-grained remote "
     "accesses of single elements are especially expensive, so a program with many of them spends most "
     "of its time waiting for communication."),
    ("Why should work preferably be assigned to a thread that has affinity to the data being processed?",
     "Then the thread accesses its data locally (“owner computes”), with fast memory "
     "operations and no network traffic, so the program runs faster and scales better."),
    ("How is this idea related to data locality discussed earlier in the course?",
     "It is the same principle as “moving computation to the data” in MapReduce, where a map "
     "task is scheduled on the node that stores its input block. In UPC upc_forall with an affinity "
     "expression runs each iteration where its data lives. In both cases we avoid moving data, because "
     "data movement is more expensive than computation (the same idea as cache and NUMA locality)."),
])

# ------------------------------------------------------------------ Part 8
r.h1("Part 8. Synchronization")
r.p("Every thread writes its own element result[MYTHREAD] = MYTHREAD * 10, and thread 0 then prints "
    "all elements. I added upc_barrier between the write and the read.")
r.code("part8_sync.upc", rd("part8_sync.upc"))
r.output("Output of part8_sync with 4 UPC threads", compile_and_run("part8_sync"))
r.p("The output shows the expected values 0, 10, 20 and 30.")
r.h2("Questions")
r.qa([
    ("Why is a barrier required before thread 0 reads all results?",
     "Thread 0 reads result[1], result[2] and result[3], which are written by other threads. Without a "
     "barrier thread 0 could read them before the other threads have written them. upc_barrier "
     "guarantees that every thread has finished its write (and that the write is complete and visible) "
     "before any thread continues."),
    ("What does a thread do when it reaches upc_barrier before the other threads?",
     "It waits (blocks) at the barrier until all THREADS threads have reached it; then all of them "
     "continue."),
    ("What potential problem could occur if the barrier were removed?",
     "A race condition: thread 0 could print old values (for example 0 instead of 10, 20 or 30) for "
     "elements that are not written yet. The result would be nondeterministic – it might look "
     "correct in some runs and be wrong in others."),
    ("Does UPC automatically synchronize threads after every shared-memory operation?",
     "No. Threads run asynchronously. The programmer has to synchronize explicitly with upc_barrier, "
     "upc_notify/upc_wait, locks or upc_fence where the order of accesses matters."),
])

# ------------------------------------------------------------------ Part 9
r.h1("Part 9. Shared Pointers")
r.p("Declarations: `int *p1;` `shared int *p2;` `int *shared p3;` `shared int *shared p4;` "
    "The word shared before int describes the data pointed to; the word shared after the * "
    "describes where the pointer variable itself is stored.")
r.table("Pointer location and pointed-to data", ["Pointer", "Pointer Location", "Pointed-to Data"],
        [["p1  (int *p1)", "Private", "Private"],
         ["p2  (shared int *p2)", "Private", "Shared"],
         ["p3  (int *shared p3)", "Shared", "Private"],
         ["p4  (shared int *shared p4)", "Shared", "Shared"]], [3600, 2800, 2955])
r.qa([
    ("Which pointer type can be used to access arbitrary locations in the shared address space?",
     "A pointer-to-shared, `shared int *` (p2, and p4, which is a pointer-to-shared that is itself "
     "stored in shared space). Normally p2 is used: each thread keeps a private pointer to shared data."),
    ("What is meant by a pointer-to-shared?",
     "A pointer whose target is in the shared address space. Besides the address it stores which thread "
     "the target has affinity to and the phase (position inside the block), and pointer arithmetic "
     "follows the blocked layout across the threads, so p2++ can move to an element of another thread."),
    ("What locations may an ordinary C pointer safely reference in the UPC memory model?",
     "Only the private memory of its own thread, plus shared data that has affinity to its own thread "
     "(after casting a pointer-to-shared to a local pointer). It must not be used for shared data of "
     "other threads or for other threads' private memory; this is why a shared pointer-to-private "
     "such as p3 is not useful."),
])

# ------------------------------------------------------------------ Part 10
r.h1("Part 10. Dynamic Shared Memory")
r.qa([
    ("Which operation is collective?",
     "upc_all_alloc(nblocks, nbytes). All threads must call it with the same arguments."),
    ("Which operation is normally expected to be called by one thread?",
     "upc_global_alloc(nblocks, nbytes). It is not collective: one thread calls it, the memory is "
     "distributed over all threads, and the pointer is returned only to the calling thread (it has to "
     "share it with the others, for example through a shared pointer variable)."),
    ("When upc_all_alloc() is called, do all threads receive the same shared pointer?",
     "Yes. All threads get the same pointer-to-shared value that points to the same distributed object."),
    ("What function is used to free dynamically allocated shared memory?",
     "upc_free(ptr) (UPC 1.3 also has the collective version upc_all_free)."),
])

# ------------------------------------------------------------------ Part 11
r.h1("Part 11. Comparing Programming Models")
r.table("Comparison of OpenMP, MPI and PGAS/UPC",
        ["Model", "Multiple Memories", "Non-local Access", "Explicit Messages"],
        [["OpenMP", "No – one shared memory (one node)",
          "Not needed: every thread accesses all shared data directly", "No"],
         ["MPI", "Yes – a separate memory per process",
          "Not directly; only by receiving the data in a message", "Yes"],
         ["PGAS / UPC", "Yes – the global space is partitioned among threads",
          "Yes, directly through shared variables (implicit, one-sided)", "No"]],
        [1700, 2700, 3255, 1700])
r.qa([
    ("What feature of PGAS makes it look similar to shared-memory programming?",
     "The global address space: shared variables and arrays are accessible from every thread by name "
     "and index with ordinary reads and assignments, without writing messages."),
    ("What feature of PGAS makes data locality still important?",
     "The partitioning and affinity: each shared element physically belongs to one thread, and "
     "accessing it from another thread is much slower, so performance depends on keeping accesses local."),
    ("In MPI, how would a process normally obtain data stored by another process?",
     "Through explicit message passing: the owner calls MPI_Send and the receiver calls MPI_Recv, or "
     "they use a collective operation such as MPI_Bcast or MPI_Scatter."),
    ("In UPC, how can a thread obtain shared data having affinity to another thread?",
     "Simply by reading it, e.g. `int v = A[i];` (or with upc_memget for a block of data). The runtime "
     "performs the remote read automatically, and the owner thread does not participate."),
    ("Why can PGAS be viewed as a model between traditional shared-memory and message-passing programming?",
     "It takes the convenient global view and direct one-sided access of shared memory, and the "
     "explicit data distribution and locality awareness of message passing. It therefore runs on "
     "distributed-memory clusters like MPI, but is programmed almost like shared memory."),
])

# ------------------------------------------------------------------ Part 12
r.h1("Part 12. Short Discussion")
r.qa([
    ("What is data affinity in PGAS?",
     "The association between a shared data item and the thread in whose partition it is physically "
     "stored. Access to it is local for that thread and non-local for all other threads."),
    ("What is the difference between shared and private data in UPC?",
     "Shared data (declared with `shared`) exists once in the global address space, can be accessed "
     "by all threads and has affinity to one thread. Private data (ordinary C variables) exists in a "
     "separate copy for every thread and can be accessed only by that thread, always locally."),
    ("What is the purpose of a blocked shared array?",
     "It controls how the elements are distributed: contiguous blocks of the chosen size are given to "
     "the threads in turn. This lets the programmer match the data layout to the work of each thread "
     "(e.g. shared [N/THREADS] for one contiguous chunk per thread) to improve locality and balance."),
    ("What is the purpose of upc_forall?",
     "To share the iterations of a loop among the threads, using an affinity expression so that each "
     "iteration is executed once, by the thread that owns the data it processes."),
    ("Why are local accesses generally preferable to non-local accesses?",
     "A local access is an ordinary memory operation, while a non-local access requires communication "
     "with much higher latency and overhead. Programs with mostly local accesses run faster and scale "
     "better."),
    ("What is the purpose of upc_barrier?",
     "It is a global synchronization point: no thread continues until all threads have reached it, and "
     "all shared accesses before it are complete. It separates phases of the program, such as "
     "initialization and computation."),
    ("What is the difference between a blocking barrier and a split-phase barrier?",
     "A blocking barrier (upc_barrier) makes the thread wait idle until everyone arrives. A split-phase "
     "barrier is divided into upc_notify, which signals arrival without waiting, and upc_wait, which "
     "waits for the others. Between them the thread can do independent local work, so the waiting "
     "time overlaps with useful computation."),
    ("What problem can locks solve when several threads write to the same shared data?",
     "Race conditions and lost updates. For example, if two threads execute sum = sum + x at the same "
     "time, both may read the old value and one update is lost. upc_lock/upc_unlock give mutual "
     "exclusion, so only one thread at a time executes the critical section."),
    ("What is one major conceptual difference between UPC and MPI?",
     "MPI processes have separate address spaces and communicate only by explicit two-sided messages, "
     "while UPC threads share a global address space and read or write remote data directly with "
     "implicit one-sided communication."),
    ("What is one major conceptual difference between UPC and OpenMP?",
     "OpenMP assumes one physically shared memory on a single node, where all memory is equally close "
     "to every thread and there is no affinity. UPC works on distributed memory: the shared space is "
     "partitioned, every element has affinity to one thread, and the programmer must care about "
     "locality. UPC is also SPMD from the start, while OpenMP uses fork-join parallel regions."),
])

# ------------------------------------------------------------------ Conclusion
r.h1("Conclusion")
r.p("In this lab I installed Berkeley UPC and used it to study the PGAS model. The thread "
    "identification program showed the SPMD execution model, which is very similar to MPI. The vector "
    "addition showed that upc_forall with an affinity expression divides the work so that every "
    "thread computes only its own 250 elements with local accesses. The affinity experiments "
    "confirmed the cyclic default distribution and the formula ⌊i / block size⌋ mod THREADS "
    "for blocked arrays. The synchronization experiment showed that UPC does not synchronize threads "
    "automatically and a barrier is needed before reading data written by other threads. PGAS gives "
    "the simplicity of a global address space, but good performance still depends on data locality.")

r.h1("Appendix. Submitted files")
r.table("Files in the submission", ["File", "Content"],
        [["part4_hello.upc", "First UPC thread-identification program (Part 4)"],
         ["part5_vector_add.upc", "Parallel vector addition with upc_forall (Part 5)"],
         ["part6_affinity.upc", "Data-affinity experiment (Part 6)"],
         ["part8_sync.upc", "Synchronization experiment with upc_barrier (Part 8)"],
         ["part3_blocking.upc, part7_local_access.upc", "Extra checks for the Part 3 and Part 7 tables"],
         ["outputs/*.txt, outputs/run_log.txt", "Real outputs of all programs with 4 threads"],
         ["run_all.sh", "Compiles and runs all programs with upcc / upcrun"]], [4300, 5055])

dst = os.path.join(W7, "HPC_W7_PGAS_UPC_Report.docx")
r.save(dst)
print("saved", os.path.abspath(dst))
