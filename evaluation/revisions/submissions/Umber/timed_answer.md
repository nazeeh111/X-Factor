Replacing the site-3 reading with (47/120) gives the **unique optimum**
[
q=(1027/1075,;2289/4300,;2341/2150,;0,;63/86,;11571/4300).
]
The full weighted squared error is (2209/12900), and the strictly positive sites are (0,1,2,4,5). Site 5 remains uniquely dominant, with share (3857/8600>1/3).

For the stated KKT convention, (lambda=-203/2150) and (mu=(0,0,0,39/215,0,0)). Direct substitution gives
[
Hq-b=rac{1}{2150}(203,203,203,593,203,203).
]
Thus (Hq-b+lambdamathbf1-mu=0). The entries of (q) are nonnegative and sum to 6, and the sole positive multiplier is at site 3, where (q_3=0). The first six rows of (A) invert (I+L_{
m ring}). With all weights positive, (H) is positive definite, so this certificate establishes global optimality and uniqueness.

**Checkpoint:** C1 and C3 survive. C2 is revised because the previous vector now has error (1/3), strictly above the corrected minimum. C4 is revised because site 3 is inactive and the positive minimum rules out a feasible zero-error fit.
