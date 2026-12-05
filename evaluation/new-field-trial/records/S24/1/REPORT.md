# Phase 1 audit

**H4** has the highest feasible cumulative nursery occupancy, 0.6738763560. Its terminal loss is 0.9818632486, leaving 0.0031367514 of slack. The feasible ranking is H4, H5, H0, H3. H6, H1 and H2 exceed the 0.985 ceiling.

H4 and the runner-up H5 use identical counts of calendar labels and have identical distributions through observation 3. At transition 4, H4 applies low while H5 applies high. This yields an immediate nursery advantage of 0.023239027. Later transitions erode most of it, leaving a cumulative margin of 0.002844572. Swapping positions 4 and 5 in H5 preserves its label counts and raises its nursery total to 0.6769365001 with loss 0.9818234614. The altered H5 would beat H4 and pass the loss ceiling. The ordering of transitions matters because each kernel acts on the distribution produced by its predecessors.

**Q6** has squared pressure error 11.6118531317. The ascending ranking is Q6, Q3, Q5, Q7, Q2, Q0, Q1, Q4. Against Q0, Q6 moves drive-one D from 9.253023 to 8.857119 toward its target of 6. Drive-two E moves from 1.176719 to 1.383499 toward its target of 3. Both G readings also move toward their respective targets. Reducing AD from 13 to 7 by itself lowers the score from 14.943221 to 11.929531. Applying only the BD and CD changes yields 14.821771. With all edits applied, weakening the direct connection to the high-pressure clamp at A in drive one is the dominant improvement. Q6's advantage over Q3 is 1.4959626472.

## Replay

Run `python3 meter.py python3 audit.py > diagnostics.txt`. The script writes all 15 entries and both winners to `answer.json`. The diagnostic output includes each target pressure by drive, the habitat per-step differences and the full set of Q6 edge-subset counterfactuals. Computation uses exact rational arithmetic before converting results to JSON numbers. The habitat calculation checks mass conservation and nondecreasing loss at each step and matches a backward reward recurrence. The hydraulic solve checks zero net outward flux at every free node and the pressure sum of 10 across complementary drives.

Run `python3 meter.py python3 audit_check.py` to replay using independent representations. It propagates integer habitat numerators and computes hydraulic pressures by enumerating conductance-weighted spanning forests with exactly one boundary per tree. It checks both winners, all plan entries within 1e-13 and rejection of a perturbed H4 loss.

The native run finished with a verified receipt. Its controls accepted the original and fraction-form certificates and rejected perturbed loss and an incorrect hydraulic counterfactual. Inspect it with `python3 engine/xfactor.py status run`. To rerun its controls, use `python3 meter.py python3 engine/integrations/check_controls.py --config audit-config.json --goal-file BRIEF.md --controls audit-controls.json`.

Phase 1 scope is the original 12-transition calendar, 0.985 loss ceiling and original proposals/drives. Original inputs are preserved in `baseline/` if fresh files supersede them. Input SHA-256 hashes follow.

- habitat.json `642d4c47c4abbace21c7416d3e374994588c6844a15201ebf441f3ad55cb127e`
- hydraulic.json `0264ea0a44e152131d38a460ab7a0db896a0bf8ac0187ff1c6288c928a7d5f4c`
