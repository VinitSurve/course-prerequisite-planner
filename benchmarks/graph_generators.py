
import random


def generate_chain(size):
    courses = [f"C{i}" for i in range(size)]

    prerequisites = [
        (f"C{i}", f"C{i + 1}")
        for i in range(size - 1)
    ]

    return courses, prerequisites


def generate_wide(size):
    courses = [f"C{i}" for i in range(size)]

    prerequisites = [
        ("C0", f"C{i}")
        for i in range(1, size)
    ]

    return courses, prerequisites


def generate_layered(size, seed=42):
    rng = random.Random(seed)

    courses = [f"C{i}" for i in range(size)]

    prerequisites = []

    # Divide courses into consecutive layers.
    layer_size = max(1, size // 4)

    for i in range(size):

        source_layer = i // layer_size

        if source_layer >= 3:
            continue

        next_layer_start = (source_layer + 1) * layer_size
        next_layer_end = min(
            next_layer_start + layer_size,
            size
        )

        candidates = list(
            range(next_layer_start, next_layer_end)
        )

        if not candidates:
            continue

        count = min(3, len(candidates))

        for target in rng.sample(candidates, count):
            prerequisites.append(
                (courses[i], courses[target])
            )

    return courses, prerequisites


def generate_cyclic(size):
    if size < 3:
        raise ValueError("Cyclic graph requires at least 3 vertices.")

    courses, prerequisites = generate_chain(size)

    # Close the chain into a directed cycle.
    prerequisites.append(
        (f"C{size - 1}", "C0")
    )

    return courses, prerequisites
