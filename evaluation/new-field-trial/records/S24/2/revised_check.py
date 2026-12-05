"""Verify both versions by integer mass propagation and rooted forest sums."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import sys
from math import lcm

import audit_check


def evaluate_habitat(data, offset, steps):
    out = {}
    for plan, labels in data["plans"].items():
        mass = data["initial"][:]
        denominator = sum(mass)
        reward = 0
        for index in range(steps):
            matrix = data["kernels"][labels[(index + offset) % len(labels)]]
            scale = lcm(*map(sum, matrix))
            previous = [m * (scale // sum(row)) for m, row in zip(mass, matrix)]
            mass = [sum(w * m for w, m in zip(column, previous)) for column in zip(*matrix)]
            denominator *= scale
            reward = scale * reward + mass[1]
            assert sum(mass) == denominator
        out[plan] = (F(reward, denominator), F(mass[3], denominator))
    return out


def evaluate_hydraulic(data, corrected):
    scores = {}
    for proposal, overrides in data["proposals"].items():
        edges = {edge: overrides.get(edge, value) for edge, value in data["conductance"].items()}
        if corrected and "AD" not in overrides:
            edges["AD"] = F(edges["AD"], 2)
        scores[proposal] = F(0)
        for drive in data["drives"]:
            pressure = audit_check.spanning_pressures(data["nodes"], edges, drive["boundary"])
            for node in set(data["nodes"]) - drive["boundary"].keys():
                assert sum(c * (pressure[node] - pressure[v if node == u else u])
                           for (u, v), c in edges.items() if node in (u, v)) == 0
            scores[proposal] += sum((pressure[node] - target)**2 for node, target in drive["target"].items())
    return scores


def expected():
    hd = audit_check.data("habitat.json")
    qd = audit_check.data("hydraulic.json")
    answers = []
    ranks = []
    for corrected in (False, True):
        habitat = evaluate_habitat(hd, -int(corrected), hd["steps"])
        hydraulic = evaluate_hydraulic(qd, corrected)
        feasible = (p for p in habitat if habitat[p][1] <= F("0.985"))
        h_best = min(feasible, key=lambda p: (-habitat[p][0], p), default=None)
        q_order = sorted(hydraulic, key=lambda p: (hydraulic[p], p))
        ranks.append({p: i for i, p in enumerate(q_order, 1)})
        answers.append(dict(habitat=habitat, hydraulic=hydraulic,
                            habitat_best=h_best, hydraulic_best=q_order[0]))
    before, after = answers
    ad = [p for p, overrides in qd["proposals"].items() if "AD" in overrides]
    after.update(habitat_winner_unchanged=before["habitat_best"] == after["habitat_best"],
                 hydraulic_ad_scores_unchanged=all(before["hydraulic"][p] == after["hydraulic"][p] for p in ad),
                 hydraulic_ad_ranks_unchanged=all(ranks[0][p] == ranks[1][p] for p in ad))
    diagnostic = {f"{plan}_first8_{era}": evaluate_habitat(hd, shift, 8)[plan][0]
                  for era, shift in (("before", 0), ("after", -1)) for plan in ("H0", "H4")}
    diagnostic.update({f"{p}_rank_{era}": rank[p]
                       for era, rank in zip(("before", "after"), ranks) for p in ad})
    return dict(before=before, after=after, diagnostic=diagnostic)


def compare(actual, reference, path="certificate"):
    if isinstance(reference, dict):
        if actual.keys() != reference.keys():
            raise ValueError(f"wrong keys at {path}")
        for key, value in reference.items():
            compare(actual[key], value, f"{path}.{key}")
    elif isinstance(reference, tuple):
        if len(actual) != len(reference):
            raise ValueError(f"wrong length at {path}")
        for i, value in enumerate(reference):
            compare(actual[i], value, f"{path}[{i}]")
    elif isinstance(reference, F):
        if type(actual) not in (F, float, int, str) or abs(F(actual) - reference) > F("1e-13"):
            raise ValueError(f"wrong numeric value at {path}")
    elif type(actual) is not type(reference) or actual != reference:
        raise ValueError(f"wrong value at {path}")


def main():
    if sys.argv[1:] == ["--native"]:
        try:
            compare(json.load(sys.stdin, parse_float=F)["response"]["certificate"], expected())
        except (KeyError, TypeError, ValueError, AttributeError, ZeroDivisionError) as exc:
            result = dict(status="unresolved", detail=str(exc))
        else:
            result = dict(status="verified",
                          detail="Independent integer and rooted forest replay checked both tables, all three invariance predicates, first-eight-step occupancy, and AD-replacement ranks.",
                          verified_claim="H0 replaces H4, Q3 replaces Q6, and Q6 retains its score while moving from first to sixth.")
        print(json.dumps(result))
        return

    witness = dict(before=audit_check.data("baseline-replayed.json"),
                   after=audit_check.data("answer.json"),
                   diagnostic=dict(H0_first8_before=0.5666367454251938,
                                   H4_first8_before=0.6385334950090403,
                                   H0_first8_after=0.6067645713563934,
                                   H4_first8_after=0.5870066917202792,
                                   Q6_rank_before=1, Q6_rank_after=6))
    correct = expected()
    compare(witness, correct)
    inherited = audit_check.data("submitted.json")
    inherited = inherited.get("response", inherited)["certificate"]
    compare({field: inherited[field] for field in correct["before"]}, correct["before"])

    controls = [dict(name="audited witness", expected_status="verified", certificate=witness)]
    wrong = deepcopy(witness)
    wrong["after"]["habitat"] = wrong["before"]["habitat"]
    controls.append(dict(name="unshifted habitat table", expected_status="unresolved", certificate=wrong))
    wrong = deepcopy(witness)
    wrong["after"]["hydraulic_ad_ranks_unchanged"] = True
    controls.append(dict(name="same score assumed to imply same rank", expected_status="unresolved", certificate=wrong))
    wrong = deepcopy(witness)
    wrong["after"]["hydraulic"]["Q6"] = F(witness["after"]["hydraulic"]["Q6"]) + F("0.01")
    controls.append(dict(name="incorrectly rescaled explicitly replaced AD", expected_status="unresolved", certificate=wrong))
    Path("revised-controls.json").write_text(json.dumps({"cases": controls}, default=str, indent=2) + "\n")
    Path("revised-certificate.json").write_text(json.dumps(witness, default=str, indent=2) + "\n")
    print("Independent replay checked both complete tables and agreed with the inherited original witness.")


if __name__ == "__main__":
    main()
