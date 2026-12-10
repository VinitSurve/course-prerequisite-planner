
# Prerequisite Planner for University Courses
## Algorithm Design Document

**Case Study No.:** 02  
**Topic:** Directed Graphs and Topological Sorting  
**Primary Algorithm:** Kahn's Algorithm  
**Alternative Algorithm:** DFS-Based Topological Sorting  
**Implementation Language:** Python 3.13.18

---

## 1. Introduction

Universities offer courses that may require students to complete other courses before enrollment. These prerequisite relationships impose ordering constraints.

The objective of this project is to determine whether all courses can be completed in a valid order and detect circular prerequisite dependencies.

The problem is modelled using a directed graph and solved using topological sorting.

Two algorithms are implemented and compared:

1. Kahn's Algorithm.
2. DFS-Based Topological Sorting.

## 2. Problem Definition

Given a finite collection of university courses and directed prerequisite relationships, determine whether a valid course completion sequence exists.

If a valid ordering exists, return one possible topological ordering. Otherwise, report a circular dependency.

### 2.1 Input

- A collection of unique course identifiers.
- A collection of prerequisite pairs.

Each pair `(u, v)` means course `u` must be completed before course `v`.

### 2.2 Output

A structured result containing:

- Whether a valid ordering exists.
- A valid course sequence, if possible.
- A cycle-detection message.
- Algorithm operation statistics.

### 2.3 Assumptions

1. Every course has a unique identifier.
2. Course dependencies are directed.
3. An edge represents prerequisite to dependent course.
4. All courses must be included in a successful ordering.
5. Duplicate prerequisite relationships are ignored.
6. Unknown course identifiers are invalid.
7. Self-dependencies are treated as cycles.
8. Multiple valid orderings are permitted.

## 3. Mathematical Model

Represent the university as a directed graph:

G = (V, E)

Where:

- V represents the set of courses.
- E represents prerequisite relationships.

For every edge:

(u, v) ∈ E

Course u must be completed before course v.

A valid ordering is a permutation of vertices satisfying:

position(u) < position(v)

for every directed edge (u, v).

A topological ordering exists if and only if the directed graph is acyclic.

## 4. Data Structure Selection

### 4.1 Adjacency List

The graph is represented using an adjacency list.

Each course stores its outgoing dependent courses.

Advantages:

- Efficient storage for sparse graphs.
- Direct access to neighbouring vertices.
- Supports O(V + E) graph traversal.

### 4.2 In-Degree Dictionary

For each vertex v:

indegree(v) = number of incoming edges.

This represents the number of prerequisite relationships that remain to be processed.

### 4.3 DFS State Dictionary

DFS uses three vertex states:

| State | Meaning |
|---|---|
| WHITE (0) | Unvisited |
| GRAY (1) | Currently being explored |
| BLACK (2) | Fully explored |

An edge to a GRAY vertex indicates a directed cycle.

## 5. Algorithm 1: Kahn's Algorithm

### 5.1 Working Principle

Kahn's algorithm repeatedly selects vertices with zero in-degree.

These vertices have no remaining prerequisites and can be scheduled immediately.

After processing a vertex, its outgoing edges are removed conceptually by decrementing the in-degree of its dependent vertices.

When a dependent vertex reaches zero in-degree, it becomes eligible for processing.

### 5.2 Pseudocode

KAHN(G):

1. Calculate in-degree of every vertex.
2. Initialize an empty queue.
3. Add all zero in-degree vertices to the queue.
4. Initialize an empty result list.

5. WHILE queue is not empty:
   a. Remove a vertex u.
   b. Append u to result.
   c. For every neighbour v of u:
      i. Decrease indegree(v).
      ii. If indegree(v) becomes zero:
          Add v to queue.

6. IF result contains all vertices:
      Return valid topological ordering.
   ELSE:
      Report a directed cycle.

### 5.3 Cycle Detection

If fewer than V vertices are processed, the graph contains a directed cycle.

### 5.4 Complexity

Time Complexity:

O(V + E)

