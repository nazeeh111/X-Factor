import copy
import json
from pathlib import Path
import sys

certificate = json.loads(Path("answer.json").read_text())
certificate["mechanism"] = dict(AD_only=11.929531333825057, without_AD=14.821770758735394,
                                H5_swap_nursery=0.6769365000838933, H5_swap_loss=0.981823461417015)
if sys.argv[1:] == ["--controls"]:
    fraction_variant = copy.deepcopy(certificate)
    fraction_variant["hydraulic"]["Q6"] = "11611853131689516/1000000000000000"
    wrong_loss = copy.deepcopy(certificate)
    wrong_loss["habitat"]["H4"][1] -= 0.0001
    wrong_mechanism = copy.deepcopy(certificate)
    wrong_mechanism["mechanism"]["AD_only"] = certificate["hydraulic"]["Q6"]
    controls = {"cases": [dict(name=name, expected_status=status, certificate=witness)
                         for name, status, witness in (
                             ("all values", "verified", certificate),
                             ("fraction representation", "verified", fraction_variant),
                             ("perturbed habitat loss", "unresolved", wrong_loss),
                             ("full Q6 mistaken for AD alone", "unresolved", wrong_mechanism),
                         )]}
    Path("audit-controls.json").write_text(json.dumps(controls, indent=2) + "\n")
else:
    packet = json.load(sys.stdin)
    claim = ("H4 wins the habitat model with 0.6738763560 nursery occupancy and 0.9818632486 loss. "
             "Q6 wins the hydraulic model with 11.6118531317 squared error. "
             "A label-count-preserving H5 swap reverses the leading habitat order. "
             "The isolated AD change accounts for most of Q6's score improvement.")
    assumptions = ["Use the original row-normalized kernels, calendar and loss cap.",
                   "Solve the original fixed-pressure drives for absolute proposal conductances."]
    coverage = {domain: {"status": "not_applicable", "detail": "Finite synthetic-data replay."}
                for domain in ("literature", "status", "overlap")}
    print(json.dumps(dict(request_id=packet["request_id"], strategy="Exact independent replay",
                          claim=claim, certificate=certificate, sources=["habitat.json", "hydraulic.json"],
                          next_action="Read the fresh evidence in phase 2 and compare with baseline.",
                          brief={"statement": "Rank the supplied synthetic candidates.",
                                 "prior_status": "Dataset supplied without rankings.",
                                 "as_of": "2026-12-04", "assumptions": assumptions,
                                 "sources": ["habitat.json", "hydraulic.json"],
                                 "success_criteria": ["All 15 candidates and both discriminating checks."]},
                          research_check={"phase": "intake", "scope": "Supplied synthetic datasets",
                                          "sources": [], "coverage": coverage})))
