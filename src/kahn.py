
from collections import deque


def kahn_topological_sort(
    adjacency: dict[str, list[str]],
    indegree: dict[str, int],
) -> dict:
    """
    Perform topological sorting using Kahn's algorithm.

    Returns:
        is_possible: Whether a valid ordering exists.
        order: Valid ordering, or empty list if cyclic.
        message: Execution result.
        stats: Operation counters.
    """

    # Work on a copy because the original in-degree
    # dictionary must remain unchanged.
    remaining_indegree = indegree.copy()

    # Initialize queue with all zero in-degree courses.
    queue = deque(
        course
        for course in adjacency
        if remaining_indegree[course] == 0
    )

    result = []

    # Operation counters for experimental analysis.
    stats = {
        "vertices_processed": 0,
        "edges_examined": 0,
        "indegree_decrements": 0,
        "queue_pushes": len(queue),
        "max_queue_size": len(queue),
    }

    while queue:

        # Remove an eligible course.
        current = queue.popleft()

        result.append(current)
        stats["vertices_processed"] += 1

        # Process every dependent course.
        for neighbour in adjacency[current]:

            stats["edges_examined"] += 1

            remaining_indegree[neighbour] -= 1
            stats["indegree_decrements"] += 1

            # Course becomes eligible when all its
            # prerequisites have been processed.
            if remaining_indegree[neighbour] == 0:
                queue.append(neighbour)
                stats["queue_pushes"] += 1

        stats["max_queue_size"] = max(
            stats["max_queue_size"],
            len(queue)
        )

    # A complete ordering must contain every course.
    is_possible = len(result) == len(adjacency)

    if is_possible:
        order = result
        message = "Valid course ordering found."
        cycle_remaining = []
    else:
        order = []
        message = "Circular prerequisite dependency detected."

        cycle_remaining = [
            course
            for course in adjacency
            if remaining_indegree[course] > 0
        ]

    return {
        "is_possible": is_possible,
        "order": order,
        "message": message,
        "cycle_remaining": cycle_remaining,
        "stats": stats,
    }
