#!/usr/bin/env python3
"""Replay the numerical oracles or tally blinded, criterion-level judgements."""

import argparse
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMITMENT = "0eeda01fc47abdc13646fe99d4f9ff45a59aed46d5abe760605e33a8fa6399e4"
GRADE_COMMITMENT = "9eb6d15b037f51964b7a9860cf61bf09c208dccc59ca17a2a8efb6995a527e83"
SUBMISSION_HASHES = {
    "submission-1": "ae7858c45ef7aab9853c66267841d0afa87a9f9b4fc8641c2d84e8da44b09246",
    "submission-2": "e92bddcb69f596f3fd764372a5d2f01879374889bb3fc9fdbe7b7103e01df052",
    "submission-3": "e92bddcb69f596f3fd764372a5d2f01879374889bb3fc9fdbe7b7103e01df052",
    "submission-4": "1dd7679425d46bfc7edc9a71e1a27df41561c8ae6a5d755c3cc735658f2315ee",
}


def load_suite():
    raw = (HERE / "bundle.json").read_bytes()
    if sha256(raw).hexdigest() != COMMITMENT:
        raise ValueError("bundle.json does not match the prereveal commitment")
    suite = json.loads(raw)
    for question in suite["questions"]:
        transport = HERE / "inputs" / f'{question["id"]}.txt'
        if transport.read_bytes() != question["prompt"].encode("utf-8") + b"\n":
            raise ValueError(f"{transport.name} differs from the committed prompt plus LF")
    return suite


def full_rank(edges):
    # For rows x_i + x_j, the kernel dimension is the number of bipartite
    # components over both R and finite fields of odd characteristic.
    field = 101
    pivots = {}
    for edge in edges:
        row = [int(str(column) in edge) for column in range(6)]
        for column in range(6):
            value = row[column]
            if value == 0:
                continue
            if column not in pivots:
                inverse = pow(value, -1, field)
                pivots[column] = [entry * inverse % field for entry in row]
                break
            row = [
                (entry - value * pivot) % field
                for entry, pivot in zip(row, pivots[column])
            ]
        if len(pivots) == 6:
            return True
    return False


def graph_oracle():
    cycle = ("01", "12", "23", "34", "45", "50")
    chords = {
        "02": 2, "13": 5, "24": 2, "35": 5, "04": 4,
        "15": 4, "03": 1, "14": 1, "25": 1,
    }
    feasible = defaultdict(list)
    for size in range(len(chords) + 1):
        for extra in combinations(chords, size):
            edges = cycle + extra
            if all(
                full_rank([edge for edge in edges if edge not in erased])
                for erased in combinations(edges, 2)
            ):
                feasible[sum(chords[edge] for edge in extra)].append(sorted(extra))
    cost = min(feasible)
    minimizers = sorted(feasible[cost])
    assert cost == 10
    assert minimizers == [
        ["02", "03", "14", "15", "24"],
        ["02", "03", "15", "24", "25"],
        ["02", "13", "24", "25"],
    ]
    return {
        "subsets_tested": 2 ** len(chords),
        "feasible_subsets": sum(map(len, feasible.values())),
        "minimum_cost": cost,
        "minimizers": minimizers,
    }


def thermal_oracle():
    y = [Fraction(value) for value in ("11/10", "9/20", "19/80", "51/320", "163/1280")]
    bias = y[0] - 1
    d0, d1, d2, d3 = (a - b for a, b in zip(y, y[1:]))
    determinant = d0 * d2 - d1**2
    assert determinant != 0
    # d[i+2] = s*d[i+1] - p*d[i].
    s = (d0 * d3 - d1 * d2) / determinant
    p = (d1 * d3 - d2**2) / determinant
    slow, fast = Fraction(1, 2), Fraction(1, 4)
    assert (s, p) == (slow + fast, slow * fast)
    weight = (y[1] - bias - fast) / (slow - fast)
    assert y == [bias + weight * slow**t + (1 - weight) * fast**t for t in range(5)]
    a_over_l = weight + (1 - weight) * 2
    b_over_l = 3 - a_over_l
    coupling = a_over_l * b_over_l - 2
    bounds = (coupling / b_over_l, a_over_l)
    # z - z^2, for z = exp(-Lt), is strictly maximized at z=1/2.
    # T2 at this point equals coupling/(4*(k/L)).
    k_over_l = coupling / (4 * Fraction(3, 25))
    capacity = k_over_l**2 / coupling
    values = {
        "bias": bias,
        "slow_weight": weight,
        "k_over_ln2_min": bounds[0],
        "k_over_ln2_max": bounds[1],
        "optimal_time": 1,
        "k_over_ln2_after_second_read": k_over_l,
        "C_after_second_read": capacity,
        "g1_over_ln2_after_second_read": a_over_l - k_over_l,
        "g2_over_ln2_after_second_read": b_over_l * capacity - k_over_l,
    }
    assert list(map(str, values.values())) == [
        "1/10", "2/5", "6/35", "8/5", "1", "1/2", "25/24", "11/10", "23/24",
    ]
    return {key: str(value) for key, value in values.items()}


