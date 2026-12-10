
import unittest

from src.graph import build_graph
from src.kahn import kahn_topological_sort


def is_valid_topological_order(order, prerequisites):
    """Independently verify every prerequisite position."""

    if len(order) != len(set(order)):
        return False

    position = {
        course: index
        for index, course in enumerate(order)
    }

    return all(
        position[prerequisite] < position[dependent]
        for prerequisite, dependent in prerequisites
    )


class TestKahnAlgorithm(unittest.TestCase):

    def run_planner(self, courses, prerequisites):
        adjacency, indegree = build_graph(
            courses,
            prerequisites,
        )

        return kahn_topological_sort(
            adjacency,
            indegree,
        )

    def test_normal_dependency_graph(self):
        courses = ["A", "B", "C", "D"]
        prerequisites = [
            ("A", "B"),
            ("B", "C"),
            ("A", "D"),
        ]

        result = self.run_planner(courses, prerequisites)

        self.assertTrue(result["is_possible"])
        self.assertEqual(len(result["order"]), 4)

        self.assertTrue(
            is_valid_topological_order(
                result["order"],
                prerequisites,
            )
        )

    def test_no_prerequisites(self):
        courses = ["A", "B", "C", "D"]
        prerequisites = []

        result = self.run_planner(courses, prerequisites)

        self.assertTrue(result["is_possible"])
        self.assertEqual(set(result["order"]), set(courses))
        self.assertEqual(len(result["order"]), 4)

    def test_multiple_valid_orders(self):
        courses = ["A", "B", "C"]
        prerequisites = [("A", "C")]

        result = self.run_planner(courses, prerequisites)

        self.assertTrue(result["is_possible"])
        self.assertTrue(
            is_valid_topological_order(
                result["order"],
                prerequisites,
            )
        )

        # A and B can appear in either relative order.
        self.assertEqual(len(result["order"]), 3)

    def test_self_loop(self):
        courses = ["A", "B"]
        prerequisites = [
            ("A", "A"),
            ("A", "B"),
        ]

        result = self.run_planner(courses, prerequisites)

        self.assertFalse(result["is_possible"])
        self.assertEqual(result["order"], [])

    def test_directed_cycle(self):
        courses = ["A", "B", "C"]
        prerequisites = [
            ("A", "B"),
            ("B", "C"),
            ("C", "A"),
        ]

        result = self.run_planner(courses, prerequisites)

        self.assertFalse(result["is_possible"])
        self.assertEqual(result["order"], [])

    def test_long_dependency_chain(self):
        size = 1500

        courses = [f"C{i}" for i in range(size)]

        prerequisites = [
            (f"C{i}", f"C{i + 1}")
            for i in range(size - 1)
        ]

        result = self.run_planner(courses, prerequisites)

        self.assertTrue(result["is_possible"])
        self.assertEqual(len(result["order"]), size)

        self.assertEqual(
            result["order"],
            courses,
        )

        self.assertEqual(
            result["stats"]["edges_examined"],
            size - 1,
        )

    def test_disconnected_graph(self):
        courses = ["A", "B", "C", "D", "E"]
        prerequisites = [
            ("A", "B"),
            ("C", "D"),
        ]

        result = self.run_planner(courses, prerequisites)

        self.assertTrue(result["is_possible"])

        self.assertTrue(
            is_valid_topological_order(
                result["order"],
                prerequisites,
            )
        )

        self.assertEqual(len(result["order"]), 5)

    def test_duplicate_edges(self):
        courses = ["A", "B"]
        prerequisites = [
            ("A", "B"),
            ("A", "B"),
        ]

        adjacency, indegree = build_graph(
            courses,
            prerequisites,
        )

        self.assertEqual(adjacency["A"], ["B"])
        self.assertEqual(indegree["B"], 1)

        result = kahn_topological_sort(adjacency, indegree)

        self.assertTrue(result["is_possible"])
        self.assertEqual(result["stats"]["edges_examined"], 1)

    def test_unknown_course_rejected(self):
        courses = ["A", "B"]
        prerequisites = [("A", "C")]

        with self.assertRaises(ValueError):
            build_graph(courses, prerequisites)

    def test_duplicate_course_rejected(self):
        courses = ["A", "A", "B"]

        with self.assertRaises(ValueError):
            build_graph(courses, [])


if __name__ == "__main__":
    unittest.main()
