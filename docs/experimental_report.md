# Experimental Evaluation of Topological Sorting Algorithms for University Course Prerequisite Planning

**Case Study No. 02 — Prerequisite Planner for University Courses**  
**Topic:** Directed Graphs and Topological Sorting  
**Algorithms Evaluated:** Kahn's Algorithm vs. Iterative Depth-First Search (DFS)  
**Implementation Language:** Python 3.13.18  
**Date:** December 2026  

---

## Abstract

University curriculum planning requires ordering courses so that every prerequisite is completed before any course that depends on it, while detecting infeasible circular dependencies. This problem maps directly to topological sorting on a directed graph $G = (V, E)$, where vertices represent courses and directed edges $(u, v) \in E$ encode the constraint that course $u$ precedes course $v$. In this study, we implement and experimentally compare two canonical linear-time topological sorting algorithms in Python 3.13.18: Kahn's queue-based in-degree elimination algorithm and an explicit-stack iterative three-color Depth-First Search (DFS) algorithm. Both algorithms share the same theoretical worst-case time complexity of $O(V + E)$ and auxiliary space complexity of $O(V)$, and both pass all 19 automated unit tests as well as independent order validation across 16 paired benchmark configurations ($32$ total measured runs) spanning five graph topologies: sparse random directed acyclic graphs (DAGs) up to $V = 50{,}000$, and chain, wide, layered, and cyclic graphs for $V \in \{100, 1{,}000, 10{,}000\}$.

Measured median runtimes show that, in this specific Python implementation, Kahn's algorithm executes between $1.58\times$ and $1.81\times$ faster than iterative DFS across all tested acyclic workloads, and reaches $4.61\times$ to $7.28\times$ speedup on pure-cycle graphs due to zero-in-degree queue emptiness triggering immediate termination. Peak incremental Python heap allocations measured via `tracemalloc` remain comparable between both algorithms on sparse random, wide, and layered graphs, whereas DFS allocates up to $3.43\times$ more peak memory on deep chain graphs ($984.930\text{ KB}$ vs. $286.797\text{ KB}$ at $V = 10{,}000$) because its explicit stack grows to depth $V$. These empirical differences arise from implementation-level constant factors, data-structure mechanics, and topology-specific early termination rather than asymptotic superiority; neither algorithm is universally faster across all languages, runtimes, or cyclic graph structures.

---

## 1. Introduction and Problem Statement

Academic degree programs organize coursework around prerequisite dependencies. A student cannot enroll in an advanced course (such as `CS301`) until its foundational prerequisites (`CS201`, and transitively `CS101` and `MATH101`) have been satisfied. When curricula grow large or evolve across departments, manual verification becomes error-prone: valid schedules may be hard to construct, and accidental circular dependencies (for example, Course A requiring Course B while Course B requires Course A) make degree completion impossible.

From an algorithmic standpoint, the **Prerequisite Planner for University Courses** (Case Study No. 02) addresses two core questions for any finite catalog of courses and prerequisite pairs:

1. **Feasibility and Cycle Detection:** Does a valid sequential course schedule exist that respects all prerequisite constraints, or does the prerequisite structure contain a directed cycle?
2. **Schedule Construction:** If no cycle exists, how can a valid linear ordering of all courses be computed efficiently at scale?

Although topological sorting is a classical $O(V + E)$ problem, different linear-time algorithms rely on distinct traversal orders, auxiliary data structures, and cycle-detection mechanisms. Understanding how theoretical equivalence translates into practical runtime and memory differences in Python motivates this experimental investigation.

---

## 2. Objectives and Scope

The objectives of this study are:

- **Correctness Verification:** Verify that both Kahn's algorithm and iterative DFS produce valid topological orderings on acyclic graphs and accurately reject cyclic graphs (including self-loops) across unit tests and benchmark workloads.
- **Controlled Performance Evaluation:** Measure and compare execution time, incremental Python heap memory allocation, and exact operation counts across diverse graph topologies and vertex scales ($100$ to $50{,}000$ vertices).
- **Mechanistic Explanation:** Relate observed empirical differences to concrete implementation details (such as `collections.deque` vs. heap-allocated Python list stack frames) while separating measured observations from theoretical analysis.