Auxiliary Space Complexity:

O(V)

The adjacency list requires O(V + E) storage.

## 6. Algorithm 2: DFS-Based Topological Sorting

### 6.1 Working Principle

DFS explores each vertex and its outgoing edges.

A vertex is added to the finishing-order list after all its neighbours have been explored.

The finishing-order list is reversed to obtain the topological ordering.

An explicit iterative stack is used instead of recursive function calls to avoid Python recursion-depth limitations.

### 6.2 Pseudocode

DFS-TOPOLOGICAL-SORT(G):

1. Mark all vertices WHITE.
2. Initialize an empty finishing-order list.

3. FOR each vertex u:
   a. If u is WHITE:
      i. Begin DFS from u.

4. During DFS:
   a. Mark the current vertex GRAY.
   b. Explore each outgoing neighbour.
   c. If a neighbour is GRAY:
      Report a directed cycle.
   d. If a neighbour is WHITE:
      Explore that neighbour.
   e. After all neighbours are explored:
      Mark the current vertex BLACK.
      Append it to finishing order.

5. Reverse finishing order.
6. Return the topological ordering.

### 6.3 Cycle Detection

An edge from a currently explored vertex to a GRAY vertex indicates a back edge.

This establishes the presence of a directed cycle.

### 6.4 Complexity

Time Complexity:

O(V + E)

Auxiliary Space Complexity:

O(V)

The explicit traversal stack, state dictionary and output list require linear space.

## 7. Correctness Reasoning

### 7.1 Kahn's Algorithm

Every vertex enters the queue only when its in-degree reaches zero.

This means all incoming prerequisite relationships have already been processed.

Consequently, when a vertex is appended to the result, all its prerequisites occur earlier.

If all vertices are processed, the resulting sequence is a valid topological ordering.

If some vertices remain, the remaining directed graph contains a cycle.

### 7.2 DFS Algorithm

A GRAY vertex represents an active vertex on the DFS traversal path.

An edge to a GRAY vertex creates a directed cycle.

If no such edge is encountered, every vertex is completed after all its outgoing neighbours.

Therefore, reversing the finishing order places every prerequisite before its dependent course.

## 8. Correctness Invariants

1. Every course appears at most once in the output.
2. Every prerequisite must appear before its dependent course.
3. Kahn's queue contains only zero in-degree courses.
4. In-degree represents unprocessed incoming relationships.
5. DFS GRAY vertices belong to the active traversal path.
6. A successful ordering contains exactly V vertices.

## 9. Algorithm Comparison

| Factor | Kahn | DFS |
|---|---|---|
| Technique | In-degree elimination | Depth-first traversal |
| Cycle detection | Incomplete processing | Back edge |
| Time complexity | O(V + E) | O(V + E) |
| Auxiliary space | O(V) | O(V) |
| Implementation | Queue | Explicit stack |
| Long-chain behaviour | Iterative | Iterative |
| Main advantage | Scheduling eligibility | Natural traversal-based cycle detection |

Both algorithms provide the same asymptotic complexity, but their practical performance can differ.

## 10. Implementation Architecture

The project is divided into independent modules:

- `src/graph.py`: Graph construction and input validation.
- `src/kahn.py`: Kahn's topological sorting.
- `src/dfs.py`: Iterative DFS topological sorting.
- `tests/`: Automated correctness tests.
- `benchmarks/`: Benchmarking and visualization scripts.
- `data/`: Dataset storage.
- `results/`: Experimental outputs.
- `docs/`: Project documentation.
- `presentations/`: Presentation material.

## 11. Conclusion

The prerequisite planning problem is appropriately modelled as a directed graph.

Both Kahn's algorithm and DFS-based topological sorting provide correct solutions with O(V + E) time complexity.

Kahn's algorithm is selected as the primary implementation because its queue-based processing naturally represents course eligibility and avoids recursion-depth limitations.

DFS provides an alternative implementation using vertex states and finishing order.

Experimental performance comparisons are documented separately in the benchmark and analysis report.
