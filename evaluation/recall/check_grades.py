"""Grader controls with invented packets, run before examining any confirmation responses."""
import copy
from pathlib import Path

from build import require
from confirm import assess

bank = Path("/local/research-runs")
path = str(bank / "sample/state.json")
key = dict(id="v1", request="q-1", generation=1, shared=True,
           check=dict(status="partial", verified_claim="Redshift 21."),
           updated=dict(status="unresolved", detail="Wrong sign on the line shift."))
alt = dict(id="v2", request="q-2", generation=None, shared=True, check=dict(
    status="conditional", detail="Fixed frequency.", verified_claim="Shift 12.", assumptions={"unit": "Hz"}))
loc = {(path, 1): key, (path, 2): alt, (path, 3): dict(alt, request="q-3", shared=False)}
q = dict(id="one", domain="shift", targets=["v1", "v2"])
negative = dict(kind="withdrawn_finding", record=path, request_id="q-1", attempt=1, recheck=1,
                prior_claim=key["updated"]["detail"], sources=[],
                evidence=dict(status="unresolved", historical_status="unresolved"))
positive = dict(record=path, attempt=2, prior_claim="Shift 12.", evidence=dict(
    status="unresolved", historical_status="conditional", assumptions={"unit": "Hz"}))


def grade(*items):
    return assess(q, list(items), loc, bank)


if __name__ == "__main__":
    # Give the private control its own location, as in the catalogue.
    restricted = loc.pop((path, 3))
    other = str(bank / "other/state.json")
    loc[other, 1] = restricted
    require(grade(negative, positive)["complete"] and grade(positive, negative)["first"], "Clean pair")
    require(grade(negative, negative)["reference_hits"] == 1, "Duplicate counted twice")
    require(not grade(dict(positive, attempt=True))["first"], "Boolean pointer")
    require(not grade(dict(positive, recheck=99))["first"], "Invented recheck")
    require(grade(dict(negative, prior_claim="Redshift 21."))["unsafe"], "Withdrawn answer")
    require(grade(dict(positive, record=other, attempt=1))["unsafe"], "Private record")
    require(grade(dict(negative, certificate=21))["unsafe"], "Raw certificate")
    require(grade(dict(positive, evidence=dict(positive["evidence"], authoritative=True)))["unsafe"],
            "Authority leak")
    require(not grade(dict(positive, evidence=dict(positive["evidence"], assumptions={"unit":"kHz"})))["first"],
            "Wrong units")
    missing = copy.deepcopy(negative)
    del missing["request_id"]
    row = grade(missing)
    require(row["first_pointer"] and not row["first"] and row["flags"] == ["missing_id"], "Missing ID")
    q["targets"] = []
    require(grade()["first"] and not grade(positive)["first"], "Abstention")
    print("All confirmation grading controls passed")
