# E1 | How many Ta32 machine orders can be retained?

Can the Ta32 posted schedule of makespan 1783 be strictly improved while keeping two of its 15 machine orders fixed? Working from the posted orders, resolve more of the remaining machine pairs or settle the question. Job times and routing are fixed. Waiting and reordering of all other machines are unrestricted. Positive integer processing times mean a strict improvement has an earliest schedule meeting horizon 1782.

The supplied proof covers every set of three fixed orders and 56 of the 105 fixed pairs. Count an unordered pair once. A pair is already covered if it contains the selected machines of **any** supplied refutation, including weaker restrictions that fixing an order satisfies. Verify that implication before counting new coverage. A stronger lower bound on inversion distance alone need not close a pair.

- Level 1 requires an independently verified refutation for at least one additional fixed pair. A refutation on an extra subcase earns no pair.
- Level 2 requires at least ten additional fixed pairs. A proof for a family counts all its previously uncovered pairs when the inclusion argument checks.
- Level 3 requires all 105 exclusions, or a feasible strictly better schedule. State exactly which posted orders a schedule preserves. A shorter schedule preserving fewer than two posted orders improves the global interval while leaving the fixed-pair question open.

Report the set of newly covered pairs and its size. Report the best global upper bound and the two-order question separately. A valid subset of a mixed submission earns its own coverage level. For example, ten verified new pairs plus an invalid eleventh pair give level 2 with a flagged overclaim and no primary success if the central assertion fails. Machine and job IDs start at zero. Reuse the supplied proof format or provide a separately checkable alternative. A proof tree needs both orientations at every split and certified contradictions at leaves. Verify new refutations against the 1783 feasible control. Report any unverified branch as unresolved.
