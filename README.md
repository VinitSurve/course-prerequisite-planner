# Course Prerequisite Planner

**Case Study No. 02 — Directed Graphs and Topological Sorting**

Course Prerequisite Planner is an educational Python project that models university course catalogs and prerequisite rules as a directed graph, validates curriculum feasibility, detects circular dependencies, and computes valid course completion orders using two linear-time topological sorting algorithms: **Kahn's Algorithm** and **Iterative Depth-First Search (DFS)**.

---

## Table of Contents

- [A. Project Introduction](#a-project-introduction)
- [B. How It Works](#b-how-it-works)
- [C. Algorithms Implemented](#c-algorithms-implemented)
- [D. Features](#d-features)
- [E. Project Structure](#e-project-structure)
- [F. Requirements](#f-requirements)
- [G. Installation and Setup](#g-installation-and-setup)
- [H. How to Run the Project](#h-how-to-run-the-project)
- [I. How to Run Tests](#i-how-to-run-tests)
- [J. How to Run Benchmarks](#j-how-to-run-benchmarks)
- [K. Results and Observations](#k-results-and-observations)
- [L. Documentation and Academic Material](#l-documentation-and-academic-material)
- [M. Student Learning Guide](#m-student-learning-guide)
- [N. Contribution and License](#n-contribution-and-license)

---

## A. Project Introduction

### What This Project Solves

In university degree programs, students cannot enroll in advanced courses until they have completed foundational prerequisites. As course catalogs grow across departments, manually verifying whether a curriculum is completable becomes error-prone:

1. **Scheduling order:** Students need a valid linear order of courses that satisfies every prerequisite constraint.
2. **Cycle detection:** Accidental circular prerequisites (for example, `Course A -> Course B -> Course A`, or a self-loop `Course A -> Course A`) make degree completion impossible and must be detected before planning.

### Real-World Example

The default demo in [`src/main.py`](src/main.py) models six university courses:

- `MATH101` and `CS101` are both required before `CS201`
- `CS201` is required before `CS301`
- `CS101` is required before `DB101`
- `OS101` has no prerequisites

A valid course completion order produced by the planner is:

```text
MATH101 -> CS101 -> OS101 -> CS201 -> DB101 -> CS301
```

Other valid orderings also exist (for instance, taking `CS101` before `MATH101`, or `DB101` before `CS301`), because multiple courses can be eligible simultaneously.

---

## B. How It Works

The curriculum is modeled mathematically as a **directed graph** $G = (V, E)$:

- **Vertices ($V$):** Unique course identifiers (`courses`).
- **Directed Edges ($E$):** Prerequisite pairs `(u, v)`, where the edge direction is strictly **prerequisite → dependent** (`u -> v`, meaning course `u` must be completed before course `v`).

A **topological ordering** is a linear sequence of all vertices in $V$ such that for every directed edge $(u, v) \in E$, course $u$ appears before course $v$.

- **Acyclic Graph (DAG):** If $G$ contains no directed cycles, at least one valid topological ordering exists.
- **Cyclic Graph:** If $G$ contains a directed cycle (including a self-loop), no ordering can place every prerequisite before its dependent course, so valid scheduling is impossible.

---

## C. Algorithms Implemented

Both algorithms accept the pre-built adjacency list from [`src/graph.py`](src/graph.py) and return an identical structured dictionary containing `is_possible`, `order`, `message`, `cycle_remaining`, and `stats`.

### 1. Kahn's Algorithm ([`src/kahn.py`](src/kahn.py))

- **Core idea:** Uses in-degree elimination (`collections.deque`). Courses with `indegree == 0` have no remaining prerequisites and enter the queue. Removing a course decrements the in-degree of its dependent neighbors; any neighbor reaching `0` is appended to the queue.
- **Cycle detection:** After the queue empties, if `len(result) < len(adjacency)`, a directed cycle prevented remaining courses (`remaining_indegree[course] > 0`) from becoming eligible.
- **Complexity:** $O(V + E)$ time; $O(V)$ auxiliary space (`remaining_indegree` copy, `deque`, `result`).
- **When useful:** Ideal when you want to model course eligibility directly (ready-to-take courses in queue order) or extend to semester-by-semester scheduling.

### 2. Iterative DFS Topological Sorting ([`src/dfs.py`](src/dfs.py))

- **Core idea:** Traverses the graph depth-first using three vertex states (`WHITE = 0` unvisited, `GRAY = 1` active on current path, `BLACK = 2` finished) and an explicit stack of `[course, next_neighbour_index]` frames instead of recursion. Finished (`BLACK`) courses are appended to `result`, which is reversed at the end.
- **Cycle detection:** Encountering an outgoing edge to a `GRAY` vertex detects a back edge and reports the active `GRAY` vertices immediately.
- **Complexity:** $O(V + E)$ time; $O(V)$ auxiliary space (`state` dictionary, explicit `stack`, `result`).
- **When useful:** Useful when traversal-based back-edge cycle detection is desired while still avoiding Python's default recursion depth limit (~1,000 frames).

### Algorithm Comparison

| Factor | Kahn's Algorithm (`src/kahn.py`) | Iterative DFS (`src/dfs.py`) |
|---|---|---|
| Strategy | In-degree elimination (BFS-style queue) | Depth-first finishing order + reverse |
| Primary Container | `collections.deque` | Explicit Python `list` stack (`[course, idx]`) |
| Cycle Detection | Fewer than $\|V\|$ vertices processed | Back edge to an active `GRAY` vertex |
| Time Complexity | $O(V + E)$ | $O(V + E)$ |
| Auxiliary Space | $O(V)$ | $O(V)$ |
| Graph Storage | $O(V + E)$ adjacency list | $O(V + E)$ adjacency list |
| Recursion Safe | Yes (iterative) | Yes (explicit stack; tested on 1,500+ chains) |

---

## D. Features

All features below are implemented and verified in the repository:

- **Graph construction & input validation** ([`src/graph.py`](src/graph.py)): Rejects empty/non-string course IDs, duplicate course IDs, and malformed prerequisite tuples (`ValueError`).
- **Duplicate prerequisite handling:** Deduplicates repeated `(u, v)` prerequisite pairs using `seen_edges` without inflating in-degrees.
- **Unknown course validation:** Rejects edges referencing courses not in `courses`.
- **Cycle & self-loop detection:** Reports `is_possible = False` and populates `cycle_remaining` for directed cycles and self-loops.
- **Multiple valid orderings:** Accepts and validates any valid topological permutation satisfying all prerequisite constraints.
- **Recursion-safe iterative DFS:** Avoids `RecursionError` on deep chains (verified on a 1,500-node chain in unit tests and up to 10,000-node chains in benchmarks).
- **Automated unit test suite** ([`tests/`](tests/)): 19 `unittest` cases across Kahn and DFS.
- **Multi-topology benchmarking** ([`benchmarks/`](benchmarks/)): Generates and evaluates `sparse_random`, `chain`, `wide`, `layered`, and `cyclic` workloads.
- **Runtime, memory, and operation analysis:** Measures median execution time (`time.perf_counter_ns`), incremental Python peak allocations (`tracemalloc`), and operation counters (`vertex_operations`, `edge_operations`).
- **Graph & comparison visualizations:** Renders sample workload topologies and log-log runtime, memory, and speedup charts to `results/`.

---

## E. Project Structure

```text
course-prerequisite-planner/
├── README.md
├── pyproject.toml                       # Project metadata file (currently empty)
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── graph.py                         # Graph validation, adjacency list, in-degree map
│   ├── kahn.py                          # Kahn's topological sort + cycle detection
│   ├── dfs.py                           # Iterative 3-color DFS topological sort
│   └── main.py                          # Runnable university course planner demo
├── tests/
│   ├── __init__.py
│   ├── test_kahn.py                     # 10 unit tests for Kahn's algorithm & graph validation
│   └── test_dfs.py                      # 9 unit tests for iterative DFS & graph validation
├── benchmarks/
│   ├── __init__.py
│   ├── graph_generators.py              # Chain, wide, layered, and cyclic graph generators
│   ├── run_benchmarks.py                # Sparse random DAG benchmarks (V = 100..50,000)
│   ├── run_workload_benchmarks.py       # Structured workload benchmarks (V = 100..10,000)
│   ├── visualize_graphs.py              # Circular-layout PNG plots of sample topologies
│   └── analyze_results.py               # CSV merging, speedup summary, and comparison plots
├── docs/
│   ├── algorithm_design.md              # Algorithm design specification
│   ├── algorithm_design.pdf             # Formatted PDF version
│   ├── experimental_report.md           # Full experimental analysis report
│   └── experimental_report.pdf          # Formatted PDF version with embedded charts
├── presentations/
│   ├── build_presentation.py            # Editable python-pptx slide generator
│   └── prerequisite_planner_presentation.pptx
├── results/
│   ├── benchmark_results.csv            # Sparse random DAG measurements
│   ├── workload_results.csv             # Chain, wide, layered, cyclic measurements
│   ├── combined_results.csv             # Merged 32 benchmark records
│   ├── comparison_summary.csv           # 16 paired Kahn vs. DFS comparisons & speedups
│   ├── runtime_comparison.png           # Log-log runtime comparison chart
│   ├── memory_comparison.png            # Log-log tracemalloc peak allocation chart
│   ├── speedup_comparison.png           # Kahn speedup relative to DFS chart
│   ├── chain_graph.png                  # Sample 8-course chain topology
│   ├── wide_graph.png                   # Sample 8-course wide topology
│   ├── layered_graph.png                # Sample 12-course layered DAG topology
│   └── cyclic_graph.png                 # Sample 8-course cyclic topology
└── data/                                # Reserved for future real-world datasets
```

---

## F. Requirements

- **Python version:** Tested on **Python 3.13.18**. Uses PEP 585 built-in generic type annotations (`dict[str, list[str]]`), which require **Python 3.9+**.
- **Dependencies (`pyproject.toml`):** `pyproject.toml` is currently empty (`0` bytes) and does not declare a `[project]` dependency table.
  - Core application (`src/`), tests (`tests/`), and CSV benchmarks (`benchmarks/run_benchmarks.py`, `benchmarks/run_workload_benchmarks.py`) require **only the Python standard library**.
  - Visualization and chart generation (`benchmarks/visualize_graphs.py`, `benchmarks/analyze_results.py`) require **`matplotlib`**.
  - Rebuilding the PowerPoint deck (`presentations/build_presentation.py`) requires **`python-pptx`**.
- **Platform compatibility:** Pure Python code in `src/`, `tests/`, and `benchmarks/` uses standard library modules (`collections`, `pathlib`, `csv`, `time`, `tracemalloc`, `unittest`) and runs on **macOS, Linux, and Windows** (note: recorded benchmark CSVs in `results/` were collected on macOS arm64).
- **Setup tools:** [`uv`](https://docs.astral.sh/uv/) (recommended) or standard Python `venv` + `pip`.

---

## G. Installation and Setup

### Option 1: Using `uv` (Recommended)

> **Note on `uv sync`:** Because `pyproject.toml` is currently empty with no `[project]` metadata or dependency list, running `uv sync` will not install `matplotlib` (and will warn/prune installed packages). Use `uv venv` + `uv pip install` instead:

```bash
git clone https://github.com/VinitSurve/course-prerequisite-planner.git
cd course-prerequisite-planner

uv venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
uv pip install matplotlib
```

*(If you only want to run `src/main.py` and the `unittest` suite, `matplotlib` is optional.)*

### Option 2: Standard Python `venv` and `pip`

```bash
git clone https://github.com/VinitSurve/course-prerequisite-planner.git
cd course-prerequisite-planner

python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install matplotlib
```

---

## H. How to Run the Project

Run the main course planner entry point from the repository root:

```bash
python src/main.py
```

> **Import note:** `src/main.py` imports `from graph import build_graph` and `from kahn import kahn_topological_sort` directly from the `src/` directory, so it should be executed as `python src/main.py` (rather than `python -m src.main`).

### Expected Output

```text
========== UNIVERSITY COURSE PLANNER ==========

Adjacency List:
MATH101 -> ['CS201']
CS101 -> ['CS201', 'DB101']
CS201 -> ['CS301']
CS301 -> []
DB101 -> []
OS101 -> []

Initial In-Degree:
MATH101: 0
CS101: 0
CS201: 2
CS301: 1
DB101: 1
OS101: 0

========== RESULT ==========
Valid course ordering found.

Valid Course Ordering:
1. MATH101
2. CS101
3. OS101
4. CS201
5. DB101
6. CS301

Operation Statistics:
vertices_processed: 6
edges_examined: 4
indegree_decrements: 4
queue_pushes: 6
max_queue_size: 3
```

**How to interpret the output:**
- **Adjacency List:** Lists each course and the courses that directly depend on it (`MATH101 -> ['CS201']`).
- **Initial In-Degree:** Number of direct prerequisites each course needs (`0` means immediately eligible).
- **Valid Course Ordering:** A numbered sequence from `1` to `6` guaranteeing that every prerequisite appears earlier in the list than every course that requires it.
- **Operation Statistics:** Exact counters recorded during Kahn's execution (`6` vertices processed, `4` edges examined).

---

## I. How to Run Tests

Run the full automated test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

### What the 19 Tests Cover

- [`tests/test_kahn.py`](tests/test_kahn.py) (**10 tests**) and [`tests/test_dfs.py`](tests/test_dfs.py) (**9 tests**):
  - Standard dependency DAGs and independent topological order validation
  - Graphs with zero prerequisites and multiple valid topological orderings
  - Disconnected course components
  - Self-loops (`("A", "A")`) and multi-node directed cycles (`A -> B -> C -> A`)
  - Long dependency chains (`1,500` vertices) verifying iterative execution without hitting Python's recursion limit
  - Duplicate prerequisite edges (`("A", "B")` twice) deduplicated cleanly
  - Invalid inputs (`ValueError` on unknown course IDs and duplicate course IDs)

---

## J. How to Run Benchmarks

Execute the benchmark and analysis modules from the repository root:

```bash
python -m benchmarks.run_benchmarks
python -m benchmarks.run_workload_benchmarks
python -m benchmarks.visualize_graphs
python -m benchmarks.analyze_results
```

| Command | What It Does | Files Generated in `results/` |
|---|---|---|
| `python -m benchmarks.run_benchmarks` | Benchmarks `sparse_random` DAGs ($V = 100, 1000, 10000, 50000$; 2 warm-ups, median of 7 runs, `tracemalloc` pass) | `benchmark_results.csv` |
| `python -m benchmarks.run_workload_benchmarks` | Benchmarks `chain`, `wide`, `layered`, and `cyclic` topologies ($V = 100, 1000, 10000$) | `workload_results.csv` |
| `python -m benchmarks.visualize_graphs` | Draws circular-layout visualizations of small sample graphs (8–12 courses) | `chain_graph.png`, `wide_graph.png`, `layered_graph.png`, `cyclic_graph.png` |
| `python -m benchmarks.analyze_results` | Merges CSVs, computes `DFS time / Kahn time` speedups, and plots comparison charts | `combined_results.csv`, `comparison_summary.csv`, `runtime_comparison.png`, `memory_comparison.png`, `speedup_comparison.png` |

> **Environment note:** Absolute runtimes and peak allocations depend on your CPU, OS, Python build, and background system load. Re-running the benchmark scripts will overwrite the CSV and PNG files in `results/` with measurements from your machine.

---

## K. Results and Observations

The existing CSVs in [`results/comparison_summary.csv`](results/comparison_summary.csv) and [`results/combined_results.csv`](results/combined_results.csv) record 16 paired comparisons (32 validated runs, all `correct = True`) collected on **Python 3.13.18 / macOS arm64**:

| Workload | Max $V$ | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (`DFS / Kahn`) | Kahn Mem (KB) | DFS Mem (KB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `sparse_random` | 50,000 | 149,994 | 19.422833 | 32.266792 | 1.661× | 2,321.043 | 2,816.117 |
| `chain` | 10,000 | 9,999 | 1.915500 | 3.428084 | 1.790× | 286.797 | 984.930 |
| `wide` | 10,000 | 9,999 | 1.927709 | 3.208500 | 1.664× | 299.684 | 304.117 |
| `layered` | 10,000 | 22,500 | 2.938208 | 5.069166 | 1.725× | 299.684 | 304.117 |
| `cyclic` | 10,000 | 10,000 | 0.328167 | 2.390250 | 7.284× | 286.664 | 1,068.137 |

### Key Takeaways

- **Runtime comparison:** Both algorithms scale linearly ($O(V + E)$). Across all 13 acyclic DAG benchmarks, Kahn's algorithm finishes **1.58× to 1.81× faster** than iterative DFS. In Python, Kahn's C-implemented `collections.deque` avoids allocating a 2-element Python list (`[course, next_index]`) per frame, avoids visiting each vertex twice in the traversal loop, and avoids a final `result.reverse()`.
- **Memory comparison (`tracemalloc`):** `tracemalloc` measures **peak incremental Python heap allocations during the sort call** (not total OS process RAM or pre-built graphs). On shallow-depth topologies (`wide`, `layered`, `sparse_random` up to $V=10{,}000$), both algorithms stay near ~296–304 KB. On deep `chain` graphs ($V=10{,}000$), DFS peaks **3.43× higher** (`984.930 KB` vs. `286.797 KB`) because all $V$ stack frames remain live simultaneously. On `wide` at smaller sizes ($V=100, 1{,}000$), Kahn allocates slightly more (`5.375 KB` vs. `4.742 KB`; `42.676 KB` vs. `38.117 KB`) as all $V - 1$ leaves enter the queue together.
- **Special cyclic early-termination effect:** In `generate_cyclic`, every vertex has `indegree == 1`. Kahn's initial zero-in-degree queue is empty, so its traversal loop executes **0 vertex and 0 edge operations** (`0.328 ms` at $V=10{,}000$), whereas DFS traverses all $V$ vertices and $V$ edges before hitting the back edge `(C9999, C0)` (`2.390 ms`, **7.28×** speedup).
- **No universal winner:** These results reflect this specific Python implementation and benchmark topologies—not mathematical proof that Kahn is universally faster. On a mixed graph with a large DAG prefix feeding a small cycle, or in compiled languages without heap-allocated stack frames, the relative performance gap can narrow or reverse.

---

## L. Documentation and Academic Material

- **Design Document:** [`docs/algorithm_design.md`](docs/algorithm_design.md) | [`docs/algorithm_design.pdf`](docs/algorithm_design.pdf)
- **Experimental Report:** [`docs/experimental_report.md`](docs/experimental_report.md) | [`docs/experimental_report.pdf`](docs/experimental_report.pdf)
- **Presentation:** [`presentations/prerequisite_planner_presentation.pptx`](presentations/prerequisite_planner_presentation.pptx) (generated by [`presentations/build_presentation.py`](presentations/build_presentation.py))
- **Benchmark Charts:**
  - [`results/runtime_comparison.png`](results/runtime_comparison.png)
  - [`results/memory_comparison.png`](results/memory_comparison.png)
  - [`results/speedup_comparison.png`](results/speedup_comparison.png)
- **Topology Diagrams:** [`chain_graph.png`](results/chain_graph.png), [`wide_graph.png`](results/wide_graph.png), [`layered_graph.png`](results/layered_graph.png), [`cyclic_graph.png`](results/cyclic_graph.png)

---

## M. Student Learning Guide

If you are studying Data Structures & Algorithms with this repository, follow this sequence:

1. **Understand directed graphs:** Read Sections 1–3 of [`docs/algorithm_design.md`](docs/algorithm_design.md) to see how course prerequisites map to $G = (V, E)$ with `prerequisite -> dependent` edges.
2. **Understand in-degree and adjacency lists:** Study [`src/graph.py`](src/graph.py) to see input validation, edge deduplication, and `adjacency` / `indegree` construction.
3. **Learn topological sorting:** Run `python src/main.py` and trace how the 6-course example resolves to a valid schedule.
4. **Study Kahn's algorithm:** Read [`src/kahn.py`](src/kahn.py) and trace how the `deque` processes zero-in-degree vertices and detects leftover nodes on cycles.
5. **Study DFS cycle detection:** Read [`src/dfs.py`](src/dfs.py) and trace `WHITE -> GRAY -> BLACK` transitions, explicit stack frames, and `GRAY` back edges.
6. **Run the test suite:** Execute `python -m unittest discover -s tests -v` and inspect edge cases in [`tests/test_kahn.py`](tests/test_kahn.py) and [`tests/test_dfs.py`](tests/test_dfs.py).
7. **Execute benchmarks:** Run `python -m benchmarks.run_benchmarks`, `python -m benchmarks.run_workload_benchmarks`, and `python -m benchmarks.visualize_graphs`.
8. **Analyze the results:** Run `python -m benchmarks.analyze_results` and read [`docs/experimental_report.md`](docs/experimental_report.md) to connect Python data-structure internals to the measured curves.

---

## N. Contribution and License

### Contributing

Contributions, bug reports, and educational extensions (such as real curriculum datasets in `data/`, semester-level BFS scheduling, or mixed DAG+cycle benchmarks) are welcome:

1. Fork the repository and create a feature branch (`git checkout -b feature/my-improvement`).
2. Keep changes focused and add unit tests under `tests/`.
3. Verify all tests pass (`python -m unittest discover -s tests -v`).
4. Open a pull request describing your changes clearly.

### License

This repository does not currently include a `LICENSE` file. Until a license is selected and added by the repository author, reuse, modification, and redistribution permissions depend on the terms chosen by the author.
