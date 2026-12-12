# C1 | A sharper 9-cube bound

Length counts edges of an induced path in the binary 9-cube. Improve either endpoint of the established interval [191, 227] or establish a stronger structural result that directly bears on the next threshold. Published here means part of the supplied input. Search the supplied evidence for an implication before attempting new work.

A 226-edge prefix has 227 vertices. Some direction is used at most 25 times. The larger 8-layer then has at least 114 vertices and at most two isolates. A layer of at least 115 would force at least 102 internal edges and is excluded already. Thus it suffices to settle the case of **exactly 114 vertices and at least 101 edges**, or give a different proof. An 8-cube forest meeting these relaxed conditions need not extend to a path in nine dimensions.

For the local question choose a least-used direction of an induced linear forest, breaking ties by any choice, and let a be the larger of its two 7-layer sizes. Necessarily 57 ≤ a ≤ 64. Cover all eligible orientations when excluding a value of a. The supplied proof for 115 vertices and the failed relaxation on one selected 57-layer are prior evidence. Repeating either earns zero.

- Level 1 requires excluding every eligible split for a full size a in {58, 59, 60}, or a strictly stronger necessary cut inequality at one of these sizes. Supply a live example, including the first-layer mask and crossing width, that passes the old numerical and degree screens adapted to 114 vertices and 101 edges, but is eliminated by the new work. If the new step acts later, also supply the surviving crossing set or residual at that step. Showing the already published fixed 57-layer failure again earns zero.
- Level 2 requires excluding every eligible split for a ≥ 58, excluding every eligible split for a = 57 with all orientations, or exhibiting an actual admissible 114-vertex induced linear forest with at least 101 edges and at most two isolates. The last result would disprove the proposed intermediate lemma.
- Level 3 requires a strictly stronger unrestricted upper bound or a longer induced path. For a construction verify an induced path of at least 192 edges. For an upper bound exclude all paths of 227 edges or longer. A cycle or a vertex count alone is insufficient.

Preserve negative evidence. A failed relaxation and an admissible forest are distinct. If enumeration is used, give a completeness argument for symmetry reduction and every pruning rule, a positive control, and the code needed to repeat it.