**Scope boundaries:** This evaluation benchmarks the core topological sorting routines in `src/kahn.py` and `src/dfs.py` after graph construction (`src/graph.py`) has already produced the adjacency list and in-degree map. It evaluates five synthetic graph families generated in `benchmarks/run_benchmarks.py` and `benchmarks/graph_generators.py` using Python 3.13.18 on a single workstation. It does not benchmark C/C++ implementations, recursive DFS (which risks hitting Python's recursion limit on deep chains), or semester-packing extensions with parallel course capacity limits.

---

## 3. Mathematical Graph Representation

The prerequisite system is modeled as a directed graph $G = (V, E)$, where:

- $V$ is a finite set of unique course identifiers ($|V|$ vertices).
- $E \subseteq V \times V$ is a set of directed edges, where each edge $(u, v) \in E$ indicates that course $u$ is a direct prerequisite for course $v$ (`prerequisite -> dependent`).

A **topological ordering** of $G$ is a bijection (permutation) $\pi: V \to \{0, 1, \dots, |V|-1\}$ such that for every directed edge $(u, v) \in E$:

$$\pi(u) < \pi(v)$$

By classical graph theory, a directed graph $G$ admits a topological ordering if and only if $G$ is a **Directed Acyclic Graph (DAG)**. If $G$ contains a directed cycle $(v_0, v_1, \dots, v_k, v_0)$—including a self-loop $(v_0, v_0)$—no permutation can simultaneously satisfy $\pi(v_i) < \pi(v_{i+1})$ around the entire cycle.

### Implementation Data Structures (`src/graph.py`)

The helper `build_graph(courses, prerequisites)` validates inputs and constructs two Python dictionaries:

1. **Adjacency List (`adjacency: dict[str, list[str]]`):** Maps each course $u \in V$ to a list of its outgoing dependent courses $\{v : (u, v) \in E\}$. Using an adjacency list requires $\Theta(V + E)$ space, making it well suited for sparse prerequisite graphs.
2. **In-Degree Map (`indegree: dict[str, int]`):** Maps each course $v \in V$ to its count of incoming prerequisite edges, $\deg^-(v) = |\{u : (u, v) \in E\}|$.

Input validation in `build_graph` enforces that all course IDs are non-empty unique strings, rejects malformed prerequisite pairs or unknown course IDs with `ValueError`, and deduplicates repeated $(u, v)$ edges via a `seen_edges` set so duplicate prerequisite entries do not inflate in-degrees or edge counts.

---

## 4. Algorithms Evaluated

Both algorithms accept the pre-built `adjacency` dictionary (and `indegree` for Kahn's algorithm) and return an identical structured dictionary containing `is_possible`, `order`, `message`, `cycle_remaining`, and `stats`.

### 4.1 Kahn's Topological Sorting Algorithm (`src/kahn.py`)

**Working principle:** Kahn's algorithm uses in-degree elimination. A course with $\deg^-(v) = 0$ has no unsatisfied prerequisites and is immediately eligible to be scheduled.

1. Copy `indegree` into `remaining_indegree` so the caller's dictionary is not mutated.
2. Initialize a `collections.deque` (`queue`) containing all vertices with `remaining_indegree[course] == 0`.
3. Repeatedly pop a vertex `current` from the left of `queue` (`popleft()`), append it to `result`, and iterate over each dependent `neighbour` in `adjacency[current]`.
4. Decrement `remaining_indegree[neighbour]`; whenever `remaining_indegree[neighbour]` reaches `0`, append `neighbour` to `queue`.
5. After `queue` empties, check `len(result) == len(adjacency)`. If equal, return `result` as a valid topological ordering; otherwise, report a cycle and return all vertices with `remaining_indegree[course] > 0` in `cycle_remaining`.

**Theoretical complexity:** Each vertex enters and leaves the deque at most once, and each edge is examined at most once when its source vertex is popped. Time complexity is $O(V + E)$, and auxiliary space (beyond the input graph) is $O(V)$ for `remaining_indegree`, `queue`, and `result`.

### 4.2 Iterative DFS-Based Topological Sorting (`src/dfs.py`)

**Working principle:** Depth-First Search orders vertices by finishing time: a course finishes only after all courses reachable from it have finished. Reversing the post-order finishing list places every prerequisite before its dependents. To avoid Python's default recursion depth limit (`1000` frames) on deep prerequisite chains—verified in unit tests with `size = 1500`—the implementation uses an **explicit iterative stack**.

1. Initialize a `state` dictionary mapping every vertex to `WHITE` (`0`, unvisited), where `GRAY` (`1`) denotes active exploration and `BLACK` (`2`) denotes completed exploration.
2. Iterate over every `start` vertex in `adjacency`; if `state[start] == WHITE`, mark it `GRAY` and initialize `stack = [[start, 0]]`, where each stack frame is a mutable 2-element list `[current_course, next_neighbour_index]`.
3. While `stack` is non-empty, inspect the top frame `stack[-1]`:
   - If `next_index == len(adjacency[current])`, all outgoing edges have been explored: mark `state[current] = BLACK`, append `current` to `result`, and pop the stack frame.
   - Otherwise, fetch `neighbour = neighbours[next_index]`, increment `stack[-1][1]`, and inspect `state[neighbour]`:
     - If `GRAY`, a back edge to an active ancestor is found: immediately collect all `GRAY` vertices into `cycle_remaining` and terminate, returning `is_possible = False`.
     - If `WHITE`, mark `state[neighbour] = GRAY` and push `[neighbour, 0]` onto `stack`.
     - If `BLACK`, skip (already fully processed).
4. Once all vertices are `BLACK`, call `result.reverse()` and return `result`.

**Theoretical complexity:** Each vertex transitions `WHITE -> GRAY -> BLACK` at most once and each outgoing edge is inspected at most once via `next_index`. Reversing `result` takes $O(V)$. Thus, total time complexity is $O(V + E)$ and auxiliary space is $O(V)$ for `state`, `stack`, and `result`.

### 4.3 Correctness Verification

Both implementations are verified by an automated `unittest` suite (`tests/test_kahn.py` with 10 tests and `tests/test_dfs.py` with 9 tests; 19 tests total, all passing in `0.004s`). Test cases cover normal DAGs, edgeless graphs, multiple valid orderings, self-loops, 3-node cycles, 1,500-node deep chains, disconnected components, duplicate edges, and invalid course inputs. In addition, both benchmark runners independently validate every single algorithm output (`validate_order` / `validate_result`) outside timed execution, confirming $100\%$ correctness (`correct = True`) across all 32 benchmark records.

---

## 5. Experimental Environment

All benchmark scripts and verification runs reflect the environment recorded in the project and verified during inspection:

| Component | Observed Value |
|---|---|
| Operating System / Platform | `macOS-27.2.1-arm64-arm-64bit-Mach-O` |
| Architecture / Processor | `arm64` (`arm`) |
| Python Runtime | Python `3.13.18` (`Clang 23.1.3`) |
| Execution Environment | Project virtual environment (`.venv`) |
| Timing API | `time.perf_counter_ns()` (converted to milliseconds) |
| Memory Profiling API | Python standard library `tracemalloc` |

---

## 6. Benchmark Methodology

Experiments are split across two benchmark scripts and one aggregation/plotting script:

1. **`benchmarks/run_benchmarks.py`** evaluates sparse random DAGs (`sparse_random`) and outputs `results/benchmark_results.csv`.
2. **`benchmarks/run_workload_benchmarks.py`** evaluates four structured graph topologies (`chain`, `wide`, `layered`, `cyclic`) and outputs `results/workload_results.csv`.
3. **`benchmarks/analyze_results.py`** merges both datasets into `results/combined_results.csv` ($32$ rows), computes paired speedup ratios ($\text{DFS time} / \text{Kahn time}$) in `results/comparison_summary.csv` ($16$ pairs), and generates the three comparison figures.

### 6.1 Graph Sizes and Structures

- **Vertex counts ($V$):** Sparse random DAGs were evaluated at $V \in \{100, 1{,}000, 10{,}000, 50{,}000\}$. The four structured workloads were evaluated at $V \in \{100, 1{,}000, 10{,}000\}$.
- **Topology definitions:**
  - **Sparse Random DAG (`generate_sparse_dag`, seed `42 + V`):** Vertices `C0`..`C{V-1}` with up to $3$ randomly sampled edges per vertex strictly to higher-indexed vertices (`i -> j` with $j > i$), guaranteeing acyclicity and yielding $E = 3V - 6$ ($294$, $2{,}994$, $29{,}994$, and $149{,}994$ edges).
  - **Chain (`generate_chain`):** Single linear sequence `C0 -> C1 -> ... -> C{V-1}` with $E = V - 1$ edges ($99$, $999$, $9{,}999$). Maximizes longest path length ($V - 1$) and DFS stack depth ($V$).
  - **Wide (`generate_wide`):** Star-like topology from a single root `C0 -> Ci` for all $1 \le i < V$ with $E = V - 1$ edges ($99$, $999$, $9{,}999$). Minimizes depth ($1$) while maximizing fan-out and Kahn's peak queue width ($V - 1$).
  - **Layered (`generate_layered`, seed `42`):** Divides $V$ vertices into $4$ layers of size $\lfloor V/4 \rfloor$; each vertex in layers $0$–$2$ connects to $\min(3, \text{layer\_size})$ randomly sampled vertices in the next layer, yielding $E = 2.25V$ edges ($225$, $2{,}250$, $22{,}500$).
  - **Cyclic (`generate_cyclic`):** Identical to `chain` plus one closing back edge `(C{V-1}, C0)`, forming a single directed cycle of length $V$ with $E = V$ edges ($100$, $1{,}000$, $10{,}000$). Every vertex has in-degree $1$.

### 6.2 Timing, Warm-Up, and Median Metric

Graph generation and `build_graph()` are executed **outside** the timed region so measurements reflect only topological sorting. Each algorithm receives `WARMUP_RUNS = 2` untimed executions followed by `REPETITIONS = 7` timed calls wrapped with `time.perf_counter_ns()`. Timings are converted to milliseconds (`ns / 1_000_000`) and summarized using the **median** (`statistics.median`) to reduce sensitivity to transient OS scheduling jitter.

### 6.3 Memory Measurement Methodology

Peak memory is measured in a separate untimed pass using Python's `tracemalloc`:

```python
tracemalloc.start()
algorithm()
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
return peak / 1024  # kilobytes (KiB)
```

**Critical distinction:** `tracemalloc.get_traced_memory()[1]` reports only the **peak incremental Python heap allocations** made *during* the `algorithm()` call (e.g., `remaining_indegree`, `queue`, `state`, `stack`, `result`). It does **not** measure total OS process resident set size (RSS), the Python interpreter footprint, or the pre-built `adjacency` and `indegree` dictionaries passed into the function.

### 6.4 Operation-Count Definition

Both algorithms record deterministic execution counters inside `stats`:
- **Vertex operations:** `vertices_processed` for Kahn; `vertices_discovered` for DFS.
- **Edge operations:** `edges_examined` for both algorithms (number of outgoing neighbour inspections executed before completion or early termination).
- **Total operations** (in `benchmark_results.csv`): `vertex_operations + edge_operations`.

---

## 7. Experimental Results

All 16 paired comparisons from `results/comparison_summary.csv` and operation counts from `results/combined_results.csv` are presented below by workload.

### 7.1 Sparse Random DAGs (`sparse_random`)

| Vertices ($V$) | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (DFS/Kahn) | Kahn Mem (KB) | DFS Mem (KB) | Kahn Ops ($V_{\text{op}} + E_{\text{op}}$) | DFS Ops ($V_{\text{op}} + E_{\text{op}}$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 294 | 0.030375 | 0.054958 | 1.809 | 5.469 | 4.742 | 100 + 294 | 100 + 294 |
| 1,000 | 2,994 | 0.343542 | 0.593667 | 1.728 | 37.000 | 38.117 | 1,000 + 2,994 | 1,000 + 2,994 |
| 10,000 | 29,994 | 4.003875 | 6.311291 | 1.576 | 295.590 | 304.117 | 10,000 + 29,994 | 10,000 + 29,994 |
| 50,000 | 149,994 | 19.422833 | 32.266792 | 1.661 | 2,321.043 | 2,816.117 | 50,000 + 149,994 | 50,000 + 149,994 |

**Observations:** Both algorithms execute the exact same logical work ($V$ vertex operations and $E$ edge examinations) and scale linearly with input size: increasing $V$ by $500\times$ ($100 \to 50{,}000$) increases Kahn's median time by $639\times$ ($0.030375 \to 19.422833\text{ ms}$) and DFS's by $587\times$ ($0.054958 \to 32.266792\text{ ms}$). Across all four scales, Kahn consistently finishes $1.58\times$ to $1.81\times$ faster. Peak allocations are nearly identical up to $V = 10{,}000$, diverging slightly at $V = 50{,}000$ where DFS peaks at $2{,}816.117\text{ KB}$ vs. Kahn's $2{,}321.043\text{ KB}$ ($1.21\times$ higher for DFS).

### 7.2 Chain Graphs (`chain`)

| Vertices ($V$) | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (DFS/Kahn) | Kahn Mem (KB) | DFS Mem (KB) | Kahn Ops ($V_{\text{op}} + E_{\text{op}}$) | DFS Ops ($V_{\text{op}} + E_{\text{op}}$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 99 | 0.019584 | 0.031791 | 1.623 | 4.859 | 6.953 | 100 + 99 | 100 + 99 |
| 1,000 | 999 | 0.200500 | 0.330667 | 1.649 | 34.938 | 100.258 | 1,000 + 999 | 1,000 + 999 |
| 10,000 | 9,999 | 1.915500 | 3.428084 | 1.790 | 286.797 | 984.930 | 10,000 + 9,999 | 10,000 + 9,999 |

**Observations:** Runtime speedup increases modestly with chain length ($1.62\times \to 1.79\times$). More notably, `chain` exposes the sharpest memory divergence among acyclic topologies: at $V = 10{,}000$, DFS reaches $984.930\text{ KB}$ while Kahn requires only $286.797\text{ KB}$ ($3.43\times$ lower).

### 7.3 Wide Graphs (`wide`)

| Vertices ($V$) | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (DFS/Kahn) | Kahn Mem (KB) | DFS Mem (KB) | Kahn Ops ($V_{\text{op}} + E_{\text{op}}$) | DFS Ops ($V_{\text{op}} + E_{\text{op}}$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 99 | 0.017292 | 0.028625 | 1.655 | 5.375 | 4.742 | 100 + 99 | 100 + 99 |
| 1,000 | 999 | 0.182917 | 0.309375 | 1.691 | 42.676 | 38.117 | 1,000 + 999 | 1,000 + 999 |
| 10,000 | 9,999 | 1.927709 | 3.208500 | 1.664 | 299.684 | 304.117 | 10,000 + 9,999 | 10,000 + 9,999 |

**Observations:** `wide` is the only topology where Kahn's measured `tracemalloc` peak slightly exceeds DFS's at smaller sizes ($5.375\text{ KB}$ vs. $4.742\text{ KB}$ at $V = 100$; $42.676\text{ KB}$ vs. $38.117\text{ KB}$ at $V = 1{,}000$), before converging at $V = 10{,}000$ ($299.684\text{ KB}$ vs. $304.117\text{ KB}$). Despite holding $V - 1$ items in the queue simultaneously, Kahn remains $1.66\times$ to $1.69\times$ faster than DFS.

### 7.4 Layered Graphs (`layered`)

| Vertices ($V$) | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (DFS/Kahn) | Kahn Mem (KB) | DFS Mem (KB) | Kahn Ops ($V_{\text{op}} + E_{\text{op}}$) | DFS Ops ($V_{\text{op}} + E_{\text{op}}$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 225 | 0.024541 | 0.044459 | 1.812 | 5.375 | 4.742 | 100 + 225 | 100 + 225 |
| 1,000 | 2,250 | 0.270625 | 0.477875 | 1.766 | 37.520 | 38.117 | 1,000 + 2,250 | 1,000 + 2,250 |
| 10,000 | 22,500 | 2.938208 | 5.069166 | 1.725 | 299.684 | 304.117 | 10,000 + 22,500 | 10,000 + 22,500 |

**Observations:** With an intermediate edge density ($E = 2.25V$) and shallow $4$-layer depth, layered DAGs exhibit runtime and memory scaling closely tracking `sparse_random` and `wide`: Kahn achieves $1.73\times$ to $1.81\times$ speedup, and both algorithms converge near $\sim 300\text{ KB}$ at $V = 10{,}000$.

### 7.5 Cyclic Graphs (`cyclic`)

| Vertices ($V$) | Edges ($E$) | Kahn Time (ms) | DFS Time (ms) | Speedup (DFS/Kahn) | Kahn Mem (KB) | DFS Mem (KB) | Kahn Ops ($V_{\text{op}} + E_{\text{op}}$) | DFS Ops ($V_{\text{op}} + E_{\text{op}}$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 100 | 0.004125 | 0.019000 | 4.606 | 4.883 | 7.891 | **0 + 0** | 100 + 100 |
| 1,000 | 1,000 | 0.029791 | 0.206542 | 6.933 | 34.805 | 108.934 | **0 + 0** | 1,000 + 1,000 |
| 10,000 | 10,000 | 0.328167 | 2.390250 | 7.284 | 286.664 | 1,068.137 | **0 + 0** | 10,000 + 10,000 |

**Observations:** In the `cyclic` workload, Kahn records **zero** vertex and edge operations across all three sizes, while DFS performs $V$ vertex discoveries and $V$ edge examinations. Consequently, Kahn runs $4.61\times$ to $7.28\times$ faster and consumes $3.73\times$ less peak allocation at $V = 10{,}000$ ($286.664\text{ KB}$ vs. $1{,}068.137\text{ KB}$).

---

## 8. Runtime Comparison

![Kahn vs DFS: Runtime Comparison](../results/runtime_comparison.png)

Plotting median execution time against vertex count on log–log axes (`runtime_comparison.png`) confirms linear $O(V + E)$ scaling visually: all curves form nearly parallel straight lines with slopes close to $1$ across $V \in [10^2, 5 \times 10^4]$.

Several structural patterns emerge from the measured curves:
- **Consistent vertical separation on DAGs:** For every acyclic topology (`sparse_random`, `layered`, `chain`, `wide`), the solid Kahn curve lies uniformly below its dashed DFS counterpart.
- **Density ordering:** Within each algorithm, runtime tracks edge count $E$. At $V = 10{,}000$, `sparse_random` ($E = 29{,}994$) takes the longest ($4.004\text{ ms}$ Kahn; $6.311\text{ ms}$ DFS), followed by `layered` ($E = 22{,}500$; $2.938\text{ ms}$ Kahn; $5.069\text{ ms}$ DFS), and then `chain` and `wide` ($E = 9{,}999$; $1.916\text{–}1.928\text{ ms}$ Kahn; $3.209\text{–}3.428\text{ ms}$ DFS).
- **Cyclic outlier:** The green solid curve (`Kahn - cyclic`) sits roughly an order of magnitude below all DAG curves ($0.328\text{ ms}$ at $V = 10{,}000$), while `DFS - cyclic` ($2.390\text{ ms}$) sits among the $E \approx V$ acyclic curves because DFS still traverses the entire ring before hitting the closing back edge `(C9999, C0)`.

---

## 9. Memory Comparison

![Kahn vs DFS: Peak Python Allocation](../results/memory_comparison.png)

In `memory_comparison.png`, two distinct regimes appear:

1. **Clustered $O(V)$ baseline ($\sim 300\text{ KB}$ at $V = 10{,}000$):** All five Kahn workloads (`286.664` to `299.684 KB` at $V = 10{,}000$) and three DFS workloads with shallow traversal depth (`wide`, `layered`, `sparse_random`, all `304.117 KB` at $V = 10{,}000$) cluster tightly along the same line. Notice that DFS reports the exact same peak values (`4.742`, `38.117`, `304.117 KB`) across `wide`, `layered`, and `sparse_random` at $V = 100, 1{,}000, 10{,}000$: in `wide` and `layered`, DFS stack depth is small ($O(1)$ to $4$), and in `sparse_random`, the high-probability shallow/bounded stack is dominated by the fixed-size `state` dictionary, `result` list, and pre-sized Python dict table.
2. **Deep-stack regime (`DFS - chain` and `DFS - cyclic`, $\sim 1{,}000\text{ KB}$ at $V = 10{,}000$):** Both `DFS - chain` ($984.930\text{ KB}$) and `DFS - cyclic` ($1{,}068.137\text{ KB}$) diverge sharply upward, reaching $>3.4\times$ the peak allocation of Kahn.

---

## 10. Speedup Comparison

![Kahn Speedup Relative to DFS](../results/speedup_comparison.png)

Defining speedup as $S = T_{\text{DFS}} / T_{\text{Kahn}}$ (so $S > 1$ indicates Kahn finished in less wall-clock time):

- **Acyclic DAG regime ($1.58\times \le S \le 1.81\times$):** Across all $13$ acyclic benchmark pairs (`sparse_random`, `chain`, `wide`, `layered`), the speedup remains tightly bounded in a narrow band between $1.576\times$ (`sparse_random`, $V=10{,}000$) and $1.812\times$ (`layered`, $V=100$). There is no runaway divergence as $V$ grows to $50{,}000$, confirming that both algorithms share the same asymptotic growth rate and differ by a roughly constant per-vertex/per-edge factor.
- **Pure-cycle regime ($4.61\times \le S \le 7.28\times$):** On `cyclic`, speedup rises from $4.606\times$ at $V = 100$ to $6.933\times$ at $V = 1{,}000$ and $7.284\times$ at $V = 10{,}000$, because Kahn's $O(V)$ initialization detects no zero-in-degree vertices and bypasses graph traversal altogether, whereas DFS must walk all $V$ vertices and edges before detecting `(C{V-1}, C0)` as a back edge.

---

## 11. Interpretation and Discussion

### 11.1 Why Runtimes Differ Despite Equal $O(V + E)$ Complexity

Asymptotic notation $O(V + E)$ hides constant multiplicative factors determined by Python bytecode execution, object allocation, and container implementation. On every tested DAG, `vertex_operations` and `edge_operations` are identical for Kahn and DFS, yet Kahn executes roughly $1.6\times$–$1.8\times$ faster. Inspection of `src/kahn.py` and `src/dfs.py` explains this gap:

1. **Heap-allocated stack frames vs. C-level `deque`:** Iterative DFS stores each active frame as a mutable two-element Python `list` (`[neighbour, 0]`) inside `stack`. For each vertex pushed and popped, Python allocates a `list` object, unpacks `current, next_index = stack[-1]`, mutates `stack[-1][1] += 1` inside the inner loop, and later pops the frame. By contrast, Kahn uses `collections.deque` (implemented in C in CPython) holding direct string references with no wrapper list allocation.
2. **Two loop iterations per vertex vs. one:** In `dfs_topological_sort`, every vertex enters the `while stack:` body at least twice (once when its outgoing edges are explored, and once when `next_index == len(neighbours)` triggers finishing and `stack.pop()`), plus a final `result.reverse()`. In `kahn_topological_sort`, each vertex is popped and appended to `result` in a single `while queue:` iteration.
3. **Per-iteration bookkeeping overhead:** DFS evaluates `stats["max_stack_size"] = max(stats["max_stack_size"], len(stack))` on *every* iteration of `while stack:` (roughly $V + E$ or $2V + E$ times) and performs up to two dictionary lookups per edge (`state[neighbour] == GRAY`, `state[neighbour] == WHITE`). Kahn updates `max_queue_size` once per popped vertex ($V$ times) and updates `remaining_indegree[neighbour]` in place.

### 11.2 Why `tracemalloc` Memory Peaks Diverge on Deep vs. Wide Graphs

- **Deep chains (`chain`, `cyclic`):** In a chain of length $V$, DFS pushes every vertex onto `stack` before any vertex reaches `next_index == len(neighbours)` and pops. At peak depth, `stack` holds $V$ references to $V$ distinct 2-element Python lists `[course, index]`—adding roughly $680\text{–}780\text{ KB}$ of temporary frame allocations at $V = 10{,}000$ on top of the `state` dictionary and `result` list. Meanwhile, Kahn's `queue` never holds more than $1$ vertex on `chain` (or $0$ on `cyclic`).
- **Wide graphs (`wide`):** In `wide`, `C0` fans out to $V - 1$ leaves. Kahn pushes all $V - 1$ leaves into `deque` simultaneously, explaining why Kahn's `tracemalloc` peak slightly exceeds DFS's at $V = 100$ ($5.375$ vs. $4.742\text{ KB}$) and $V = 1{,}000$ ($42.676$ vs. $38.117\text{ KB}$), whereas DFS stack depth never exceeds $2$. At $V = 10{,}000$, `deque` block allocations (`299.684 KB`) remain compact enough to stay nearly equal to DFS (`304.117 KB`).

### 11.3 Special Early-Termination Behavior on Cyclic Graphs

In `generate_cyclic(V)`, every vertex has `indegree == 1`. When `kahn_topological_sort` builds its initial `queue`, zero vertices qualify, so `while queue:` does not run at all (`0` vertex operations, `0` edge operations). Kahn pays only the $O(V)$ cost of copying `indegree`, scanning for zeros, and building `cycle_remaining`. Conversely, DFS traverses `C0 -> C1 -> ... -> C{V-1} -> C0`—visiting all $V$ vertices and $V$ edges before encountering `state["C0"] == GRAY`—and additionally constructs `cycle_remaining` via a full scan of `state.items()` (`1068.137 KB` vs. `984.930 KB` on `chain`).

Crucially, **this does not mean Kahn is universally faster on cyclic graphs**. If a graph consists of a $9{,}990$-vertex acyclic prerequisite prefix leading into a small $10$-vertex cycle, Kahn would process all $9{,}990$ acyclic vertices before its queue empties, whereas DFS might discover the cycle almost immediately if vertex iteration encounters the cycle component first. Similarly, in a programming language with recursive native call stacks or flat struct stacks (e.g., C++ or Rust), iterative-frame allocation overhead disappears and the constant-factor comparison could narrow or reverse.

### 11.4 Separating Measured Facts, Theoretical Analysis, and Interpretation

- **Measured facts:** Exact median timings (`0.004125 ms` to `32.266792 ms`), `tracemalloc` peaks (`4.742 KB` to `2816.117 KB`), operation counts (`0` to `199,994`), and $100\%$ validation pass status across the 16 paired benchmark cases and 19 unit tests.
- **Theoretical analysis:** Both algorithms have $O(V + E)$ time complexity and $O(V)$ auxiliary space complexity; neither can beat linear asymptotic scaling on general DAGs.
- **Interpretation:** Observed speedups ($1.58\times$–$1.81\times$ on DAGs, $4.61\times$–$7.28\times$ on pure cycles) and deep-stack memory gaps reflect CPython container semantics (`deque` vs. heap-allocated `[node, idx]` list frames) and workload-specific termination conditions, not asymptotic dominance. Benchmark results constitute empirical evidence on these workloads, not a mathematical proof of universal superiority.

---

## 12. Limitations and Threats to Validity

1. **Python-specific and implementation-specific bias:** Both algorithms include instrumentation (`stats` dictionary updates and `max(...)` tracking inside loops). Different Python encodings—such as storing iterator objects instead of `[node, index]` lists in DFS, or removing instrumentation—would alter constant factors.
2. **Incremental heap vs. total RAM:** `tracemalloc` tracks only Python objects allocated during the algorithm call. Total process memory (including the pre-built `adjacency` list, `indegree` map, and CPython runtime) is not captured by `peak_memory_kb`.
3. **Single-cycle topology bias:** The `cyclic` benchmark tests only a single full-graph cycle with zero source vertices. Mixed graphs combining large DAG prefixes with small localized cycles, or multi-cycle graphs, were not benchmarked.
4. **Scale ceiling on structured workloads:** Structured workloads (`chain`, `wide`, `layered`, `cyclic`) were measured up to $V = 10{,}000$, whereas only `sparse_random` was measured up to $V = 50{,}000$.
5. **Single-machine timing noise:** Despite `2` warm-up runs and taking the median of `7` repetitions, microsecond-scale measurements (e.g., `0.004125 ms` at $V = 100$) remain sensitive to OS background scheduling and CPU frequency scaling.
6. **Synthetic workloads only:** No real-world university course catalog dataset is currently stored in `data/`; synthetic generators assume bounded out-degree ($3$ in `sparse_random` and `layered`) or stylized extremes (`chain`, `wide`, `cyclic`).

---

## 13. Conclusion

Both Kahn's algorithm and iterative three-color DFS reliably solve the university course prerequisite planning problem in $O(V + E)$ time and $O(V)$ auxiliary space, achieving $100\%$ validation accuracy across all unit tests and benchmark workloads. Within this Python 3.13.18 implementation, Kahn's algorithm is the stronger practical choice for the prerequisite planner: it avoids heap-allocated stack frames, runs $1.58\times$–$1.81\times$ faster across all evaluated DAG topologies, uses over $3.4\times$ less peak incremental memory on deep prerequisite chains, and naturally models semester-by-semester course eligibility via zero in-degree queues. Iterative DFS remains a clean, recursion-safe alternative that tracks active dependency paths directly via `GRAY` states for diagnostic cycle reporting. Future work should benchmark real institutional course catalogs, evaluate graphs with localized sub-cycles inside larger DAGs, and explore level-by-level (semester-aware) scheduling constraints.

---

## 14. References

1. Kahn, A. B. (1962). Topological sorting of large networks. *Communications of the ACM*, 5(11), 558–562.
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press. (Chapter 20: Elementary Graph Algorithms — Depth-First Search and Topological Sort).
3. Project Documentation: `docs/algorithm_design.md` — *Prerequisite Planner for University Courses: Algorithm Design Document*.
4. Project Implementation & Benchmarks: `src/graph.py`, `src/kahn.py`, `src/dfs.py`, `benchmarks/run_benchmarks.py`, `benchmarks/run_workload_benchmarks.py`, `benchmarks/analyze_results.py`, and CSV outputs in `results/`.
