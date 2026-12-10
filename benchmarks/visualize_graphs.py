import math
import matplotlib.pyplot as plt

from pathlib import Path

from benchmarks.graph_generators import (
    generate_chain,
    generate_wide,
    generate_layered,
    generate_cyclic,
)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results"

OUTPUT.mkdir(exist_ok=True)


def draw_graph(courses, prerequisites, title, filename):

    count = len(courses)

    positions = {}

    for index, course in enumerate(courses):

        angle = 2 * math.pi * index / count

        positions[course] = (
            math.cos(angle),
            math.sin(angle)
        )

    fig, ax = plt.subplots(figsize=(10, 8))

    for u, v in prerequisites:

        x1, y1 = positions[u]
        x2, y2 = positions[v]

        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops={
                "arrowstyle": "->",
                "connectionstyle": "arc3,rad=0.08",
                "shrinkA": 20,
                "shrinkB": 20,
            }
        )

    for course, (x, y) in positions.items():

        ax.scatter(x, y, s=1000)

        ax.text(
            x,
            y,
            course,
            ha="center",
            va="center",
            fontsize=8
        )

    ax.set_title(title)
    ax.set_aspect("equal")
    ax.set_axis_off()

    plt.tight_layout()

    plt.savefig(
        OUTPUT / filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved:", OUTPUT / filename)



def main():
    graphs = [
        (*generate_chain(8), "Chain Graph (8 Courses)", "chain_graph.png"),
        (*generate_wide(8), "Wide Graph (8 Courses)", "wide_graph.png"),
        (*generate_layered(12), "Layered DAG (12 Courses)", "layered_graph.png"),
        (*generate_cyclic(8), "Cyclic Graph (8 Courses)", "cyclic_graph.png"),
    ]

    for courses, prerequisites, title, filename in graphs:
        draw_graph(courses, prerequisites, title, filename)


if __name__ == "__main__":
    main()
