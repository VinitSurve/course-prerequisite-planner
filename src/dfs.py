
def dfs_topological_sort(
    adjacency: dict[str, list[str]],
) -> dict:
    """
    Perform topological sorting using iterative DFS.

    States:
        0 = WHITE (unvisited)
        1 = GRAY  (currently being explored)
        2 = BLACK (fully explored)

    Returns the same result structure as Kahn's algorithm.
    """

    WHITE = 0
    GRAY = 1
    BLACK = 2

    state = {
        course: WHITE
        for course in adjacency
    }

    result = []

    stats = {
        "vertices_discovered": 0,
        "vertices_finished": 0,
        "edges_examined": 0,
        "max_stack_size": 0,
    }

    cycle_remaining = []

    for start in adjacency:

        if state[start] != WHITE:
            continue

        # Each stack frame contains:
        # [current course, next neighbour index]
        stack = [[start, 0]]

        state[start] = GRAY
        stats["vertices_discovered"] += 1

        while stack:

            stats["max_stack_size"] = max(
                stats["max_stack_size"],
                len(stack)
            )

            current, next_index = stack[-1]

            neighbours = adjacency[current]

            # All outgoing edges have been explored.
            if next_index == len(neighbours):

                state[current] = BLACK
                result.append(current)

                stats["vertices_finished"] += 1

                stack.pop()
                continue

            neighbour = neighbours[next_index]

            # Advance the current frame before descending.
            stack[-1][1] += 1

            stats["edges_examined"] += 1

            if state[neighbour] == GRAY:

                # Back edge: directed cycle detected.
                cycle_remaining = [
                    course
                    for course, color in state.items()
                    if color == GRAY
                ]

                return {
                    "is_possible": False,
                    "order": [],
                    "message": (
                        "Circular prerequisite dependency detected."
                    ),
                    "cycle_remaining": cycle_remaining,
                    "stats": stats,
                }

            if state[neighbour] == WHITE:

                state[neighbour] = GRAY
                stats["vertices_discovered"] += 1

                stack.append([neighbour, 0])

            # BLACK neighbours are already fully explored.

    # Reverse finishing order to obtain topological ordering.
    result.reverse()

    return {
        "is_possible": True,
        "order": result,
        "message": "Valid course ordering found.",
        "cycle_remaining": [],
        "stats": stats,
    }
