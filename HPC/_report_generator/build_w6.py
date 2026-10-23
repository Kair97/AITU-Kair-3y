"""Builds Assignment_Week6/HPC_W6_MapReduce_Report.docx from the real code and outputs."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from reportlib import Report

W6 = os.path.join(os.path.dirname(__file__), "..", "Assignment_Week6")
MR = os.path.join(W6, "mapreduce")


def rd(*parts):
    with open(os.path.join(MR, *parts), encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n").rstrip("\n")


def term(*pairs):
    """Build a terminal transcript from (command, output-file-or-text) pairs."""
    out = []
    for cmd, body in pairs:
        out.append("$ " + cmd)
        if body is not None:
            out.append(body)
    return "\n".join(out)


r = Report()
r.title_page("Lab 6: MapReduce Exercise",
             "Simulating the MapReduce programming model with Python and sort",
             "21 October 2026")

# ------------------------------------------------------------------ Intro
r.h1("Introduction")
r.p("The goal of this lab was to understand the MapReduce programming model and the way data "
    "flows through it. In MapReduce the programmer writes only two functions: a mapper, which turns "
    "every input record into intermediate key–value pairs, and a reducer, which receives all "
    "values of one key and combines them into the final result. Everything in between – "
    "splitting the input, scheduling tasks, moving data, grouping by key and recovering from "
    "failures – is done by the runtime.")
r.p("A Hadoop cluster was not required. I simulated the three stages with ordinary command-line "
    "tools: the mapper and the reducer are Python 3 programs that read standard input and write "
    "standard output, and the shuffle and sort stage is simulated with the standard `sort` "
    "command connected by pipes:")
r._box("python3 mapper.py < input.txt | sort | python3 reducer.py")
r._para(line=1.0)
r.p("I worked on Windows in the Git Bash terminal (it provides `sort`, `wc`, `cat` and pipes, "
    "the same as Linux/WSL) with Python 3.14. On Windows the interpreter is called `python` "
    "instead of `python3`; the programs are identical. To make every experiment repeatable I "
    "wrote one script, `run_all.sh`, that runs all pipelines from the assignment and saves every "
    "result in the `outputs` folder. The script sets `LC_ALL=C` so that `sort` orders lines byte "
    "by byte and gives the same order on every machine.")

# ------------------------------------------------------------------ Part 1
r.h1("Part 1. Understanding Map and Reduce")
r.p("Input documents: doc1 = “data science data”, doc2 = “science needs data”. "
    "The Word Count mapper emits (word, 1) for every occurrence of a word.")
r.h2("1. Mapper output")
r.table("Mapper output", ["Document", "Mapper Output"],
        [["doc1", "(data, 1), (science, 1), (data, 1)"],
         ["doc2", "(science, 1), (needs, 1), (data, 1)"]], [2000, 7355])
r.h2("2. Shuffle and sort")
r.table("Values grouped by key", ["Key", "Grouped values"],
        [["data", "[1, 1, 1]"], ["science", "[1, 1]"], ["needs", "[1]"]], [3000, 6355])
r.h2("3. Reduce")
r.p("The reducer adds the values of each key: count(w) = Σ vᵢ.")
r.table("Final reduce output", ["Key", "Final output"],
        [["data", "(data, 3)"], ["science", "(science, 2)"], ["needs", "(needs, 1)"]], [3000, 6355])
r.h2("Answers")
r.qa([
    ("What is the input key to the mapper in a document-processing MapReduce application?",
     "The identifier of the piece of input: the document name / document ID (in Hadoop's default "
     "text input format it is the byte offset of the line in the file). For Word Count the input "
     "key is usually ignored."),
    ("What is the input value?",
     "The content of the document (or of one line of it), i.e. the text that the mapper "
     "splits into words."),
    ("What key is produced by the Word Count mapper?",
     "The word itself. Each output pair is (word, 1)."),
    ("What does the shuffle and sort stage do?",
     "It collects the intermediate pairs produced by all mappers, sends every pair to the reducer "
     "responsible for its key, sorts the pairs by key and groups all values that have the same key, "
     "so that the reducer receives (key, [v1, v2, …])."),
    ("Why must all intermediate values having the same key reach the same reducer?",
     "Because the reducer must see the complete list of values to compute the correct final result "
     "for that key. If the values of “data” were split between two reducers, one would "
     "output (data, 2) and the other (data, 1): the answer would be wrong and the key would appear "
     "twice in the output."),
])

# ------------------------------------------------------------------ Part 2
r.h1("Part 2. Implementing Word Count")
r.p("I created `input.txt` with the five lines suggested in the assignment:")
r._box(rd("input.txt"))
r._para(line=1.0)
r.p("The mapper reads standard input, converts every line to lowercase, extracts words with the "
    "regular expression `[a-z0-9']+` and prints one tab-separated pair `word<TAB>1` per word.")
r.code("mapper.py", rd("mapper.py"))
r.output("Mapper output for input.txt (saved as outputs/map_output.txt)",
         term(("python3 mapper.py < input.txt > map_output.txt", None),
              ("cat map_output.txt", rd("outputs", "map_output.txt")),
              ("wc -l map_output.txt", "32 map_output.txt")))
r.h2("Shuffle and sort")
r.output("Mapper output after sort: equal keys become adjacent",
         term(("python3 mapper.py < input.txt | sort", rd("outputs", "sorted_output.txt"))))
r.qa([
    ("Does sort calculate the word counts?",
     "No. `sort` only reorders the lines; it does not add anything. The 32 lines after sorting are "
     "exactly the same 32 pairs (word, 1) as before, only in a different order. The counting is done "
     "by the reducer."),
    ("What useful property does sorting provide to the reducer?",
     "All pairs with the same key arrive one after another (they are adjacent). The reducer can "
     "therefore process the stream in a single pass, keeping only the current word and its running "
     "sum in memory; as soon as the word changes, the previous word is complete and can be printed. "
     "It does not need a dictionary of all words."),
])
r.h2("Reducer")
r.p("The reducer keeps `current_word` and `current_count`. If the next pair has the same word it "
    "adds the count, otherwise it prints the finished word and starts a new one. After the loop it "
    "prints the last word.")
r.code("reducer.py", rd("reducer.py"))
r.output("Complete MapReduce pipeline: final Word Count result (outputs/output.txt)",
         term(("python3 mapper.py < input.txt | sort | python3 reducer.py > output.txt", None),
              ("cat output.txt", rd("outputs", "output.txt"))))
r.p("The result is correct: “can” and “data” appear three times in the text, "
    "“distributed”, “mapreduce”, “parallel” and “process” "
    "twice, and all other words once (32 words in total, 24 different words).")

# ------------------------------------------------------------------ Part 3
r.h1("Part 3. Follow the Data Flow")
r.p("Input (`colors.txt`):")
r._box(rd("colors.txt"))
r._para(line=1.0)
r.table("Data after each stage", ["Map Output", "After Shuffle and Sort", "Final Reduce Output"],
        [["red 1\nblue 1\nred 1", "blue 1\nblue 1\nblue 1", "blue 3"],
         ["blue 1\ngreen 1", "green 1\ngreen 1", "green 2"],
         ["red 1\ngreen 1\nblue 1", "red 1\nred 1\nred 1", "red 3"]], [3118, 3118, 3119])
r.output("Real output of each stage for colors.txt",
         term(("python3 mapper.py < colors.txt", rd("outputs", "colors_map_output.txt")),
              ("python3 mapper.py < colors.txt | sort", rd("outputs", "colors_sorted.txt")),
              ("python3 mapper.py < colors.txt | sort | python3 reducer.py",
               rd("outputs", "colors_output.txt"))))
r.qa([
    ("Does a mapper need to know the final number of occurrences of a word?",
     "No. The mapper only emits (word, 1) for each occurrence it sees in its own input. The totals "
     "are calculated later by the reducer."),
    ("Does one mapper need the output of another mapper before it can process its own input?",
     "No. Mappers are independent: each one processes its own input split without any communication "
     "with the others, so all of them can run in parallel."),
    ("Which stage brings together values generated by different mappers?",
     "The shuffle and sort stage. It moves the pairs from all mappers to the reducers and groups the "
     "values of the same key together."),
    ("Is the reducer executed before all relevant mapper outputs become available?",
     "No. A reduce for a key can only start when all map tasks have finished, because any mapper "
     "might still produce a value for that key. (The runtime may start copying finished map outputs "
     "early, but the reduce function itself runs only after the map phase is complete.)"),
])

# ------------------------------------------------------------------ Part 4
r.h1("Part 4. Combiner")
r.p("A combiner performs local aggregation on one mapper's output before the global shuffle. "
    "Summation can be done in any order, so the combiner uses exactly the same logic as the "
    "reducer.")
r.code("combiner.py", rd("combiner.py"))
r.p("I created `part1.txt` (“data data science data”, the input of Mapper 1) and "
    "`part2.txt` (“science data science”, the input of Mapper 2), ran the mapper and the "
    "combiner separately for each part, and then reduced the two local results together.")
r.output("Combiner experiment",
         term(("python3 mapper.py < part1.txt | sort | python3 combiner.py > combined1.txt", None),
              ("python3 mapper.py < part2.txt | sort | python3 combiner.py > combined2.txt", None),
              ("cat combined1.txt", rd("outputs", "combined1.txt")),
              ("cat combined2.txt", rd("outputs", "combined2.txt")),
              ("cat combined1.txt combined2.txt | sort | python3 reducer.py",
               rd("outputs", "combiner_final_output.txt")),
              ("cat part1.txt part2.txt | python3 mapper.py | sort | python3 reducer.py   # no combiner",
               "data\t4\nscience\t3")))
r.output("Number of records before and after the combiner",
         term(("wc -l map_output.txt", "32 map_output.txt"),
              ("wc -l map1_output.txt map2_output.txt     # mapper only",
               " 4 map1_output.txt\n 3 map2_output.txt\n 7 total"),
              ("wc -l combined1.txt combined2.txt          # mapper + combiner",
               " 2 combined1.txt\n 2 combined2.txt\n 4 total")))
r.table("Intermediate records with and without the combiner",
        ["Mapper", "Without combiner", "With combiner"],
        [["Mapper 1 (part1.txt)", "4 records", "2 records (data 3, science 1)"],
         ["Mapper 2 (part2.txt)", "3 records", "2 records (data 1, science 2)"],
         ["Total sent to the shuffle", "7 records", "4 records (−43%)"]], [3200, 2600, 3555])
r.p("The command `wc -l map_output.txt` from the assignment counts the mapper output for the "
    "bigger file `input.txt` (32 records), while `combined1.txt` has 2 records. For a fair "
    "comparison of the same input I also saved the mapper output of `part1.txt` without the "
    "combiner (`map1_output.txt`, 4 records). For `input.txt` a combiner would reduce 32 records to "
    "24, one per distinct word.")
r.qa([
    ("Does a combiner change the final Word Count result?",
     "No. With and without the combiner the result is data 4, science 3 (Figure 5)."),
    ("Does it reduce the number of intermediate records that may need to be transferred?",
     "Yes. Mapper 1 sends 2 records instead of 4 and Mapper 2 sends 2 instead of 3: 4 records "
     "instead of 7 in total. The more often a word repeats inside one split, the bigger the saving."),
    ("Why can reducing intermediate data reduce network traffic?",
     "In a real cluster mappers and reducers run on different machines, and during the shuffle every "
     "intermediate record is sent over the network from the mapper's node to the reducer's node "
     "(and also written to disk and sorted). Fewer records mean fewer bytes to send, so less network "
     "traffic, less disk I/O and a shorter shuffle, which is often the slowest part of a job."),
    ("Why can a summation operation safely use a combiner?",
     "Because addition is associative and commutative: (1+1+1)+1 = 1+1+1+1, and the order of the "
     "terms does not matter. Partial sums can be added again later and give the same total, so it "
     "does not matter whether the combiner runs zero, one or several times. (An operation such as "
     "the average is not safe to combine directly.)"),
])

# ------------------------------------------------------------------ Part 5
r.h1("Part 5. Partitioning")
r.p("With two reducers R0 and R1 the partitioner is partition(k) = (Σ ASCII(c)) mod 2. I wrote "
    "`partitioner.py`, which computes the ASCII sum for each key and the reducer number.")
r.code("partitioner.py", rd("partitioner.py"))
r.output("Partition of the six keys", term(
    ("python3 partitioner.py data science parallel computer hadoop reduce",
     rd("outputs", "partition_table.txt"))))
r.table("Partition of each key (2 reducers)", ["Key", "ASCII sum", "Sum mod 2", "Reducer"],
        [["data", "100+97+116+97 = 410", "0", "R0"],
         ["science", "115+99+105+101+110+99+101 = 730", "0", "R0"],
         ["parallel", "112+97+114+97+108+108+101+108 = 845", "1", "R1"],
         ["computer", "99+111+109+112+117+116+101+114 = 879", "1", "R1"],
         ["hadoop", "104+97+100+111+111+112 = 635", "1", "R1"],
         ["reduce", "114+101+100+117+99+101 = 632", "0", "R0"]], [1400, 5555, 1200, 1200])
r.p("I also passed all 32 pairs of `input.txt` through the partitioner (`--stream` mode): R0 "
    "received 15 pairs and R1 received 17 pairs.")
r.qa([
    ("Can the same intermediate key be sent to two different reducers in a normal per-key reduction?",
     "No. The partitioner is a deterministic function of the key only, so every occurrence of the "
     "same key, from every mapper, gets the same partition number and goes to the same reducer."),
    ("Can two different keys be sent to the same reducer?",
     "Yes. There are usually many more keys than reducers, so each reducer handles many keys. Here "
     "data, science and reduce all go to R0."),
    ("Why is partitioning necessary when several reducers are used?",
     "Every mapper must decide, independently and without asking anyone, where to send each pair. "
     "The partitioner gives a single rule that all mappers follow, so that all values of one key "
     "meet at one reducer and the keys are divided among the reducers so they can work in parallel."),
    ("Does partitioning guarantee that all reducers receive exactly the same amount of work?",
     "No. It only spreads the keys; it does not look at how many values each key has. Some keys are "
     "much more frequent than others (data skew), and a hash can put more keys into one partition. "
     "In my run R0 received 15 pairs and R1 received 17 pairs – close, but not equal."),
])

# ------------------------------------------------------------------ Part 6
r.h1("Part 6. Inverted Index")
r.p("An inverted index maps every word to the list of documents that contain it. Each line of "
    "`documents.txt` holds a document ID followed by its text:")
r._box(rd("documents.txt").replace("\t", "    "))
r._para(line=1.0)
r.p("The index mapper takes the first token of the line as the document ID and emits "
    "`word<TAB>docID` for every word of the text.")
r.code("index_mapper.py", rd("index_mapper.py"))
r.p("The index reducer collects the document IDs of the current word in a list, adds an ID only "
    "if it is not already in the list (so no document is printed twice), and prints the list "
    "joined with commas when the word changes.")
r.code("index_reducer.py", rd("index_reducer.py"))
r.output("Index mapper output",
         term(("python3 index_mapper.py < documents.txt", rd("outputs", "index_map_output.txt"))))
r.output("Final inverted index (outputs/inverted_index_output.txt)",
         term(("python3 index_mapper.py < documents.txt | sort | python3 index_reducer.py",
               rd("outputs", "inverted_index_output.txt"))))
r.p("The result matches the expected output: computing → doc1,doc4; data → "
    "doc2,doc3,doc4; parallel → doc1,doc3.")
r.h2("Questions")
r.qa([
    ("What is the intermediate key in this application?", "The word."),
    ("What is the intermediate value?", "The document ID in which the word occurs."),
    ("Why must all occurrences of one word be sent to the same reducer?",
     "So that one reducer sees every document that contains the word and can produce the complete "
     "list. If the pairs of “data” were split between reducers, the index would contain "
     "two incomplete lines for “data” instead of one correct line doc2,doc3,doc4."),
    ("How is this application different from Word Count?",
     "In Word Count the value is the number 1 and the reducer adds numbers, producing a count. In the "
     "inverted index the value is a document ID and the reducer builds a list of distinct IDs, "
     "removing duplicates. The mapper also has to parse the document ID from the input, the output "
     "of each key is a list that grows with the data instead of a single number, and a summing "
     "combiner cannot be used (only a combiner that removes duplicate IDs locally)."),
])

# ------------------------------------------------------------------ Part 7
r.h1("Part 7. MapReduce Runtime")
r.table("Responsibilities of the programmer and the runtime", ["Operation", "Programmer / Runtime"],
        [["Define the mapper", "Programmer"],
         ["Define the reducer", "Programmer"],
         ["Schedule map tasks", "Runtime"],
         ["Group intermediate values by key", "Runtime"],
         ["Shuffle intermediate data", "Runtime"],
         ["Detect failed workers", "Runtime"],
         ["Restart failed tasks", "Runtime"],
         ["Choose what the application computes", "Programmer"]], [5500, 3855])
r.qa([
    ("Why is hiding scheduling and communication details useful to the programmer?",
     "The programmer only writes the application logic (map and reduce) as simple sequential code. "
     "Parallelization, data distribution, network communication, load balancing and fault tolerance "
     "are handled by the runtime, so there are no deadlocks or race conditions to debug, and the same "
     "program runs unchanged on one machine or on thousands."),
    ("What happens between the map and reduce phases?",
     "The shuffle and sort. Each mapper's output is divided into partitions by the partitioner (one "
     "per reducer), sorted by key, optionally combined, and written to the mapper's local disk. "
     "Each reducer then fetches its partition from every mapper over the network, merges the sorted "
     "pieces and groups the values by key. Only then is reduce called for each key."),
    ("Why can intermediate data movement become expensive?",
     "The shuffle is an all-to-all exchange: every reducer reads data from every mapper. The "
     "intermediate data can be as large as the input or larger (Word Count emits one pair per word), "
     "and it must be serialized, written to disk, sent through a network whose bandwidth is limited "
     "and shared, and sorted again on the reducer side."),
])

# ------------------------------------------------------------------ Part 8
r.h1("Part 8. Data Locality and Distributed Storage")
r.qa([
    ("Why does a MapReduce scheduler try to execute a map task close to the physical location of its input data?",
     "Because reading a block from the local disk (or from a machine in the same rack) is much faster "
     "than sending it over the network, and the network bandwidth of a cluster is limited. Running "
     "maps where their data already is avoids network congestion and increases the total throughput."),
    ("What is meant by “moving computation to the data”?",
     "Instead of copying gigabytes of input data to the machine where the program runs, the small "
     "program (the map code, a few kilobytes) is sent to the machines that already store the data "
     "blocks, and it is executed there."),
    ("What is the purpose of a distributed file system in a MapReduce environment?",
     "It stores very large files across the disks of many machines, split into blocks and replicated, "
     "and presents them as one file system visible from every node. This gives high aggregate read "
     "bandwidth for many parallel map tasks, fault tolerance, and information about where each block "
     "is located so that the scheduler can exploit data locality. It stores the job input and output."),
    ("What is the role of the HDFS NameNode?",
     "The NameNode is the master of HDFS. It stores the metadata: the directory tree, file names and "
     "permissions, the list of blocks of every file and the DataNodes that hold each block. It handles "
     "open/create requests, decides where new blocks are placed, monitors DataNodes via heartbeats and "
     "orders re-replication when a block loses a copy."),
    ("What is the role of an HDFS DataNode?",
     "A DataNode is a worker that stores the actual data blocks on its local disks, serves read and "
     "write requests from clients, copies blocks to other DataNodes for replication, and regularly "
     "sends heartbeats and block reports to the NameNode."),
    ("Does the NameNode normally transfer the actual file contents between the client and DataNodes?",
     "No. The NameNode only tells the client which DataNodes hold the blocks. The client then reads or "
     "writes the data directly with the DataNodes. This keeps the NameNode from becoming a bottleneck."),
    ("Why are file blocks replicated on several machines?",
     "In a large cluster disks and machines fail regularly. Keeping several copies of each block (3 by "
     "default in HDFS, on different machines and racks) means that data is not lost when a machine "
     "fails. Replicas also give the scheduler more choice of nodes for data-local map tasks."),
    ("How can replication improve fault tolerance?",
     "If a DataNode fails, the blocks are still available from other replicas, so clients keep "
     "reading and failed map tasks are restarted on another node that has a copy of the block. The "
     "NameNode notices the missing heartbeats and creates new copies to restore the replication factor."),
])

# ------------------------------------------------------------------ Part 9
r.h1("Part 9. Short Discussion")
r.qa([
    ("What is the difference between the Map phase and the Reduce phase?",
     "The Map phase applies the mapper independently to each input record and turns it into "
     "intermediate key–value pairs; it works record by record and is fully parallel. The Reduce "
     "phase is called once per intermediate key with the list of all its values and aggregates them "
     "into the final result. Map transforms and extracts, Reduce combines."),
    ("What is the purpose of the shuffle and sort stage?",
     "It connects the two phases: it moves every intermediate pair from the mappers to the reducer "
     "responsible for its key and sorts and groups the pairs so that each reducer gets every key with "
     "its complete list of values. It is the only communication step of MapReduce and is done "
     "entirely by the runtime."),
    ("Why are key–value pairs central to the MapReduce model?",
     "The key is the only thing the runtime needs to know to route, group and sort the data, without "
     "understanding what the application does. Because every job has the same interface – "
     "map(k1, v1) → list(k2, v2) and reduce(k2, list(v2)) → list(v3) – one generic "
     "framework can run very different problems."),
    ("What is the purpose of a combiner?",
     "A combiner is a local “mini-reducer” that runs on the mapper's node and aggregates the "
     "pairs with the same key before the shuffle. It reduces the amount of data written to disk and "
     "sent over the network. It is only an optimization and must not change the final result."),
    ("What is the difference between a combiner and a partitioner?",
     "The combiner changes the data: it merges several pairs of the same key into fewer pairs to "
     "reduce their volume. The partitioner does not change the pairs; it only decides which reducer "
     "each key is sent to. The combiner is optional, while a partitioner is always needed when there "
     "is more than one reducer."),
    ("Why is Word Count naturally parallelizable?",
     "Counting the words of one part of the text does not depend on any other part, so each mapper "
     "can work on its own split without communication. The final counts are sums, which can be "
     "combined in any order, and different words can be reduced by different reducers independently."),
    ("Give one example of a problem that is well suited to MapReduce.",
     "Analyzing web server logs, for example counting the number of visits per URL or per country "
     "over terabytes of logs. Building an inverted index for a search engine is another classic "
     "example."),
    ("Give one example of a problem that would be difficult to express efficiently as a single MapReduce job.",
     "Iterative algorithms such as PageRank or k-means clustering. Each iteration needs the result of "
     "the previous one, so they need a chain of many MapReduce jobs, and each job reads its input "
     "from disk and writes its output back. In-memory systems like Spark are much better for this."),
])

# ------------------------------------------------------------------ Conclusion
r.h1("Conclusion")
r.p("In this lab I implemented the main stages of MapReduce with Python and the `sort` command: a "
    "Word Count mapper and reducer, a combiner, a partitioner and an inverted index. The experiments "
    "showed that the mapper and the reducer contain only the application logic, while grouping by "
    "key is done by the shuffle and sort stage. The combiner reduced the intermediate records from 7 "
    "to 4 without changing the result, because summation is associative and commutative. The "
    "partitioner sent each key to exactly one reducer, but it did not balance the load perfectly. "
    "Finally, the inverted index showed that the same model works for a completely different "
    "problem just by changing the key, the value and the reduce logic.")

r.h1("Appendix. Submitted files")
r.table("Files in the submission", ["File", "Content"],
        [["mapper.py, reducer.py", "Word Count mapper and reducer (Part 2)"],
         ["combiner.py", "Local aggregation (Part 4)"],
         ["partitioner.py", "ASCII-sum partitioner for two reducers (Part 5)"],
         ["index_mapper.py, index_reducer.py", "Inverted index (Part 6)"],
         ["input.txt, documents.txt", "Input files required by the assignment"],
         ["colors.txt, part1.txt, part2.txt", "Inputs for Parts 3 and 4"],
         ["outputs/output.txt", "Final Word Count output"],
         ["outputs/inverted_index_output.txt", "Final inverted-index output"],
         ["outputs/*.txt, outputs/run_log.txt", "All other intermediate results and the full run log"],
         ["run_all.sh", "Script that reproduces every experiment"]], [4300, 5055])

out = os.path.join(W6, "HPC_W6_MapReduce_Report.docx")
r.save(out)
print("saved", os.path.abspath(out))
