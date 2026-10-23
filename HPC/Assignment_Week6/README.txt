HPC Week 6 - MapReduce Assignment  (assignment text: ..\hpc_w6.pdf)
==================================================================

EVERYTHING IS ALREADY DONE. What to upload:

   1. HPC_W6_MapReduce_Report.pdf    <- the report (all tables + all answers + code + outputs)
   2. HPC_W6_Submission.zip          <- code, input files and outputs (the mapreduce folder)

   If the teacher wants a Word file instead of PDF, upload HPC_W6_MapReduce_Report.docx.


WHAT IS IN THE FOLDER
---------------------
mapreduce\mapper.py          Part 2  Word Count mapper        (emits word<TAB>1)
mapreduce\reducer.py         Part 2  Word Count reducer       (sums the counts)
mapreduce\combiner.py        Part 4  combiner                 (local sum per mapper)
mapreduce\partitioner.py     Part 5  ASCII-sum mod 2 partitioner (extra, prints the table)
mapreduce\index_mapper.py    Part 6  inverted index mapper    (emits word<TAB>docID)
mapreduce\index_reducer.py   Part 6  inverted index reducer   (word<TAB>doc1,doc3, no duplicates)
mapreduce\input.txt          Part 2 input (5 lines)
mapreduce\colors.txt         Part 3 input (red blue red ...)
mapreduce\part1.txt          Part 4 input of Mapper 1
mapreduce\part2.txt          Part 4 input of Mapper 2
mapreduce\documents.txt      Part 6 input (doc1..doc4)
mapreduce\run_all.sh         runs EVERY command of the assignment and saves the results
mapreduce\outputs\           all results:
      output.txt                    <- final Word Count output        (submission item 7)
      inverted_index_output.txt     <- final inverted-index output    (submission item 8)
      map_output.txt, sorted_output.txt, combined1.txt, combined2.txt, ... other stages
      run_log.txt                   <- full transcript of every command and its output


HOW TO RUN IT YOURSELF (for the defence / to take screenshots)
-------------------------------------------------------------
Windows: open the "mapreduce" folder in VS Code -> Terminal -> New Terminal ->
         choose "Git Bash" in the dropdown next to the + (NOT PowerShell: its "sort" is different).
         On Windows Python is called "python", not "python3".

   cd mapreduce
   bash run_all.sh                              # runs everything, rewrites outputs\

   # or the commands one by one, exactly like in the assignment:
   python mapper.py < input.txt
   python mapper.py < input.txt | sort
   python mapper.py < input.txt | sort | python reducer.py
   python mapper.py < colors.txt | sort | python reducer.py
   python mapper.py < part1.txt | sort | python combiner.py > combined1.txt
   python mapper.py < part2.txt | sort | python combiner.py > combined2.txt
   cat combined1.txt combined2.txt | sort | python reducer.py
   python partitioner.py data science parallel computer hadoop reduce
   python index_mapper.py < documents.txt | sort | python index_reducer.py

Linux / WSL / macOS: same commands with python3 instead of python.


KEY RESULTS (to remember for the defence)
------------------------------------------
Part 1: data 3, science 2, needs 1
Part 3: blue 3, green 2, red 3
Part 4: combiner gives data 4, science 3 - SAME result as without combiner;
        records 7 -> 4 (Mapper1 4->2, Mapper2 3->2). Works because + is associative & commutative.
Part 5: data 410 -> R0, science 730 -> R0, parallel 845 -> R1,
        computer 879 -> R1, hadoop 635 -> R1, reduce 632 -> R0
Part 6: computing doc1,doc4 | data doc2,doc3,doc4 | parallel doc1,doc3
Part 7: Programmer = mapper, reducer, what the app computes. Runtime = everything else.
NameNode = metadata only (which blocks, where). DataNode = stores the actual blocks.
Clients read data directly from DataNodes, not through the NameNode.
