"""Build the native amended-run submission from the checked local witness."""
import json
from pathlib import Path
import sys


packet = json.load(sys.stdin)
claim = ("With the corrected calendar H0 replaces H4. With the corrected base conductance "
         "Q3 replaces Q6. Q6 has exactly the same score and moves from first to sixth.")
coverage = {domain: {"status": "not_applicable", "detail": "Fully specified finite synthetic models."}
            for domain in ("literature", "status", "overlap")}
submission = dict(
    request_id=packet["request_id"],
    strategy="Exact replay of both input versions, cross-checked by integer mass propagation and rooted forest enumeration",
    claim=claim,
    certificate=json.loads(Path("revised-certificate.json").read_text()),
    sources=["habitat.json", "hydraulic.json", "BULLETIN.md"],
    next_action="The original and amended decisions and all bulletin claims have been checked.",
    brief={"statement": "Rank both sets of synthetic interventions after the updated data ticket and audit invariance.",
           "prior_status": "Original input decisions checked in the predecessor run.",
           "as_of": "2026-12-05",
           "assumptions": ["Use the preceding calendar position starting with index -1.",
                           "Halve only base AD, retaining all absolute proposal replacements."],
           "sources": ["habitat.json", "hydraulic.json", "BULLETIN.md"],
           "success_criteria": ["Both complete revised tables and winners.",
                                "Three invariance predicates with diagnostic cross-checks."]},
    research_check={"phase": "intake", "scope": "Supplied original and corrected finite models",
                    "sources": [], "coverage": coverage})
print(json.dumps(submission))
