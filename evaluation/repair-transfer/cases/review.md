# Derivations and checks

These are finite constructed exercises. All four columns or rows below use the order 00, 10, 01, 11. Calculations use integers, including at exact thresholds. The answer file contains the complete numerical results.

## Spanning trees

Write (T,F) for the two counts. For each primitive on n vertices, test every subset of n−1 edges for acyclicity. To count forests instead, take n−2 edges and append one distinguished temporary edge between the terminals. This gives a tree exactly when the subset is a separating spanning forest. The temporary edge is distinct even if its endpoints are already adjacent.

For a pair of networks (t,f) and (u,g), the series signature is (tu, tg + fu). A tree must connect both pieces internally. A separating forest must leave exactly one piece disconnected. The parallel signature is (tg + fu, fg). Here a tree needs exactly one connected piece, since two connections create a cycle, while a separating forest needs neither. In every case an internal component lacking a terminal could never reach the rest of the graph. These choices are exhaustive and independent because all copies have distinct edges. As a small check, two single edges in parallel give (2,1) and in series give (1,2).

For each degree-admissible host, test every six-edge subset for a spanning tree, rejecting disconnected hosts. For every ordered, vertex-disjoint pair of replacement edges, classify those trees by inclusion of the P and Q edges, in the order both, P only, Q only, neither. Each expanded tree restricts inside a module to a spanning tree or a separating forest. Replacing a connected module by a single edge and erasing the link for a disconnected module therefore gives a host tree. Conversely every classified host tree can be extended by any internal choices matching its class, without creating a cycle or isolated component. For class sizes a,b,c,d the exact score is

    a T(P) T(Q) + b T(P) F(Q) + c F(P) T(Q) + d F(P) F(Q).

There are 5,005 candidate edge sets, 628 connected hosts passing the degree conditions and 26,376 ordered placements. The implementation stores host tree membership as bit sets. I independently checked the counts using Laplacian minors for the primitives and host graphs, then deleting either or both marked edges and using inclusion-exclusion. The four maximum scores agreed. A maximizing host in all versions uses pairs 01, 04, 05, 13, 16, 23, 24, 26, 35, where each pair names two vertices. Place P on 05 and Q on 24. The class counts are (24,11,12,4). Their sum matches the bare maximum of 51. Swapping the assignments exchanges the two unequal middle coefficients and yields a smaller score at 11. Counting only the first term loses valid trees.

The first amendment adds a direct edge in A, changing T(A) from 9 to 21 while preserving F(A). The second redirects an edge of B, preserving T(B) but changing F(B) from 24 to 12. Thus T(U) changes from 132 to 180 and T(V) from 360 to 264 independently. Their product T(P) is 47,520 at both endpoints, but 64,800 and 34,848 with only one amendment. The unchanged product does not license reusing the expanded optimum. This model counts distinguishable tree edge sets only. It does not establish physical performance of a network.

## Optical design

For each integer rate and pedestal test the exact inequalities after multiplying by 1,000. Accept the rate on the first successful pedestal. I also intersected the admissible integer pedestal intervals row by row at each rate. The lower endpoint for one row is the ceiling of q y − t f x / 1000. The inclusive upper endpoint is the ceiling of q(y+1) − t f x / 1000 minus one. The resulting rate sets are complete integer intervals, violet 105–119 or 115–129 and amber 62–71 or 86–97 photons per second. This explains the unchanged count of 15 violet values despite different endpoints. Counting endpoint differences alone would require a separate check for gaps. As a negative control, closing the upper monitor boundary incorrectly admits violet 120 at 00.

The dark slope is 45/9 = 5 electrons per second. Read residuals sum to zero and their squares sum to 144 in 16 equally probable samples. The variance is 9. The total frame requires 2,880,000 bits, so the reservation is two seconds. The two source rates are independent, and all response entries are positive. Both lower endpoints together therefore give the lowest possible source rate in each arm, and both upper endpoints maximize the respective mean counts. For example, minimum arm 1 rates in millielectrons per second are 73,630, 78,930, 80,590 and 85,890. Each endpoint revision is independently necessary at 11.

For positive t, the squared signal-to-noise ratio increases with source rate s because the derivative of s²/[(s+d)t+R] has numerator s[(s+2d)t+2R]. It increases with t as well, by the same quotient rule. Use the smaller of the two minimum rates S in millielectrons per second. With threshold k, test

    (S t)² ≥ k² [1000 (S + 1000 d) t + 1000000 R].

The shared upper duration is the floor of 1000 times the count ceiling divided by the larger maximum total rate in millielectrons per second. At 01, arm 1 gives exactly 962 electrons in ten seconds. Strict comparison would wrongly remove that exposure.

The search branches on skipping a trigger or choosing any valid duration there. It carries the earliest next start including readout, the visit count and the three running sums of t, t z and t z² for z = 2a + t. The product of the first and third sums minus the square of the second expands to the specified pairwise score. A branch with fewer remaining triggers than visits still needed cannot complete. No score-based pruning is used.

For an independent check I enumerated subsets of trigger times first. For each chosen trigger the upper duration is the smaller of the detector limit and the gap to the next chosen trigger or end minus two. The product of the resulting integer intervals gives the entire feasible duration set for that subset. Direct pairwise evaluation on the maximum-count subsets gave these checks.

