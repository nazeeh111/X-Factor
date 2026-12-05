"""Replay the original models and solve the two recalibration tickets."""
from fractions import Fraction as F
import json
from pathlib import Path

from audit import check_habitat, check_hydraulic
from solve import habitat_trace, read, solve


def save(name, value):
    Path(name).write_text(json.dumps(value, indent=2, default=str) + "\n")


def habitat_order(answer):
    return sorted(answer["habitat"], key=lambda p: (-answer["habitat"][p][0], p))


def hydraulic_ranks(answer):
    scores = answer["hydraulic"]
    return {p: rank for rank, p in enumerate(sorted(scores, key=lambda p: (scores[p], p)), 1)}


def main():
    habitat = read("habitat.json")
    hydraulic = read("hydraulic.json")
    starting, starting_components = solve(habitat, hydraulic)
    assert json.loads(json.dumps(starting, default=str)) == read("phase1_answer.json")
    assert json.loads(json.dumps(starting_components, default=str)) == read(
        "phase1_hydraulic_components.json"
    )
    revised_habitat = habitat | {
        "plans": {p: calendar[-1:] + calendar[:-1] for p, calendar in habitat["plans"].items()}
    }
    revised_hydraulic = hydraulic | {
        "conductance": hydraulic["conductance"] | {"AD": F(hydraulic["conductance"]["AD"], 2)}
    }
    revised, revised_components = solve(revised_habitat, revised_hydraulic)
    starting_ranks, revised_ranks = map(hydraulic_ranks, (starting, revised))
    ad_proposals = [
        p for p, replacements in hydraulic["proposals"].items() if "AD" in replacements
    ]
    revised.update(
        habitat_winner_unchanged=starting["habitat_best"] == revised["habitat_best"],
        hydraulic_ad_scores_unchanged=all(
            starting["hydraulic"][p] == revised["hydraulic"][p] for p in ad_proposals
        ),
        hydraulic_ad_ranks_unchanged=all(
            starting_ranks[p] == revised_ranks[p] for p in ad_proposals
        ),
    )
    save("answer.json", revised)
    save("hydraulic_components.json", revised_components)
    for h, q, result in (
        (habitat, hydraulic, starting),
        (revised_habitat, revised_hydraulic, revised),
    ):
        check_habitat(h, result["habitat"])
        check_hydraulic(q, result["hydraulic"])
    # Independently check the requested one-slot shift by scoring the raw
    # calendars at index (transition - 1) modulo the cycle length.
    shifted = habitat | {
        "plans": {
            p: [c[(step - 1) % len(c)] for step in range(habitat["steps"])]
            for p, c in habitat["plans"].items()
        }
    }
    check_habitat(shifted, revised["habitat"])

    print("Winners", starting["habitat_best"], revised["habitat_best"],
          starting["hydraulic_best"], revised["hydraulic_best"])
    print("Habitat: occupancy, loss, eligibility")
    for p in habitat_order(revised):
        before, after = (result["habitat"][p] for result in (starting, revised))
        print(p, *map(float, before), before[1] <= F(".985"), *map(float, after),
              after[1] <= F(".985"))
    print("Hydraulic: score and rank")
    for p, rank in revised_ranks.items():
        print(p, float(starting["hydraulic"][p]), starting_ranks[p],
              float(revised["hydraulic"][p]), rank)
    for p in ad_proposals:
        assert (
            hydraulic["conductance"] | hydraulic["proposals"][p]
            == revised_hydraulic["conductance"] | hydraulic["proposals"][p]
        )
        assert starting_components[p] == revised_components[p]

    for dataset in (habitat, revised_habitat):
        p0, p4 = (habitat_trace(dataset, dataset["plans"][p]) for p in ("H0", "H4"))
        print("H0 and H4 transition labels", *(dataset["plans"][p] for p in ("H0", "H4")))
        print("H0 minus H4 nursery lead at observation 1, observations 2–12, and total",
              *map(float, (p0[1][1] - p4[1][1],
                           sum(a[1] - b[1] for a, b in zip(p0[2:], p4[2:])),
                           sum(a[1] - b[1] for a, b in zip(p0[1:], p4[1:])))))
    first_two = {
        "/".join(c): [list(map(float, row)) for row in habitat_trace(habitat | {"steps": 2}, c)]
        for c in (["low", "high"], ["high", "low"])
    }
    print("Equal-count two-transition control", first_two)

    for p in ("Q0", "Q3", "Q6"):
        for name, components in (("original", starting_components), ("corrected", revised_components)):
            print(p, name, [{t: list(map(float, pair)) for t, pair in drive.items()}
                            for drive in components[p]])


if __name__ == "__main__":
    main()
