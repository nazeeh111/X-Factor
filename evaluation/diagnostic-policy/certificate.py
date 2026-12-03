from functools import cache
from itertools import permutations, product
from math import inf


WEIGHTS = (8, 7, 13, 3, 13, 14, 8)
LABELS = ('B', 'B', 'C', 'A', 'C', 'B', 'C')
OUTCOMES = ('00100', '01101', '11111', '11011', '00000', '11101', '01000')
COSTS = (1, 2, 2, 3, 4)
STATES = tuple(range(len(WEIGHTS)))
TESTS = tuple(range(len(COSTS)))


def first_test_cost(states, budget, test):
    cost = COSTS[test]
    if cost > budget:
        return inf
    zero = tuple(s for s in states if OUTCOMES[s][test] == '0')
    one = tuple(s for s in states if OUTCOMES[s][test] == '1')
    if not zero or not one:
        return inf
    return (cost * sum(WEIGHTS[s] for s in states)
            + optimum(zero, budget - cost) + optimum(one, budget - cost))


@cache
def optimum(states, budget):
    if len({LABELS[s] for s in states}) == 1:
        return 0
    return min(first_test_cost(states, budget, t) for t in TESTS)


@cache
def attainable(states, unused):
    """All (maximum path cost, weighted cost) pairs, including constant tests."""
    if len({LABELS[s] for s in states}) == 1:
        return {(0, 0)}
    pairs = set()
    for test in unused:
        future = tuple(t for t in unused if t != test)
        groups = {}
        for state in states:
            groups.setdefault(OUTCOMES[state][test], []).append(state)
        child_pairs = [attainable(tuple(group), future) for group in groups.values()]
        payment = COSTS[test] * sum(WEIGHTS[s] for s in states)
        for choice in product(*child_pairs):
            worst = COSTS[test] + max(path for path, _ in choice)
            total = payment + sum(value for _, value in choice)
            pairs.add((worst, total))
    return pairs


def score_tree(tree):
    path_costs = []
    for state in STATES:
        current, spent, used = tree, 0, set()
        while isinstance(current, tuple):
            number, zero, one = current
            test = number - 1
            assert test not in used
            used.add(test)
            spent += COSTS[test]
            current = zero if OUTCOMES[state][test] == '0' else one
        assert current == LABELS[state]
        path_costs.append(spent)
    return summarize(path_costs)


def summarize(path_costs):
    return sum(w * n for w, n in zip(WEIGHTS, path_costs)), max(path_costs)


def score_order(order):
    path_costs = []
    for state in STATES:
        remaining, spent = STATES, 0
        for test in order:
            if len({LABELS[s] for s in remaining}) == 1:
                break
            spent += COSTS[test]
            remaining = tuple(s for s in remaining
                              if OUTCOMES[s][test] == OUTCOMES[state][test])
        assert {LABELS[s] for s in remaining} == {LABELS[state]}
        path_costs.append(spent)
    return summarize(path_costs)


def main():
    full_budget = sum(COSTS)
    all_pairs = attainable(STATES, TESTS)
    for budget in range(full_budget + 1):
        assert optimum(STATES, budget) == min(
            (total for worst, total in all_pairs if worst <= budget), default=inf
        )
    for budget in (5, full_budget):
        print(budget, [first_test_cost(STATES, budget, t) for t in TESTS])
    capped = (3, (1, 'C', 'A'), (4, 'B', 'C'))
    uncapped = (1, (3, 'C', 'B'), (4, 'B', (3, 'A', 'C')))
    assert score_tree(capped) == (optimum(STATES, 5), 5) == (282, 5)
    assert score_tree(uncapped) == (optimum(STATES, full_budget), 6) == (260, 6)
    feasible_orders = {}
    for order in permutations(TESTS):
        total, worst = score_order(order)
        if worst <= 5:
            feasible_orders[tuple(t + 1 for t in order)] = (total, worst)
    assert len(feasible_orders) == 12
    assert {order[:2] for order in feasible_orders} == {(3, 4), (4, 3)}
    assert set(feasible_orders.values()) == {(330, 5)}
    print('Capped weighted total and maximum:', score_tree(capped))
    print('Uncapped weighted total and maximum:', score_tree(uncapped))
    print('Feasible fixed orders:', len(feasible_orders), 'score:', min(feasible_orders.values()))


if __name__ == '__main__':
    main()
