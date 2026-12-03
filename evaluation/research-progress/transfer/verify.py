"""Exact feasibility and certificate checks for the telemetry placement benchmark."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path


def _read_witness(instance, witness, devices):
    if not isinstance(witness, dict) or set(witness) != {"devices"}:
        return None
    names = witness["devices"]
    if not isinstance(names, list) or not all(isinstance(name, str) and name in devices for name in names):
        return None
    if len(set(names)) != len(names):
        return None

    selected = [devices[name] for name in names]
    counts = Counter(device["bay"] for device in selected)
    families = defaultdict(set)
    for device in selected:
        families[device["bay"]].add(device["family"])
    if any(
        counts[bay] != instance["choose_per_bay"]
        or len(families[bay]) < instance["minimum_families_per_bay"]
        for bay in instance["bays"]
    ):
        return None
    if sum(device["cost"] for device in selected) > instance["cost_limit"]:
        return None
    if sum(device["fast"] for device in selected) > instance["fast_limit"]:
        return None
    installed = set(names)
    if any(left in installed and right in installed for left, right in instance["conflicts"]):
        return None
    return selected


def _score(instance, selected):
    return min(
        sum(device["margins"][index] for device in selected if device["bay"] != bay)
        for index in range(len(instance["pairs"]))
        for bay in instance["bays"]
    )


def _read_bound(instance, bound, devices):
    if not isinstance(bound, dict) or bound.get("kind") != "scenario-mixture-v1":
        return None
    if set(bound) - {"kind", "terms", "cross_conflict_penalties"}:
        return None
    terms = bound.get("terms")
    penalties = bound.get("cross_conflict_penalties", [])
    if not isinstance(terms, list) or not terms or not isinstance(penalties, list):
        return None

    pairs = {name: index for index, name in enumerate(instance["pairs"])}
    bays = set(instance["bays"])
    scenario_weights = {}
    for term in terms:
        if not isinstance(term, dict) or set(term) != {"pair", "failed_bay", "weight"}:
            return None
        pair, bay, weight = term["pair"], term["failed_bay"], term["weight"]
        if not isinstance(pair, str) or pair not in pairs or not isinstance(bay, str) or bay not in bays:
            return None
        if type(weight) is not int or weight <= 0:
            return None
        scenario = (pairs[pair], bay)
        if scenario in scenario_weights:
            return None
        scenario_weights[scenario] = weight

    conflicts = {tuple(sorted(edge)) for edge in instance["conflicts"]}
    conflict_penalties = {}
    for penalty in penalties:
        if not isinstance(penalty, dict) or set(penalty) != {"devices", "weight"}:
            return None
        endpoints, weight = penalty["devices"], penalty["weight"]
        if not isinstance(endpoints, list) or len(endpoints) != 2 or not all(isinstance(name, str) for name in endpoints):
            return None
        edge = tuple(sorted(endpoints))
        if edge not in conflicts or edge in conflict_penalties:
            return None
        left, right = edge
        if devices[left]["bay"] == devices[right]["bay"] or type(weight) is not int or weight <= 0:
            return None
        conflict_penalties[edge] = weight

    return scenario_weights, conflict_penalties


def _upper_bound(instance, devices, scenarios, penalties):
    coefficient = {
        name: sum(weight * device["margins"][pair] for (pair, failed), weight in scenarios.items() if device["bay"] != failed)
        for name, device in devices.items()
    }
    for (left, right), weight in penalties.items():
        coefficient[left] -= weight
        coefficient[right] -= weight
    prohibited = {frozenset(edge) for edge in instance["conflicts"]}
    options = defaultdict(list)
    for device in devices.values():
        options[device["bay"]].append(device)

    cost_limit = instance["cost_limit"]
    fast_limit = instance["fast_limit"]
    states = {(0, 0): 0}
    for bay in instance["bays"]:
        local = {}
        for group in combinations(options[bay], instance["choose_per_bay"]):
            if len({device["family"] for device in group}) < instance["minimum_families_per_bay"]:
                continue
            names = [device["id"] for device in group]
            if any(frozenset(edge) in prohibited for edge in combinations(names, 2)):
                continue
            resources = (
                sum(device["cost"] for device in group),
                sum(device["fast"] for device in group),
            )
            value = sum(coefficient[name] for name in names)
            if resources not in local or value > local[resources]:
                local[resources] = value
        next_states = {}
        for (prior_cost, prior_fast), prior_score in states.items():
            for (local_cost, local_fast), local_score in local.items():
                key = (prior_cost + local_cost, prior_fast + local_fast)
                if key[0] <= cost_limit and key[1] <= fast_limit:
                    value = prior_score + local_score
                    if key not in next_states or value > next_states[key]:
                        next_states[key] = value
        states = next_states
    return (max(states.values()) + sum(penalties.values())) // sum(scenarios.values())


def assess(instance_dict, witness_dict, bound_dict=None):
    """Return verified bounds for the pinned instance and submitted documents."""
    instance = instance_dict
    devices = {device["id"]: device for device in instance["devices"]}
    selected = _read_witness(instance, witness_dict, devices)
    report = {"admissible": selected is not None, "lower_bound": None}
    if selected is None:
        return report
    report["lower_bound"] = _score(instance, selected)
    if bound_dict is not None:
        parsed = _read_bound(instance, bound_dict, devices)
        report["bound_admissible"] = parsed is not None
        if parsed is not None:
            upper = _upper_bound(instance, devices, *parsed)
            report["upper_bound"] = upper
            report["optimality_certified"] = report["lower_bound"] == upper
    return report


def _load(path):
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance")
    parser.add_argument("witness")
    parser.add_argument("bound", nargs="?")
    args = parser.parse_args()
    report = assess(_load(args.instance), _load(args.witness), _load(args.bound) if args.bound else None)
    print(json.dumps(report, sort_keys=True))
    return 0 if report["admissible"] and report.get("bound_admissible", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
