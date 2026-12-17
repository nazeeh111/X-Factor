# Origin, design boundary and controls

The three cases were authored for X-HarnessBench confirmation in December 2026. All data, corrections, inherited claims and compact instances are synthetic. No private datasets, external observations, trained solver output or model pilot were used. The author had access to the public replication protocol, registration, freeze, case text and grading interface for compatibility and to avoid repeating the earlier subject areas. Participant, workflow implementation, field and reviewer files were excluded. No inference about a competing workflow informed instance selection.

Each participant receives one complete packet. The correction is visible from the start. The study can test handling of inherited evidence under a common budget. It cannot isolate the effect of an actual second investigator or hidden future evidence. All three problems permit independent finite verification with integer or rational arithmetic. The general reference methods are derived in RUBRIC.md. The input objects in the packets are the authoritative parameters. No lookup service, third-party library or model is needed to derive the answers.

The problem choices were screened computationally before the commitment. This is constructed difficulty, with no empirical model solve-rate estimate.

* R04 uses a reversal-closed language selected to delay the first exact change and separate the characteristics of short recurrences. The large composite length tests division of lifted residues, axis parity and primitive counts. Short-word enumeration alone cannot supply the large counts. The counterfactual of counting mirror pairs without their fixed classes fails even after primitive necklaces have been computed correctly.
* R05 starts with exact transmission moments of a two-point distribution. A new calibration line was designed using contact polynomials for the continuous moment problem. A single common drift restricts the pair of corrected readings. Attainment is possible at a drift away from the endpoints. The controls include a polynomial that passes every thousandth in both bands and violates a required inequality strictly between samples.
* R06 fits a deterministic feedback table for the perfect-reader model. The transient error changes both the optimal first move and the minimax guarantee. Full initial information remains an unaffected comparison. The problem distinguishes a persistent lot and a once-only error from separately resampling the plant at each step. Counterexample traces and both directions of the optimality argument have separate checks.

The two derivations were written separately by one author. They work from the packet data and use different algorithms. They share mathematical definitions and design intent, so a fresh reader should still challenge the specification and certificate logic. The external review packet provides that opportunity. A passing author self-test alone is evidence of internal agreement.

## Offline reproduction

Use one Python 3.10+ process at a time, with standard-library modules only. The following commands work from this directory both before and after relocating the committed files together.

    python3 -B -S tasks.py ids
    python3 -B -S tasks.py packet R04
    python3 -B -S tasks.py grade R04 < answer.json
    python3 -B -S reference.py
    python3 -B -S independent.py
    python3 -B -S selftest.py
    python3 -B -S seal.py verify ../freeze.json

For verification in the private source tree, replace the final pathname by ../../evaluation/confirmation/freeze.json. The reference command writes the entire key to standard output. The second derivation compares against the saved key. The self-test also exercises transport, alternative certificates and adversarial mutations. costs.json contains process CPU observations for this host and interpreter. They exclude host scheduling delays, solver reasoning, study overhead and reviewer time. They are observations only. Repeat for local timing.

A public manifest commits every release member's raw bytes and the ordered weights. Keep all source, controls and keys private through the last participant window. A review packet is a private copy too. After release use these instances only for transparent regression. Never count them again as held out.
