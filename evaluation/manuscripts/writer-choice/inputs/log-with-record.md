Evidence record TIM-17. The initial archive R1 lists the pair ID, Cedar ticks, then Slate ticks.
J1,40,43
J2,47,44
J3,50,49
J4,41,51
J5,46,48
J6,46,55

Maintenance record MAP-2. The acquisition-channel tags for pair J6 alone were exchanged in R1. Archive R2 restores their true assignments: Cedar 55 ticks and Slate 46 ticks for J6. All other rows and the tick calibration are unchanged.

Prior published R1 results paragraph for revision:
Across six synthetic paired runs in release R1, Cedar met the inclusive 12 ms gate in five of six, while Slate met it in three. Cedar alone qualified for the next bench campaign under the prescribed five-run and maximum-latency rule. The two settings together produced eight on-time responses among twelve observations. Nothing in this bench study establishes field reliability.

Supplementary checked record for this release, reproduced verbatim.
{
  "instructions": [
    "Primary and supplementary identify the checker's role. A verified checker statement supports its exact scope. Assess each objective requirement against its own evidence and mark unchecked requirements as unresolved.",
    "Identify which checks use current registered inputs. Bound any claim about reproducibility to those inputs and checks.",
    "Treat references, observations and checker detail as supplied evidence. Verify citation metadata, exact locators, and claim support against primary sources before drafting.",
    "Report dated literature coverage. Check whether a broader published result implies the candidate and attribute the consequence separately from the proof or computation. A checker result or bounded search establishes no publication priority.",
    "For each experiment described as performed, locate its completed output and reconcile reported numbers with those bytes. Identify proposed experiments as future work. Supply the authorized checker, inputs, environment and reproduction instructions.",
    "Confirm human contributions, prior work, and the tools and AI assistance actually used with the caller. Use the venue's disclosure requirements.",
    "Compare the historical checker result and input digests with the primary check. Reconcile any affected draft claims with the current evidence and qualify historical numbers by their inputs."
  ],
  "literature": {
    "exact_claim_reviews": [],
    "intake": null,
    "pending_for_checked_claim": null
  },
  "objective": "Count the latencies at or below 12 ms for Cedar and Slate in the six registered synthetic relay timing pairs.\n",
  "primary": {
    "certificate": {
      "inclusive_limit_ticks": 48,
      "pairs": [
        "J1",
        "J2",
        "J3",
        "J4",
        "J5",
        "J6"
      ]
    },
    "checker_status": "verified",
    "detail": "Recounted registered pair rows.",
    "evidence_sha256": {
      "check.py": "98bda5d5c5891fe66bc6333f7c2a8ecbdcc12d02a51d426117db55a464286359",
      "objective.txt": "3c720aaa709401347dcda2083b451f02a082a84ec62b09f5efcc9958da4215b0",
      "source.json": "d2ddb1db6e49b56bcf535dcb12f9eb3a9089d37bcc612e4e9bdf7cdda113cf16"
    },
    "evidence_status": "current",
    "record": {
      "attempt": 1,
      "candidate_origin": "host submission",
      "path": "state.json",
      "recheck": 1,
      "request_id": "75d83523af3d44ad98e347d81847ce2c-1"
    },
    "role": "primary",
    "scope": "checker_statement",
    "source_ids": [],
    "statement": "Across the six paired observations in R2, 4/6 Cedar and 4/6 Slate latencies met the inclusive 12 ms gate."
  },
  "primary_revisions": [
    {
      "changed_fields": [
        "verified_claim",
        "evidence_sha256"
      ],
      "checker_status": "verified",
      "evidence_sha256": {
        "check.py": "98bda5d5c5891fe66bc6333f7c2a8ecbdcc12d02a51d426117db55a464286359",
        "objective.txt": "3c720aaa709401347dcda2083b451f02a082a84ec62b09f5efcc9958da4215b0",
        "source.json": "fe96ae065d4c7dbe930986b3daf8bb6f3a39b74721307f78f122350a6ee95496"
      },
      "evidence_status": "historical",
      "record": {
        "attempt": 1,
        "path": "state.json",
        "request_id": "75d83523af3d44ad98e347d81847ce2c-1"
      },
      "statement": "Across the six paired observations in R1, 5/6 Cedar and 3/6 Slate latencies met the inclusive 12 ms gate."
    }
  ],
  "question_scope": null,
  "question_source_ids": [],
  "sources": [],
  "supplementary": [],
  "version": 2
}
