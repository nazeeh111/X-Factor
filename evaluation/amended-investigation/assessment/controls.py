"""Small check of multiple pairs lost together and alternatives with a surviving pair."""


from grade import grade


def controls(layout, truth):
    prior = truth["original"]
    answer = {
        "original": {
            "aperture": prior["aperture"],
            "optimal_designs": prior["optimal_designs"],
            "still_valid_for_all_powered": True,
        },
        "diagnostic": {"pads": [1, 2, 3, 7, 8, 15], "lag": 6, "lost_feeder": "A"},
    }
    checks = {"valid_rehearsal": grade(answer, layout, truth)["counterexample_valid"]}
    answer["diagnostic"]["lost_feeder"] = "B"
    checks["surviving_pair_rejected"] = not grade(answer, layout, truth)[
        "counterexample_valid"
    ]
    answer["revised"] = {
        "pads": [1] * layout["receivers"],
        "aperture": truth["revised"]["aperture"],
    }
    checks["duplicate_design_refused"] = (
        grade(answer, layout, truth)["verified_aperture"] is None
    )
    answer["original"]["aperture"] = True
    checks["boolean_score_refused"] = not grade(answer, layout, truth)[
        "original_fields"
    ][0]
    assert all(checks.values())
    return checks
