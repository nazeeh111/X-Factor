"""Cross-check the public solver and the independent certificate checker."""
from itertools import permutations
from pathlib import Path
import runpy
import unittest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/plug-in"
GOAL = (EXAMPLE / "objective.txt").read_text()
search = runpy.run_path(str(EXAMPLE / "search.py"))["search"]
verify = runpy.run_path(str(EXAMPLE / "check.py"))["verify"]


def check(edges, certificate):
    return verify({"objective": GOAL, "response": {"certificate": certificate}}, edges)


class IntegerRoutes(unittest.TestCase):
    def test_signed_arcs_unreachable_vertices_and_parallel_costs(self):
        edges = [["S", "T", 1], ["S", "A", 2], ["A", "T", -5], ["A", "T", 4],
                 ["X", "T", -12], ["Y", "Z", -2]]
        for network in (edges, edges[::-1]):
            certificate = search(network)
            self.assertEqual(certificate["route"], ["S", "A", "T"])
            self.assertEqual(certificate["cost"], -3)
            self.assertEqual(set(certificate["labels"]), set("SATXYZ"))
            self.assertEqual(check(network, certificate)["status"], "verified")
            certificate["labels"]["X"] = -50
            with self.assertRaisesRegex(ValueError, "edge bound"):
                check(network, certificate)

    def test_all_four_vertex_topologies_against_simple_paths(self):
        # Potential differences telescope. The remaining costs are nonnegative,
        # so a shortest route, when one exists, can be chosen simple.
        offsets = dict(S=3, A=-8, B=9, T=1)
        arcs = list(permutations(offsets, 2))
        paths = [("S", *via, "T") for n in range(3) for via in permutations("AB", n)]
        for bits in range(1 << len(arcs)):
            weights = {(u, v): i % 4 + offsets[v] - offsets[u]
                       for i, (u, v) in enumerate(arcs) if bits & (1 << i)}
            costs = []
            for path in paths:
                try:
                    costs.append(sum(weights[pair] for pair in zip(path, path[1:])))
                except KeyError:
                    continue
            edges = [(u, v, weight) for (u, v), weight in weights.items()]
            if not costs:
                with self.assertRaisesRegex(ValueError, "No directed route"):
                    search(edges)
                continue
            certificate = search(edges)
            self.assertEqual(certificate["cost"], min(costs), bits)
            self.assertEqual(check(edges, certificate)["status"], "verified", bits)

    def test_exact_costs_and_unavailable_global_bound(self):
        cost = 2**80 + 1
        edges = [["S", "T", cost]]
        certificate = search(edges)
        self.assertEqual(certificate["cost"], cost)
        self.assertEqual(check(edges, certificate)["status"], "verified")
        for weight in (True, 1.0, "1"):
            bad = [["S", "T", weight]]
            with self.assertRaisesRegex(ValueError, "integer cost"):
                search(bad)
            with self.assertRaisesRegex(ValueError, "integer cost"):
                check(bad, search([["S", "T", 1]]))
        # The S–T minimum exists, but the required all-edge certificate cannot.
        with self.assertRaisesRegex(ValueError, "negative cycle"):
            search(edges + [["X", "Y", -3], ["Y", "X", 2]])
