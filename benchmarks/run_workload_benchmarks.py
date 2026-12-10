
import csv
import statistics
import time
import tracemalloc

from pathlib import Path

from src.graph import build_graph
from src.kahn import kahn_topological_sort
from src.dfs import dfs_topological_sort

from benchmarks.graph_generators import (
    generate_chain,
    generate_wide,
    generate_layered,
    generate_cyclic,
)


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results" / "workload_results.csv"

SIZES = [100, 1000, 10000]
REPETITIONS = 7


def validate_result(result, courses, prerequisites, cyclic):

    if cyclic:
        return (
            not result["is_possible"]
            and result["order"] == []
        )

    if not result["is_possible"]:
        return False

    order = result["order"]

    if len(order) != len(courses):
        return False

    if len(set(order)) != len(order):
        return False

    position = {
        course: index
        for index, course in enumerate(order)
    }

    if set(position) != set(courses):
        return False

    return all(
        position[u] < position[v]
        for u, v in prerequisites
    )


def measure_time(algorithm):

    for _ in range(2):
        algorithm()

    timings = []

    for _ in range(REPETITIONS):

        start = time.perf_counter_ns()
        algorithm()
        end = time.perf_counter_ns()

        timings.append(
            (end - start) / 1_000_000
        )

    return statistics.median(timings)


def measure_memory(algorithm):

    tracemalloc.start()

    algorithm()

    _, peak = tracemalloc.get_traced_memory()

    tracemalloc.stop()

    return peak / 1024


def main():

    workloads = {
        "chain": generate_chain,
        "wide": generate_wide,
        "layered": generate_layered,
        "cyclic": generate_cyclic,
    }

    records = []

    for workload_name, generator in workloads.items():

        # Keep the wide workload manageable:
        # its single root has V-1 outgoing edges.
        sizes = SIZES if workload_name != "wide" else SIZES

        for size in sizes:

            courses, prerequisites = generator(size)

            adjacency, indegree = build_graph(
                courses,
                prerequisites
            )

            algorithms = {
                "Kahn": lambda: kahn_topological_sort(
                    adjacency,
                    indegree
                ),
                "DFS": lambda: dfs_topological_sort(
                    adjacency
                ),
            }

            cyclic = workload_name == "cyclic"

            print(
                f"\n{workload_name.upper()} | "
                f"V={size} | E={len(prerequisites)}"
            )

            for name, algorithm in algorithms.items():

                median_ms = measure_time(algorithm)

                peak_kb = measure_memory(algorithm)

                result = algorithm()

                correct = validate_result(
                    result,
                    courses,
                    prerequisites,
                    cyclic
                )

                if not correct:
                    raise RuntimeError(
                        f"{name} failed: {workload_name}, "
                        f"V={size}"
                    )

                stats = result["stats"]

                if name == "Kahn":
                    vertex_ops = stats["vertices_processed"]
                else:
                    vertex_ops = stats["vertices_discovered"]

                edge_ops = stats["edges_examined"]

                records.append({
                    "workload": workload_name,
                    "algorithm": name,
                    "vertices": size,
                    "edges": len(prerequisites),
                    "median_time_ms": round(median_ms, 6),
                    "peak_memory_kb": round(peak_kb, 3),
                    "vertex_operations": vertex_ops,
                    "edge_operations": edge_ops,
                    "correct": correct,
                })

                print(
                    f"{name}: {median_ms:.6f} ms | "
                    f"{peak_kb:.3f} KB | "
                    f"Correct: {correct}"
                )

    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        writer.writeheader()
        writer.writerows(records)

    print("\nWorkload experiments completed.")
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
