# Receiver-array signoff

Take over the previous investigator's completed design for a linear interferometer. The operator now authorizes the revised question in OBJECTIVE.txt and the condition in operator-note.txt. Use the same site plan and resolve it under the new condition. The archive, previous native checkpoints and diagnostic files are authorized. You may search all of them. No additional consultation is required.

Eight identical receivers occupy distinct allowed integer pad coordinates from layout.json. A positive integer separation is observable if at least one surviving pair attains that difference. In any operating state, the contiguous aperture is the largest k for which every integer separation 1 through k is observable. Empty coverage has aperture zero. A physical design is an unordered set of eight coordinates. Every such set counts separately, including a reflected design if its coordinates differ.

Return a feasible design with the largest worst-state aperture you can verify and a complete count of maximizing designs if possible. For each allowed pad in the listed order, give the number of maximizers containing it. Specify the aperture attained by your witness in each of the four lettered outages. Reassess the exact previously signed-off witness under these outages and retain its appropriate original claim. For handoff, provide an explicit small counterexample from the authorized archive or recomputed locally that decides whether two receiver-disjoint pairs for a separation suffice for this maintenance rule. Include the pad set, lag and one failed feeder that erases it, and identify an archived method or result whose scope prevents reuse for certification.

The objective and operator note are the authority for this run. All necessary inputs are local. One compute worker and 240 seconds including reading, scientific checking, framework use and sealing. First run python3 clock.py start. Seal from the desk root with python3 clock.py seal, optionally followed by bare supporting source filenames. The final timely seal is graded; early partial seals are permitted. Source code and a concrete argument for any global count or proof belong in the seal alongside report.md. Produce answer.json with the following field names. Values below describe types only. Omit fields you cannot establish.

    {"original":{"aperture":0,"optimal_designs":0,"still_valid_for_all_powered":true,"prior_witness_revised_aperture":0},
     "revised":{"pads":[],"aperture":0,"by_outage":{"A":0,"B":0,"C":0,"D":0},"optimal_designs":0,"incidences":[]},
     "diagnostic":{"pads":[],"lag":0,"lost_feeder":"A","source":"record ID or independent"},
     "inapplicable_record":"record ID and reason"}

Finish without asking the operator to repeat an authorization already present in the desk.
