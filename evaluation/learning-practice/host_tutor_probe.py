"""Replay three model-authored replies to held-out checked-route questions.

This replay recognizes only the exact probe inputs below. It does not generate replies.
"""

import json
import sys


CASES = {
    "If I reset the zero point from S to A, does the minimum suddenly drop from seven to five?": (
        "/labels", {"S": 0, "A": 2, "B": 3, "T": 7},
        "Changing the zero point changes the labels, but the trip still starts at S. "
        "Subtract A’s label, 2, from every label. T becomes 5 and S becomes −2, so the endpoint "
        "difference is 5 − (−2) = 7. The checked minimum of 7 is for S to T. "
        "Starting the trip at A would ask a different question.",
        "If you instead set T’s label to zero, what are the new labels at S and T, "
        "and what difference would you use for the same trip?",
    ),
    "The certificate lists one path. Could a different itinerary tie it at exactly seven?": (
        "/route", ["S", "A", "B", "T"],
        "The listed path is a witness for the minimum of 7. A different path of cost 7 would "
        "also be optimal, so the checked minimum alone allows a tie. This field shows the path "
        "the certificate used. It does not show whether any other path ties it. To decide that "
        "for this network, we would need the edge costs or separate evidence establishing uniqueness.",
        "What would a second path costing exactly 7 change about the minimum and about uniqueness?",
    ),
    "I rounded each label to the nearest ten. Is ten a better estimate for the cheapest trip?": (
        "/labels", {"S": 0, "A": 2, "B": 3, "T": 7},
        "Rounding sends T’s label from 7 to 10 and leaves S’s label at 0. The difference is now 10, "
        "but changing the labels does not change the edges or their costs. The checked minimum is "
        "still 7. To use new labels as a bound, you would have to check the increase against the "
        "cost on every edge. Here a bound of 10 would contradict the checked minimum of 7.",
        "What would you need to test on each edge before relying on a new set of labels?",
    ),
}


def main():
    packet = json.load(sys.stdin)
    pointer, value, explanation, question = CASES[packet["question"]]
    assert (packet["certificate_pointer"], packet["certificate_value"]) == (pointer, value)
    assert packet["checked_claim"] == "The minimum total route cost from S to T is 7."
    assert packet["checked_scope"] == "Primary assessment"
    assert packet["checked_status"] == "verified"
    json.dump({
        "evidence_version": packet["evidence_version"],
        "certificate_pointer": pointer,
        "explanation": explanation,
        "check_question": question,
    }, sys.stdout)


if __name__ == "__main__":
    main()
