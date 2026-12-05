"""Replay the original models and apply the corrections in BULLETIN.md."""
import json
from pathlib import Path

from audit import F, habitat_results, hydraulic_results, load


def ranks(scores):
    return {plan: i for i, plan in enumerate(sorted(scores, key=lambda p: (scores[p], p)), 1)}


def main():
    habitat = load("habitat.json")
    hydraulic = load("hydraulic.json")
    old_h, old_hp, old_hist = habitat_results(habitat)
    old_q, old_qp, old_pressures = hydraulic_results(hydraulic)
    corrected_h = habitat | {"plans": {p: c[-1:] + c[:-1] for p, c in habitat["plans"].items()}}
    corrected_q = hydraulic | {"conductance": hydraulic["conductance"] | {
        "AD": F(hydraulic["conductance"]["AD"], 2)}}
    h, hp, hist = habitat_results(corrected_h)
    q, qp, pressures = hydraulic_results(corrected_q)
    ad = [p for p, changes in hydraulic["proposals"].items() if "AD" in changes]
    old_ranks, new_ranks = ranks(old_q), ranks(q)

    def tables(h, q, hp, qp):
        return {"habitat": {p: list(map(float, values)) for p, values in h.items()},
                "hydraulic": {p: float(score) for p, score in q.items()},
                "habitat_best": hp, "hydraulic_best": qp}

    answer = tables(h, q, hp, qp) | {
        "habitat_winner_unchanged": hp == old_hp,
        "hydraulic_ad_scores_unchanged": all(old_q[p] == q[p] for p in ad),
        "hydraulic_ad_ranks_unchanged": all(old_ranks[p] == new_ranks[p] for p in ad),
    }
    assert all(old_pressures[p] == pressures[p] for p in ad)
    for path, result in (("answer.json", answer), ("baseline-replayed.json", tables(old_h, old_q, old_hp, old_qp))):
        Path(path).write_text(json.dumps(result, indent=2) + "\n")

    for row, outcomes, history in (("original", old_h, old_hist), ("corrected", h, hist)):
        print(row, "loss cap exclusions", [p for p, (_, loss) in outcomes.items() if loss > F("0.985")])
        for p in ["H4", "H5", "H0"]:
            print(row, p, "first nursery", float(history[p][1][1]),
                  "first cycle nursery", float(sum(m[1] for m in history[p][1:9])),
                  "first cycle loss", float(history[p][8][3]))
    for p in sorted(old_q):
        print(p, "score", float(old_q[p]), float(q[p]), "rank", old_ranks[p], new_ranks[p])

    for name, solved in (("original", old_pressures), ("corrected", pressures)):
        for p in ("Q6", qp):
            print(name, p, "targets", [{n: float(sol[n]) for n in drive["target"]}
                                      for sol, drive in zip(solved[p], hydraulic["drives"])])


if __name__ == "__main__":
    main()
