
from collections.abc import Iterable


def build_graph(
    courses: Iterable[str],
    prerequisites: Iterable[tuple[str, str]],
) -> tuple[dict[str, list[str]], dict[str, int]]:
    """
    Build a directed graph using an adjacency list.

    Edge direction:
        prerequisite -> dependent course

    Returns:
        adjacency: Adjacency list of the graph.
        indegree: Number of incoming edges for each course.
    """

    course_list = list(courses)

    # Validate course identifiers.
    if any(not isinstance(course, str) or not course.strip()
           for course in course_list):
        raise ValueError("Course IDs must be non-empty strings.")

    # Course IDs must be unique.
    if len(course_list) != len(set(course_list)):
        raise ValueError("Duplicate course IDs are not allowed.")

    # Initialize every course, including isolated courses.
    adjacency = {course: [] for course in course_list}
    indegree = {course: 0 for course in course_list}

    # Track edges to prevent duplicate prerequisite relationships.
    seen_edges = set()

    for edge in prerequisites:
        try:
            prerequisite, dependent = edge
        except (TypeError, ValueError):
            raise ValueError(
                "Each prerequisite must contain exactly two course IDs."
            ) from None

        if prerequisite not in adjacency:
            raise ValueError(
                f"Unknown prerequisite course: {prerequisite}"
            )

        if dependent not in adjacency:
            raise ValueError(
                f"Unknown dependent course: {dependent}"
            )

        if (prerequisite, dependent) in seen_edges:
            continue

        seen_edges.add((prerequisite, dependent))

        # Create directed edge: prerequisite -> dependent.
        adjacency[prerequisite].append(dependent)

        # Count incoming prerequisite relationships.
        indegree[dependent] += 1

    return adjacency, indegree
