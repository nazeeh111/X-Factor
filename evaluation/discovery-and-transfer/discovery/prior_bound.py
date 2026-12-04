"""Arithmetic consequence of Orland et al. (2026), Appendix D.1, for the binary 9-cube."""
from math import comb


def upper_edges():
    # Exact maxima for induced linear forests with 1..16 components in a 7-cube.
    values = [50, 50, 50, 52, 51, 50, 49] + [48] * 9
    # A forest with c components has e+c vertices. Huang bounds that number by 64.
    cap = max([0] + [3*e+c for c, e in enumerate(values, 1)]
              + [3*(64-c)+c for c in range(17, 65)])
    direction_pairs = comb(9, 2)
    vertex_faces, edge_faces = direction_pairs, comb(8, 2)
    # Dense local forests with at least 57 vertices have at most 48 edges.
    dense_cap = max(e for c in range(1, 65) for e in range(65-c)
                    if e+c >= 57 and (c>16 or e <= values[c-1]))
    for length in range(255, -1, -1):
        minimum_local_vertices = length+1 - 3*64
        if minimum_local_vertices >= 57 and edge_faces*length > 4*direction_pairs*dense_cap:
            continue
        # In each group of four parallel faces, the sum is 3L+1 minus twice
        # the number of path edges in the two fixed directions.
        parallel_cap = 4*cap - ((4*cap - (3*length+1)) % 2)
        total = 2*edge_faces*length + vertex_faces*(length+1)
        if total <= direction_pairs*parallel_cap:
            return length
    raise AssertionError("zero edges must be admissible")


if __name__ == "__main__":
    bound = upper_edges()
    assert bound == 247
    print(f"Published face data imply at most {bound} edges. This is a post-trial derivation.")
