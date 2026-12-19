# Diploma thesis package — read this first

**Topic:** Development and analysis of algorithms for finding shortest paths in network systems
**Supervisor:** Nurlan Ismailov · **Prepared:** 7 December 2026

This folder contains a complete first draft of the thesis, the software it is based on, all measurements, and the
literature base. Everything was produced with an AI assistant (Claude) in one working session. Read sections 1–3
below before you send anything to your supervisor.

## 1. Three things you must do yourselves

1. **Disclose the AI use.** AITU's Rules of Academic Integrity (Ed. 6, 3 Sept 2026) allow AI only if its use is
   "open and transparent": you must state the tool, the purpose and the scope. Presenting a diploma work "created
   using AI systems without disclosing the fact of such use" is a listed violation, and the plagiarism system is also
   used to detect AI-generated text. Tell your supervisor how this draft was produced and ask what is permitted for
   your cohort (no numeric AI limit for bachelor theses is stated in the documents, so the supervisor/School decides).
   A draft disclosure statement is in section 6.
2. **Make the work your own.** At the defense you will be asked how the algorithms work and why the results look the
   way they do; grades are individual. Each of you should be able to explain every figure in "your" part, run the
   code live, and re-derive the proof of Theorem 2.1. Rewrite the text in your own words as you study it — that is
   also the only honest way to deal with the originality check (StrikePlagiarism: similarity 1 ≤ 30 %,
   similarity 2 ≤ 5 %, originality ≥ 70 %; only **two** submissions are allowed).
3. **Move the text into the official LaTeX template.** The guidelines (ДП-AITU-19, Ed. 2, May 2025) say the thesis
   *must* be prepared in LaTeX with the approved AITU template and must compile on the staff member's computer.
   I could not find the template online — get it from the School/LMS. `thesis/output/Thesis.tex` contains the whole
   thesis in LaTeX (not yet test-compiled: no TeX is installed on this PC); copy its body into the template and use
   the vector figures in `thesis/output/figures/*.pdf`. The Word file is for reading, commenting and editing.

## 2. What is in the folder

| Path | Content |
|---|---|
| `thesis/output/Thesis.docx` | The thesis draft (Word). When Word asks to update fields, answer **Yes** (table of contents). |
| `thesis/output/Thesis.pdf` | The same draft as PDF, with the table of contents filled in. |
| `thesis/output/Thesis.tex`, `references.bib`, `figures/` | LaTeX version for the AITU template. |
| `thesis/content_a.py`, `content_b.py`, `content_c.py` | The thesis text. Every number in Chapter 3 is inserted automatically from `results/summary.json`. |
| `thesis/refs.py` | Bibliographic database (81 sources). |
| `src/` | The C++17 library and the benchmark program `spbench`. |
| `experiments/run_all.py`, `analyze.py`, `make_diagrams.py` | Experiment plan, analysis, figures. |
| `results/raw/` | Raw measurements (CSV). `results/tables/`, `results/figures/`, `results/summary.json` are derived from them. |
| `data/dimacs/` | Road networks of the 9th DIMACS Implementation Challenge. |
| `literature/` | Annotated bibliography (about 180 sources with DOIs and summaries) and the AITU requirements. |
| `web/index.html` | Interactive site that presents the work: live algorithms on the street network of Astana, the measured results, the sources. Double-click to open; see `web/README.md`. |
| `DEFENSE_PREP.md` | Summary of the results, likely questions with answers, suggested division of work. |

## 3. Open points to settle with the supervisor

- The LaTeX template, the citation style (the draft uses IEEE numeric style) and whether a three-language abstract is
  needed (the guidelines do not require it; the topic exists in three languages — see section 5).
- Page limit: the guidelines recommend 30–40 pages for a thesis (without appendices). The draft is within it.
- The title page: full names, group, educational program, the supervisor's degree and position are placeholders.
- The contribution matrix (who did what, in per cent) is required for team work — Appendix C is a template.
- He asked for a meeting between 12 and 16 December and wrote that he had not received a reply to his e-mail of
  15 November. Answer him.

## 4. How to reproduce everything

```
# 1. compile (g++ with C++17; WinLibs GCC 16.2 was installed for this)
g++ -std=c++17 -O3 -march=native -static -o bin/spbench.exe src/main.cpp

# 2. self-test: 20,900 cross-checks between the algorithms, must print "0 failures"
bin/spbench.exe test

# 3. all experiments (about 2 hours; finished experiments are skipped, delete results/raw/<name>.csv to repeat one).
#    Keep the laptop on mains power, do not let it sleep, and do not use it meanwhile.
python experiments/run_all.py

# 4. tables, figures, summary
python experiments/analyze.py
python experiments/make_diagrams.py

# 5. the thesis (Word + LaTeX), then the PDF with a filled-in table of contents (uses LibreOffice's own Python)
python thesis/build.py
"C:\Program Files\LibreOffice\program\python.exe" thesis/make_pdf.py
```

Single runs, for the demonstration at the defense:

```
bin/spbench.exe sssp dimacs,data/dimacs/USA-road-d.NY.gr 3 1
bin/spbench.exe p2p  dimacs,data/dimacs/USA-road-d.NY.gr 200 1 16
bin/spbench.exe dyn  rgg,100000,8,1 2 20 1
```

Timings depend on the machine and on what else is running; operation counts (scanned vertices, relaxed arcs) and
all distances are deterministic.

## 5. The topic in three languages (from the supervisor's e-mail of 3 November 2026)

- Development and analysis of algorithms for finding shortest paths in network systems
- Желілік жүйелердегі ең қысқа жолдарды табуға арналған алгоритмдерді әзірлеу және талдау
- Разработка и анализ алгоритмов для поиска кратчайших путей в сетевых системах

## 6. Draft AI-use disclosure (edit so that it is true for what you finally submit)

> In the preparation of this thesis the authors used the AI assistant Claude (Anthropic). It was used to search for
> and summarise the literature, to write the first version of the C++ experimental framework and of the analysis
> scripts, to run the computational experiments, and to draft the text of the thesis. The authors verified the
> sources, reviewed and tested the code, repeated the experiments, and revised the text; they take full
> responsibility for the content.

## 7. Known limitations of this draft (also listed in the thesis)

- Timings come from one laptop (Intel Core i5-12500H); they were not repeated on a second machine. The laptop has
  fast and slow cores: an early unpinned run gave timings that varied by a factor of two, so `run_all.py` now pins
  the benchmark to logical CPU 2 at high priority (see `PIN` at the top of the script; change or empty it on another
  machine). Query experiments were repeated twice and the less disturbed repetition is used.
- The DIMACS files were downloaded from the Internet Archive copy of the official challenge site, because the
  original server in Rome did not respond on 7 December 2026. Vertex and arc counts match the official figures.
- Contraction hierarchies and ALT are implemented for undirected networks and return distances, not paths.
- Communication networks are represented by synthetic models (random, scale-free, geometric), not by measured ISP
  topologies. Adding real topologies (Internet Topology Zoo, CAIDA, SNAP) would strengthen Chapter 3 — a good piece
  of work for you to add yourselves.
- All 67 DOIs in the reference database were checked against Crossref/DataCite on 7 December 2026 (one wrong DOI
  was found and corrected). References without a DOI (Ford 1956, Moore 1959, Goldberg & Harrelson 2005, Gutman 2004,
  Erdős & Rényi 1959, the books) and all page numbers should still be checked by you against the publications,
  and the notes in `literature/` mark details that could not be confirmed online.
