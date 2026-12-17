"""Independent finite checks for literature-244.md. No input from the Q8 search."""
from itertools import product


def require(condition, message):
    if not condition:
        raise ValueError(message)


def possible_pairs(dense_cap):
    # For two 27-edge directions both endpoints differ on both coordinates.
    # Let x be the population of the 00 cell, equal to that of the 11 cell.
    return [x for x in range(59, 65)
            if 2*x-28 <= 2*dense_cap and 219-2*x <= 2*dense_cap]


def main():
    table = (50, 50, 50, 52, 51, 50, 49) + (48,) * 9
    cap = max(e for c in range(1, 65) for e in range(65-c)
              if e+c >= 57 and (c > len(table) or e <= table[c-1]))
    require(cap == 48 and 16*cap//7 == 109, "Incorrect local premise")
    # Exhaust the endpoint placements and edge totals in any least-used split.
    splits = set()
    for v, t, endpoints in product(range(123,129), range(28), range(3)):
        e, f = 2*v-t-endpoints, 2*(246-v)-t-(2-endpoints)
        if max(e,f) <= 2*109 and e%2 == f%2 == 0:
            splits.add((v,t,endpoints,e//2,f//2))
    require(splits == {(123,27,1,109,109)}, "Another low-direction split is possible")
    low = 9 - (245-9*27)
    require(low == 7, "Too few selected directions")
    require(possible_pairs(cap) == [62], "Pair margins changed")
    require(len(possible_pairs(cap+1)) > 1, "Weaker premise should break the deduction")
    # Each three-coordinate projection has one constant row. Each
    # five-coordinate projection must reach the maximum disagreement sum.
    total = 256-246
    same = 64-62
    diff = total-2*same
    require(total - diff*3//2 == 1 and (diff*3)%2 == 0, "Triples")
    weights = [w for w in range(6) if w*(5-w)*total >= 10*diff]
    require(weights == [2,3] and 10*diff == 6*total, "Five-way extremality")
    # Two rows begin with 00. For three equal triple deficits, each of the
    # other positions must contain that many zeros across these two rows.
    tails = [row for row in product((0,1), repeat=3) if sum(row) in weights]
    for bit in (0,1):
        for first, second in product(tails,repeat=2):
            if all(2-a-b == bit for a,b in zip(first,second)):
                require(first == second == (1,1,1), "Admissible nonconstant tails")
                # The c,d,e projection already contains two all-one rows.
                require(bit == 0, "Contradicts equal triple deficits")
    # Every choice of the five binary deficits forces one such triple.
    require(all(max(s.count(0),s.count(1)) >= 3 for s in product((0,1),repeat=low-2)),
            "Pigeonhole premise")
    print("Published seven-face table implies at most 244 edges. Weaker-cap control passed.")


if __name__ == "__main__":
    main()
