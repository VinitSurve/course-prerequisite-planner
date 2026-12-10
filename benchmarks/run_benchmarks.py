
import csv
import platform
import random
import statistics
import sys
import time
import tracemalloc

from pathlib import Path

from src.graph import build_graph
from src.kahn import kahn_topological_sort
from src.dfs import dfs_topological_sort


# Reproducibility settings
SIZES = [100, 1000, 10000, 50000]
REPETITIONS = 7
WARMUP_RUNS = 2
RANDOM_SEED = 42

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"

RESULTS_DIR.mkdir(exist_ok=True)


def generate_sparse_dag(size, seed):
    """
    Generate a reproducible sparse DAG.

    Every edge goes from a lower-index vertex
    to a higher-index vertex.

    Therefore, generated graphs cannot contain cycles.
    """

    rng = random.Random(seed)

    courses = [
        f"C{i}"
        for i in range(size)
    ]

    prerequisites = []

    max_out_degree = 3

    for i in range(size):

        candidates = range(i + 1, size)

        count = min(
            max_out_degree,
            size - i - 1
        )

        if count == 0:
            continue

        targets = rng.sample(
            candidates,
            count
        )

        for target in targets:
            prerequisites.append(
                (courses[i], courses[target])
            )

    return courses, prerequisites


def validate_order(result, courses, prerequisites):
    """
    Independently validate algorithm output.
    """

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


def measure_runtime(algorithm, repetitions):
    """
    Measure algorithm execution time only.
    """

    timings = []
    last_result = None

    # Warm-up runs are not included in measurements.
    for _ in range(WARMUP_RUNS):
        last_result = algorithm()

    for _ in range(repetitions):

        start = time.perf_counter_ns()

        last_result = algorithm()

        end = time.perf_counter_ns()

        timings.append(
            (end - start) / 1_000_000
        )

    return statistics.median(timings), last_result


def measure_peak_memory(algorithm):
    """
    Measure incremental Python allocation peak.

    This is not total process RAM usage.
    """

    tracemalloc.start()

    algorithm()

    current, peak = tracemalloc.get_traced_memory()

    tracemalloc.stop()

    return peak / 1024


def run_benchmark():

    output_file = RESULTS_DIR / "benchmark_results.csv"

    records = []

    print("\n========== ENVIRONMENT ==========")
    print("Python:", sys.version.split()[0])
    print("Platform:", platform.platform())
    print("Processor:", platform.processor())
    print("Repetitions:", REPETITIONS)
    print("Warm-up runs:", WARMUP_RUNS)
    print("Random seed:", RANDOM_SEED)

    for size in SIZES:

        print(f"\n========== GRAPH SIZE: {size} ==========")

        courses, prerequisites = generate_sparse_dag(
            size,
            RANDOM_SEED + size
        )

        # Graph construction is outside the timed region.
        adjacency, indegree = build_graph(
            courses,
            prerequisites
        )

        edge_count = len(prerequisites)

        algorithms = {
            "Kahn": lambda: kahn_topological_sort(
                adjacency,
                indegree
            ),
            "DFS": lambda: dfs_topological_sort(
                adjacency
            ),
        }

        for algorithm_name, algorithm in algorithms.items():

            median_ms, result = measure_runtime(
                algorithm,
                REPETITIONS
            )

            # Verify correctness outside timed execution.
            correct = validate_order(
                result,
                courses,
                prerequisites
            )

            if not correct:
                raise RuntimeError(
                    f"{algorithm_name} failed validation "
                    f"for graph size {size}"
                )

            # Memory measurement is a separate experiment.
            peak_memory_kb = measure_peak_memory(
                algorithm
            )

            stats = result["stats"]

            if algorithm_name == "Kahn":
                vertex_operations = stats["vertices_processed"]
                edge_operations = stats["edges_examined"]

                total_operations = (
                    vertex_operations + edge_operations
                )

            else:
                vertex_operations = stats["vertices_discovered"]
                edge_operations = stats["edges_examined"]

                total_operations = (
                    vertex_operations + edge_operations
                )

            record = {
                "algorithm": algorithm_name,
                "vertices": size,
                "edges": edge_count,
                "repetitions": REPETITIONS,
                "median_time_ms": round(median_ms, 6),
                "peak_memory_kb": round(peak_memory_kb, 3),
                "vertex_operations": vertex_operations,
                "edge_operations": edge_operations,
                "total_operations": total_operations,
                "correct": correct,
            }

            records.append(record)

            print(
                f"{algorithm_name}: "
                f"{median_ms:.6f} ms | "
                f"{peak_memory_kb:.3f} KB | "
                f"Operations: {total_operations} | "
                f"Correct: {correct}"
            )

    # Export results to CSV.
    if records:

        with output_file.open(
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

    print("\n========== BENCHMARK COMPLETE ==========")
    print("Results saved to:", output_file)


if __name__ == "__main__":
    run_benchmark()