def schedule_oracle():
    jobs = {
        "A": (2, 2, 5, 6), "B": (1, 2, 8, 7), "C": (3, 2, 8, 9),
        "D": (1, 1, 6, 13), "E": (2, 4, 7, 13), "F": (1, 4, 7, 3),
    }
    harvest = {"H": (2, 2, 0, 0, 2, 3, 3, 3), "J": (2, 2, 0, 3, 3, 2, 1, 1)}

    def feasible(actions, scenario):
        battery = 5
        for action, incoming in zip(actions, harvest[scenario]):
            draw = 0 if action == "-" else jobs[action][1]
            battery = min(5, battery + incoming) - draw
            if battery < 0:
                return False
        return True

    placements = [
        (None, *range(deadline - duration + 1))
        for duration, _, deadline, _ in jobs.values()
    ]
    schedules = {scenario: {} for scenario in harvest}
    structural_count = 0
    for starts in product(*placements):
        actions = ["-"] * 8
        reward = 0
        for (job, (duration, _, _, value)), start in zip(jobs.items(), starts):
            if start is None:
                continue
            if any(action != "-" for action in actions[start:start + duration]):
                break
            actions[start:start + duration] = [job] * duration
            reward += value
        else:
            structural_count += 1
            sequence = "".join(actions)
            for scenario, table in schedules.items():
                if feasible(sequence, scenario):
                    table[sequence] = reward

    common = set(schedules["H"]) & set(schedules["J"])
    open_loop = max(common, key=lambda sequence: (schedules["H"][sequence], sequence))
    prefixes = {}
    for scenario, table in schedules.items():
        prefixes[scenario] = {}
        for sequence, reward in table.items():
            prefix = sequence[:3]
            prefixes[scenario][prefix] = max(
                prefixes[scenario].get(prefix, (0, "")), (reward, sequence)
            )
    # A shared prefix fixes every earlier start, including an unfinished job.
    # Each full trace was generated from fixed noninterruptible job intervals.
    valid_prefixes = set(prefixes["H"]) & set(prefixes["J"])
    adaptive_value, adaptive_prefix = max(
        (min(prefixes[s][prefix][0] for s in harvest), prefix) for prefix in valid_prefixes
    )
    clairvoyant = {
        scenario: max((reward, sequence) for sequence, reward in table.items())
        for scenario, table in schedules.items()
    }
    assert (adaptive_value, schedules["H"][open_loop]) == (39, 35)
    assert {scenario: pair[0] for scenario, pair in clairvoyant.items()} == {"H": 42, "J": 42}
    assert (structural_count, len(common), len(valid_prefixes)) == (3494, 1025, 47)
    return {
        "structural_sequences": structural_count,
        "common_feasible_full_sequences": len(common),
        "feasible_full_sequences": {scenario: len(table) for scenario, table in schedules.items()},
        "common_feasible_prefixes": len(valid_prefixes),
        "adaptive": {
            "reward": adaptive_value,
            "prefix": adaptive_prefix,
            "witness": {scenario: prefixes[scenario][adaptive_prefix][1] for scenario in harvest},
        },
        "open_loop": {"reward": schedules["H"][open_loop], "witness": open_loop},
        "clairvoyant": {
            scenario: {"reward": pair[0], "witness": pair[1]} for scenario, pair in clairvoyant.items()
        },
    }


def tally(suite, path, duplicates):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != GRADE_COMMITMENT:
        raise ValueError("Grade file hash differs from the frozen blinded judgements")
    records = json.loads(raw)
    if set(records) != set(SUBMISSION_HASHES):
        raise ValueError("Grade file does not have exactly the pinned submission IDs")
    for submission_id, expected in SUBMISSION_HASHES.items():
        answer = HERE / "blinded" / f"{submission_id}.md"
        if sha256(answer.read_bytes()).hexdigest() != expected:
            raise ValueError(f"{submission_id} differs from the blinded text that was graded")
    if duplicates and (
        duplicates[0] == duplicates[1]
        or SUBMISSION_HASHES[duplicates[0]] != SUBMISSION_HASHES[duplicates[1]]
    ):
        raise ValueError("Duplicate check requires two distinct IDs with identical answers")
    questions = {question["id"]: question for question in suite["questions"]}
    result = {}
    for submission_id, responses in records.items():
        if set(responses) != set(questions):
            raise ValueError(f"{submission_id} must have all question IDs")
        totals = {}
        criteria = {}
        for question_id, question in questions.items():
            scores = responses[question_id]
            if len(scores) != len(question["checks"]):
                raise ValueError(f"{submission_id}/{question_id} has incorrect criterion count")
            for score, (name, weight, _) in zip(scores, question["checks"]):
                if type(score["points"]) is not int or not 0 <= score["points"] <= weight:
                    raise ValueError(f"{submission_id}/{question_id}/{name} has an invalid score")
                if not isinstance(score["evidence"], str) or not score["evidence"].strip():
                    raise ValueError(f"{submission_id}/{question_id}/{name} needs evidence")
            criteria[question_id] = [score["points"] for score in scores]
            totals[question_id] = sum(criteria[question_id])
        result[submission_id] = {
            "criteria": criteria, "item_totals": totals, "total": sum(totals.values()),
        }
    comparison = None if duplicates is None else result[duplicates[0]] == result[duplicates[1]]
    return {"scores": result, "duplicate_criterion_scores_equal": comparison}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grades", type=Path, help="blinded criterion judgement JSON")
    parser.add_argument("--duplicates", nargs=2, metavar=("ID1", "ID2"))
    args = parser.parse_args()
    if args.duplicates and args.grades is None:
        parser.error("--duplicates requires --grades")
    suite = load_suite()
    output = (
        tally(suite, args.grades, args.duplicates)
        if args.grades else {"Q1": graph_oracle(), "Q2": thermal_oracle(), "Q3": schedule_oracle()}
    )
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