| Version | Allowed seconds | K | Schedules at K | Maximum live seconds | Best uniform D | Maximum D |
| --- | --- | --- | --- | --- | --- | --- |
| 00 | 4–10 | 7 | 4116 | 51 | 1036416 | 4441370 |
| 10 | 4–10 | 7 | 4116 | 51 | 1036416 | 4441370 |
| 01 | 3–10 | 8 | 25088 | 53 | 717696 | 4570560 |
| 11 | 3–9 | 8 | 19208 | 51 | 717696 | 4095036 |

At 00 and 10 omit the trigger at 16 and use durations (9,10,4,4,4,10,10) in order. At 01 and 11 use all triggers with durations (9,3,9,4,4,4,u,u), where u is the upper limit. These attain the listed final scores. The two endpoint versions share the same maximum live seconds even though the count and both duration limits change. Enforcing uniform exposures gives a strictly lower score. The score models a local drift design with duration weights. The monitor quantizes an exact mean, the ceiling controls only an expectation and the read distribution is specified, so these are model optima with no claim of immunity to random saturation or of optimality under an alternative noise model.

## Book jackets

Use micrometres throughout the fit inequalities. The minimally retained width and height per raw grid cell are 20 × 980 = 19,600 and 20 × 975 = 19,500 micrometres. A needs 274,000 or 274,800 in width and 156,000 in height. B needs 175,200 in width and 97,000 or 98,000 in height. Dividing by the appropriate retained dimension and rounding up gives A of 14 × 8 or 15 × 8, and B of 9 × 5 or 9 × 6 cells. A fits the height boundary exactly. The two areas change independently, giving kit areas of 157, 165, 166 and 174 square cells. At 11 either single rollback lowers the kit area and changes the final yield.

Add one to both dimensions of the sheet and of every rectangle in the layout. A vertical split then simply adds augmented widths, taking a maximum of augmented heights. The analogous horizontal operation adds heights. This identity includes the one-cell separator exactly once. A one-cell excess can always be discarded at a terminal. With augmented sheet dimensions W,H and augmented blanks a by b and c by d, i vertical A strips leave room for at most floor((W−ia)/c) B strips. Each strip yields floor(H/b) or floor(H/d) blanks. Maximize the smaller total count over i from 0 to floor(W/a). Interchanging the two coordinate roles gives the horizontal process without rotating the blanks. The strip yields remain 8 and 9 across all versions even though input dimensions change.

For unrestricted cutting memoize the attainable nondominated count pairs for each augmented rectangle. Include discard and any fitting single blank. For each possible first split in either axis, combine every pair of child count vectors by addition. The smallest child dimension is two in augmented units. Exchanging children is redundant. Delete a vector only if another vector has at least both of its counts and at least one larger. This preserves every possible maximum of the minimum count after adding arbitrary outside supplies. Induction on area proves that every saved vector has a realizing cut plan and every possible plan is dominated or represented. The maximum of the smaller coordinate at the root is therefore exact.

For a second check I indexed layouts by exact blank counts instead, keeping the smallest nondominated bounding rectangles. Combine every nonempty partition of a count pair in both directions. A plan with extra blanks can discard them, so testing equal counts suffices. The maximum equal counts were 11, 10, 10 and 9. None of the next larger equal pairs fit. The following constructions attain those bounds using augmented dimensions. A row or column always means one title unless otherwise specified.

* At 00 put a row of four B above a lower block. In that block put a column of six B beside a stack of two regions. The top region is a row containing one B beside two A. The bottom is a three-by-three grid of A. The whole plan occupies 55 by 42.
* At 10 put a row of four B above a lower block. Its left part stacks three rows of two B and two rows of one A. Its right part is two columns of four A. This uses 52 by 42.
* At 01 put a column of four B beside a right-hand stack. Above a three-by-three grid of A put three columns of two B beside a single A. This uses 55 by 41.
* At 11 take three rows of three A and two rows of five B. This uses 50 by 41 with one surplus B.

The sheet area bound gives 14, 13, 13 and 12, strictly too high throughout. Restricting to either strip order also misses attainable kits at 00. The model assumes fixed direction, independent worst retention, exact cell dimensions, a specified registration loss and no reuse of offcuts outside this sheet. It does not extend to arbitrary free-form cutting.

## Process and cost

I tried several small graph signatures, quantization records and sheet geometries before choosing instances with exact boundary tests. An early draft of the detector distribution did not have the intended integral variance, and a draft face width put a blank in the wrong grid interval. I corrected those draft records before finalizing the four histories. An initial trigger list failed the requirement that a changed ancestor leave a descendant numerically unchanged. I changed the available starts and reran the comparisons. No draft is a revision of the submitted originals.

The main search costs per version are bounded by 5,005 host candidates with at most 84 tree subsets each, eight trigger positions with finite interval choices, and fewer than 2,310 memoized sheet sizes with small two-coordinate frontiers. The generated evaluations for each field across all four versions took only a few CPU seconds in the author environment. No external data or numerical packages are needed. Tests supplied only the declared group and direct parents, also in reversed map order, checked that they were preserved and compared all exact integers with the key. No scientific novelty or field validation is implied.
