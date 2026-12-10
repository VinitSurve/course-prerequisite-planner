
from graph import build_graph
from kahn import kahn_topological_sort


def main():
    courses = [
        "MATH101",
        "CS101",
        "CS201",
        "CS301",
        "DB101",
        "OS101",
    ]

    prerequisites = [
        ("MATH101", "CS201"),
        ("CS101", "CS201"),
        ("CS201", "CS301"),
        ("CS101", "DB101"),
    ]

    adjacency, indegree = build_graph(
        courses,
        prerequisites,
    )

    print("\n========== UNIVERSITY COURSE PLANNER ==========")

    print("\nAdjacency List:")
    for course, neighbours in adjacency.items():
        print(f"{course} -> {neighbours}")

    print("\nInitial In-Degree:")
    for course, degree in indegree.items():
        print(f"{course}: {degree}")

    result = kahn_topological_sort(
        adjacency,
        indegree,
    )

    print("\n========== RESULT ==========")
    print(result["message"])

    if result["is_possible"]:
        print("\nValid Course Ordering:")
        for position, course in enumerate(
            result["order"], start=1
        ):
            print(f"{position}. {course}")

    else:
        print("\nCourses remaining in cyclic dependency:")
        print(result["cycle_remaining"])

    print("\nOperation Statistics:")
    for key, value in result["stats"].items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
