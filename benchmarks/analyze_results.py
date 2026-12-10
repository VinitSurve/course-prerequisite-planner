
import csv
import statistics

from pathlib import Path
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

INITIAL_CSV = RESULTS / "benchmark_results.csv"
WORKLOAD_CSV = RESULTS / "workload_results.csv"

COMBINED_CSV = RESULTS / "combined_results.csv"
SUMMARY_CSV = RESULTS / "comparison_summary.csv"


def read_csv(path):
    with path.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


def load_experiments():

    records = []

    for row in read_csv(INITIAL_CSV):

        row["workload"] = "sparse_random"

        records.append(row)

    for row in read_csv(WORKLOAD_CSV):

        records.append(row)

    for row in records:

        for field in (
            "vertices",
            "edges",
            "median_time_ms",
            "peak_memory_kb",
            "vertex_operations",
            "edge_operations",
        ):
            row[field] = float(row[field])

        row["correct"] = (
            str(row["correct"]).lower() == "true"
        )

    return records


def save_combined_csv(records):

    fields = [
        "workload",
        "algorithm",
        "vertices",
        "edges",
        "median_time_ms",
        "peak_memory_kb",
        "vertex_operations",
        "edge_operations",
        "correct",
    ]

    with COMBINED_CSV.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)


def calculate_summary(records):

    grouped = {}

    for row in records:

        key = (
            row["workload"],
            int(row["vertices"])
        )

        grouped.setdefault(key, {})

        grouped[key][row["algorithm"]] = row

    summaries = []

    for (workload, vertices), algorithms in grouped.items():

        if "Kahn" not in algorithms or "DFS" not in algorithms:
            continue

        kahn = algorithms["Kahn"]
        dfs = algorithms["DFS"]

        summaries.append({
            "workload": workload,
            "vertices": vertices,
            "edges": int(kahn["edges"]),
            "kahn_time_ms": kahn["median_time_ms"],
            "dfs_time_ms": dfs["median_time_ms"],
            "speedup": (
                dfs["median_time_ms"]
                / kahn["median_time_ms"]
                if kahn["median_time_ms"] else 0
            ),
            "kahn_memory_kb": kahn["peak_memory_kb"],
            "dfs_memory_kb": dfs["peak_memory_kb"],
            "kahn_correct": kahn["correct"],
            "dfs_correct": dfs["correct"],
        })

    return summaries


def save_summary(summaries):

    if not summaries:
        raise RuntimeError("No comparable algorithm results found.")

    with SUMMARY_CSV.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=summaries[0].keys()
        )

        writer.writeheader()
        writer.writerows(summaries)


def plot_runtime(summaries):

    workloads = sorted({
        row["workload"]
        for row in summaries
    })

    fig, ax = plt.subplots(figsize=(11, 6))

    for workload in workloads:

        rows = sorted(
            [
                row for row in summaries
                if row["workload"] == workload
            ],
            key=lambda row: row["vertices"]
        )

        if not rows:
            continue

        sizes = [row["vertices"] for row in rows]

        ax.plot(
            sizes,
            [row["kahn_time_ms"] for row in rows],
            marker="o",
            label=f"Kahn - {workload}"
        )

        ax.plot(
            sizes,
            [row["dfs_time_ms"] for row in rows],
            marker="x",
            linestyle="--",
            label=f"DFS - {workload}"
        )

    ax.set_title("Kahn vs DFS: Runtime Comparison")
    ax.set_xlabel("Number of vertices")
    ax.set_ylabel("Median execution time (ms)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(True)
    ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig(
        RESULTS / "runtime_comparison.png",
        dpi=200
    )

    plt.close(fig)


def plot_memory(summaries):

    workloads = sorted({
        row["workload"]
        for row in summaries
    })

    fig, ax = plt.subplots(figsize=(11, 6))

    for workload in workloads:

        rows = sorted(
            [
                row for row in summaries
                if row["workload"] == workload
            ],
            key=lambda row: row["vertices"]
        )

        if not rows:
            continue

        sizes = [row["vertices"] for row in rows]

        ax.plot(
            sizes,
            [row["kahn_memory_kb"] for row in rows],
            marker="o",
            label=f"Kahn - {workload}"
        )

        ax.plot(
            sizes,
            [row["dfs_memory_kb"] for row in rows],
            marker="x",
            linestyle="--",
            label=f"DFS - {workload}"
        )

    ax.set_title("Kahn vs DFS: Peak Python Allocation")
    ax.set_xlabel("Number of vertices")
    ax.set_ylabel("Peak memory (KB)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(True)
    ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig(
        RESULTS / "memory_comparison.png",
        dpi=200
    )

    plt.close(fig)


def plot_speedup(summaries):

    workloads = sorted({
        row["workload"]
        for row in summaries
    })

    fig, ax = plt.subplots(figsize=(10, 6))

    for workload in workloads:

        rows = sorted(
            [
                row for row in summaries
                if row["workload"] == workload
            ],
            key=lambda row: row["vertices"]
        )

        if not rows:
            continue

        ax.plot(
            [row["vertices"] for row in rows],
            [row["speedup"] for row in rows],
            marker="o",
            label=workload
        )

    ax.axhline(
        y=1,
        linestyle="--",
        label="Equal runtime"
    )

    ax.set_title("Kahn Speedup Relative to DFS")
    ax.set_xlabel("Number of vertices")
    ax.set_ylabel("DFS time / Kahn time")
    ax.set_xscale("log")
    ax.grid(True)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        RESULTS / "speedup_comparison.png",
        dpi=200
    )

    plt.close(fig)


def main():

    records = load_experiments()

    if not records:
        raise RuntimeError("No benchmark records found.")

    if not all(row["correct"] for row in records):
        raise RuntimeError(
            "At least one benchmark result failed correctness."
        )

    save_combined_csv(records)

    summaries = calculate_summary(records)

    save_summary(summaries)

    plot_runtime(summaries)
    plot_memory(summaries)
    plot_speedup(summaries)

    print("\n========== ANALYSIS COMPLETE ==========")

    print("Raw records:", len(records))
    print("Paired comparisons:", len(summaries))

    print("\nGenerated files:")

    for path in [
        COMBINED_CSV,
        SUMMARY_CSV,
        RESULTS / "runtime_comparison.png",
        RESULTS / "memory_comparison.png",
        RESULTS / "speedup_comparison.png",
    ]:
        print(path)


if __name__ == "__main__":
    main()
