# Defense preparation notes

These notes are for the three of you, not for submission. They tell you what you need to understand, in what order
to learn it, and what the committee is likely to ask. Exact numbers are in Chapter 3 of the thesis and in
`results/tables/`; do not memorise numbers from here, read them from the tables you will show.

## 1. The thesis in one minute

- **Question.** Which shortest path algorithm should a network system use — for which network and which kind of
  query?
- **What was built.** One C++ framework (`spbench`) with 10 single-source algorithms, 5 point-to-point techniques
  and a dynamic shortest path tree, all cross-checked against each other (20,900 checks, zero failures).
- **What was measured.** Four real road networks (DIMACS, up to 1.07 M vertices) and four synthetic models of
  communication networks (grid, random, scale-free, geometric; up to 4.2 M vertices).
- **What was found.**
  1. The structure of the network matters more than its size. On roads a plain binary heap is as good as anything;
     on small-world networks integer queues (radix heap, buckets) are about three times faster and even
     Bellman-Ford-type algorithms become competitive.
  2. Contraction hierarchies give speed-ups of hundreds to thousands on road networks, but their preprocessing
     blows up on random and scale-free networks.
  3. After a link failure, repairing the shortest path tree is hundreds to tens of thousands of times faster on average than recomputing it, because only the subtree below the failed link is recomputed (its expected size equals the mean hop depth of the tree).
- **What it is good for.** A decision table (Table 3.x "Recommended algorithms") for people who design routing
  components.

## 2. Suggested division of the material (adjust to what each of you really does)

| Person | Owns | Must be able to do at the board |
|---|---|---|
| A | Chapter 1.2–1.3, Sections 2.2 and 3.1: Dijkstra, heaps, Bellman-Ford/SPFA, scaling, weight range | Run Dijkstra by hand on a 6-vertex graph; explain why a radix heap needs only log C buckets; explain Table 3.1 row by row |
| B | Chapter 1.4, Sections 2.3 and 3.2: bidirectional, A*, ALT, contraction hierarchies | Prove that the ALT bound is a lower bound (triangle inequality); contract one vertex of a small graph and say which shortcuts appear; explain why CH fails on scale-free graphs |
| C | Chapter 1.5, Sections 2.4 and 3.3: routing protocols, dynamic tree, proof of Theorem 2.1 | Explain OSPF vs RIP in terms of Dijkstra vs Bellman-Ford; walk through Algorithm 2.3 on a tree drawn on the board; give the proof of Theorem 2.1 |

Everyone: the methodology (Section 2.5), the limitations (end of 3.4), and how to run the program.

## 3. Reading order (about two weeks of real study)

1. CLRS, 4th ed., the chapter on single-source shortest paths: relaxation, Bellman-Ford, Dijkstra, correctness proofs.
2. Kurose & Ross, the network-layer chapter on routing algorithms: link state vs distance vector.
3. `src/sssp.hpp` and `src/heaps.hpp` — they are short. Change something, run `spbench test`, see it fail or pass.
4. Bast et al., "Route planning in transportation networks" (survey; arXiv:1504.05140), Sections on basic
   techniques, ALT and contraction hierarchies. Then read `src/p2p.hpp`.
5. Geisberger et al. 2008 (contraction hierarchies) — the original paper is readable.
6. Narváez, Siu, Tzeng 2000 (dynamic SPT) and Section 2.4 of the thesis; then `src/dynamic.hpp`.
7. Duan et al. 2025 — abstract and introduction only; know what "breaking the sorting barrier" means and why it does
   not (yet) matter in practice (Castro et al. 2025: Dijkstra is 3–4× faster in experiments).

## 4. Questions you should expect, with the short answer

**What is new in your work? Dijkstra is from 1959.**
We do not claim a new asymptotic bound. The contribution is a controlled comparison in one code base across network
classes (including a negative result for contraction hierarchies on scale-free networks), a simple incremental
repair algorithm with a proof, and practical recommendations. Published comparisons use different codes, machines
and inputs, so their numbers cannot be combined.

**Why is the binary heap not slower than the "better" heaps on road networks?**
Because the queue is tiny. In a near-planar network the search front is like a circle; we measured a peak of fewer
than a thousand entries for a network of a million vertices. That fits in the L1 cache, so the number of
comparisons matters and the cache advantage of d-ary heaps does not appear.

