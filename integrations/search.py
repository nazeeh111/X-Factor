"""Bounded late-acceptance search for a lower exact cost."""
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
from random import Random
from typing import Generic, TypeVar


Candidate = TypeVar("Candidate")
Cost = int | Fraction


@dataclass(frozen=True)
class SearchResult(Generic[Candidate]):
    candidate: Candidate
    cost: Cost
    evaluations: int


def late_acceptance(
    initial: Candidate,
    move: Callable[[Candidate, Random], Candidate],
    cost: Callable[[Candidate], Cost | None],
    *,
    evaluation_budget: int,
    seed: int,
    history_length: int = 64,
    on_improvement: Callable[[SearchResult[Candidate]], None] | None = None,
) -> SearchResult[Candidate]:
    """Minimize cost. None rejects an infeasible candidate and spends its evaluation.

    move receives a private copy and must return its proposal. cost must be pure.
    The callback receives the initial incumbent and each strict improvement.
    """
    for name, value in (("evaluation_budget", evaluation_budget), ("history_length", history_length)):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be a positive integer")

    def evaluate(candidate):
        value = cost(candidate)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, Fraction))):
            raise TypeError("cost must return an int, Fraction, or None")
        return value

    current = deepcopy(initial)
    current_cost = evaluate(current)
    if current_cost is None:
        raise ValueError("initial candidate must be feasible")
    best = SearchResult(deepcopy(current), current_cost, 1)
    if on_improvement is not None:
        on_improvement(deepcopy(best))

    rng = Random(seed)
    history = [current_cost] * min(history_length, evaluation_budget)
    for attempt in range(evaluation_budget - 1):
        slot = attempt % len(history)
        proposed = move(deepcopy(current), rng)
        proposed_cost = evaluate(proposed)
        if proposed_cost is not None and (proposed_cost <= current_cost or proposed_cost <= history[slot]):
            current, current_cost = proposed, proposed_cost
            if current_cost < best.cost:
                best = SearchResult(deepcopy(current), current_cost, attempt + 2)
                if on_improvement is not None:
                    on_improvement(deepcopy(best))
        history[slot] = current_cost
    return SearchResult(best.candidate, best.cost, evaluation_budget)
