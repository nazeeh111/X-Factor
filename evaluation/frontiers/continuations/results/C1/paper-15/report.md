# A profile-sensitive cut bound for the 114-vertex question

In an induced linear forest in Q8 let A,B be the Q7 layers perpendicular to any least-used coordinate. Put t=|A∩B|, a=|A|, h=64−a, and let S be a set of r other directions. Write s for the number of A edges parallel to S. For each parallel r-face F let g(F) be the maximum number of edges in a linear forest induced by a subset of F∖A. Then

    (r−1)t ≤ s + sum_F g(F).

Indeed B has at least rt−s edges parallel to S. At most t of these touch A∩B because each crossing has at most one neighbor on the B side. The remaining edges form induced linear forests on the complements in each face. This works for every orientation, needs no choice between tied coordinates and applies before choosing any crossing labels. It refines both supplied scalar direction bounds for r=3,4. The whole complement has s+rh edges parallel to S, and the supplied small-face inequality gives sum g ≤ 2s+2h. The supplied code uses the latter uniform bound and discards the actual complement maxima.

## Strict witness

Take the Q7 mask with decimal low and high 64-bit limbs

    10838310072977746069 1614938036881687906

where bit i indexes vertex i. It has 58 vertices, is an induced linear forest and has directional counts 0,2,4,4,5,15,15. Set t=12, b=56. The old degree cap on B gives f≤50 and taking f=44 passes the numerical tests e+f+t≥101 and e+f≥7t with e=45. Both layer degree budgets hold. Substituting sorted prefix sums 2,6,10,15,30,45 and h=6 verifies all the old scalar tests. Even the independent crossing labels

    24 40 48 57 58 60 70 98 100 103 110 118

meet the degree constraints in A and miss just one of its three isolates, with external neighborhood of size 34. No selection of crossing labels is needed by the new bound.

For S={0,1,2,3} the eight complement maxima sum to 23. Thus 36 ≤ 10+23 is impossible. This excludes the *whole* layer and width, including any permutation or translation. It also excludes width 13. The illustrative crossing labels themselves would fail a later old direction test with payment 25 against budget 24. No claim that this particular choice survives the later residual search is required or made.

To reproduce the submask computation run `python3 -B -S evidence/witness.py` from the directory containing support and evidence. The first case uses the supplied mask in boundary.py with vertex 19 removed and 51,115 added. The recurrence returns all edges if the induced set is a linear forest (no deletion can raise its edge count). Otherwise every permissible submask must omit some vertex, so take the maximum over all single deletions. The component test is supplied in controls.py. No symmetry reduction is used in this witness calculation.

This is a necessary condition and does not alone improve either unrestricted endpoint.