**Why does Bellman-Ford do so well on the random graph and so badly on roads?**
The number of rounds equals the number of edges on the longest shortest path. On the random graph that is about
twenty; on Florida it is more than a thousand. Each round is a cheap sequential pass over the arcs.

**Why not Fibonacci heaps?**
They have the best bound, O(m + n log n), but large constants and poor cache behaviour; experimental studies
(Cherkassky et al. 1996; Larkin et al. 2014) consistently find them slower than simple heaps, so we used the pairing
heap as the representative of pointer-based heaps — and it was the slowest queue in our experiments too.

**Is the ALT heuristic admissible? Is A\* still exact?**
Yes. |d(L,t) − d(L,v)| ≤ d(v,t) by the triangle inequality, so it is a lower bound; it is also consistent, so A\*
behaves like Dijkstra on reduced costs and returns exact distances. We verified exactness against Dijkstra on every
query.

**What is a shortcut and why are CH queries correct?**
When vertex v is contracted, for neighbours u and x with no other path as short as u–v–x we add an edge u–x of weight
w(u,v)+w(v,x). This preserves all distances among the remaining vertices. Every shortest path then has an
"up-then-down" version, so a forward upward search from s and a backward upward search from t meet at its top.

**Why do contraction hierarchies fail on the scale-free network?**
Contracting a vertex of degree k can need k(k−1)/2 shortcuts. In road networks witnesses are almost always found;
in random/scale-free graphs neighbours have no short alternative connections, the remaining graph gets dense, and
shortcuts multiply. Theory: these graphs do not have small highway dimension (Abraham et al.).

**How does this relate to OSPF?**
Each OSPF router runs Dijkstra (SPF) on the link-state database. Our single-source experiments are that computation;
our dynamic tree is what incremental SPF does after a link-state update; the point-to-point techniques are relevant
for an SDN controller or a path computation element that answers many path requests.

**Your communication networks are synthetic. Why?**
Honest answer: measured ISP topologies (Topology Zoo, Rocketfuel) have tens to a few thousand nodes — too small to
separate the algorithms — and we wanted controlled, reproducible structure at scale. It is a limitation and it is
stated in the thesis. (If you add real topologies yourselves before the defense, this becomes a strength.)

**How do you know the measurements are right?**
Three safeguards: the built-in cross-validation (20,900 checks), a correctness flag on every measured record
(zero mismatches), and machine-independent operation counts reported next to the times. Timings are medians over
repeated runs with fixed seeds.

**Worst case of your dynamic algorithm?**
If the failed link is next to the root and carries most of the tree, the affected region is almost the whole
network and the repair costs as much as a recomputation plus a constant factor. We observed such cases and report
them; a real implementation should fall back to full Dijkstra when the collected subtree is large.

**What would you do next?**
Real ISP topologies; batch updates (node failures, SRLGs); customizable contraction hierarchies for changing costs;
parallel Δ-stepping; an implementation of the Duan et al. algorithm.

## 5. Live demonstration (two minutes)

```
bin/spbench.exe test
bin/spbench.exe p2p dimacs,data/dimacs/USA-road-d.NY.gr 200 1 16
```

The first prints the cross-validation summary; the second prints preprocessing records (`P,...`) and one line per
query (`Q,...,algorithm,...,distance,time in µs,scanned vertices,...`). Point at one query answered by `dijkstra` in about 10 ms and by `ch` in about 15 µs with the same distance.

## 6. Before the pre-defense — checklist

- [ ] Reply to the supervisor and agree a meeting date (he proposed 12–16 December).
- [ ] Tell him how the draft was produced; agree on what AI use is acceptable and how to declare it.
- [ ] Get the official LaTeX template; move `Thesis.tex` into it; make it compile.
- [ ] Each person reads their chapters with the code open and rewrites the text in their own words.
- [ ] Re-run all experiments on one of your machines (`python experiments/run_all.py`), rebuild the thesis, and check
      that the conclusions still hold. Report *your* numbers.
- [ ] Click every DOI in the reference list once.
- [ ] Fill in the title page and the contribution matrix (Appendix C).
- [ ] Run the text through StrikePlagiarism only when you are confident: you have two attempts.
- [ ] Prepare 10–12 slides: problem, framework diagram, three result figures (3.1, 3.4, 3.7 in the draft numbering), decision table, limits.
