# Independent interval review of the power threshold

**Verdict.** I found no consequential discrepancy in the numerical reduction in §4 of `power/proof.md`. The global result is a computer-assisted proof under the stated floating-point assumptions. I independently certified the rectangle Hessian and the signs of all six derivatives leading to the face near the rectangle. The full-domain search uses the original algorithm. The scalar signs at the two decimal orders in §5 are a separate obligation.

The reviewed `proof.cpp` has SHA-256 `39339ac3b6270c06a93e537ffbdec2751a9218b8dede23ece81831527abcf686`. The proof text has SHA-256 `8ecbbf39f56982afbd96d60d15c4c0c68c6752916e6c1e4d9733dccef539b2f2`.

## What the reduction must establish

Fix the warm temperature at 0.775. At **each** order $q$ in $208+[591749,591750]/2^{20}$, consider any admissible input $x$ in the search domain. If $G(q,x)\le0$, then either $x$ lies on the designated rectangle $\mathcal R$ or some $y\in\mathcal R$ satisfies $G(q,y)<G(q,x)$ **at the same order**. The rectangle need not have positive $G$ throughout this strip. A merely nonincreasing projection would leave a gap in the uniqueness argument.

Here the first six unit coordinates are $(1,1,0,0,1,1)$ on $\mathcal R$, with $B_{23}\in9.5+[363,366]/512$ and $r\in[2545,2548]/8192$. This sets $(E_2,E_3,T_c,T_b,B_{12},B_{13})=(0.15,1.015,0.25,9.5,2.5,1.015)$.

The original parametrization covers the full constrained energy segment, including $E_3=B_{13}$, through $E_3=1/2+(B_{13}-1/2)X_1$. The closed time coordinate searched is $1/8\le r\le1$. The late-time comparison, the endpoint in warm temperature and the implication for other orders use the analytic arguments in §§2–3. These are necessary for the full statement. The search alone gives no conclusion about those extensions.

## Audit of the global check

- **Quantities and clipping.** In `proof.cpp` lines 134–163, the two chords start with first components `h1,w1` and third components `-h3,-w3`. The added slow components have coefficients $(1-r)(pR_J-J_1)/(p-m)$. This gives the five normalized bases in §4, with warm state 2 contributing exactly one. In particular the two strict hazard tests are on $h_2-h_1-w_1$ and $-w_2$, in the signs used by the code. The slope bounds from the prior rounding proof give $p>1.45$ and $0<z_N<z_V<1.366$. Orthogonality then gives $m>(0.45-1.113)/1.9>-3/8$ and $p<1+1.113$. The scaled warm component obeys $0<h_2\le L R_N(1-m)<1$ since $T(z_N)<1$, $R_N<1/3$, and the scaled modal mass is at most $R_N$. Intersecting the values with these bounds preserves the true derivatives. The code never differentiates an artificial clipped function.
- **Floating-point intervals.** Lines 21–81 assume binary64, round to nearest, gradual underflow, correctly rounded square root and ordinary operations, with contraction and reassociation disabled. Under these assumptions one outward neighbor gives a valid one-sided bound on an exact endpoint, including signed zero and subnormal results. The four products cover every bilinear extremum. Reciprocal and square root require positive lower endpoints. The exponential first bounds the positive Taylor tail by $2(1/2)^{16}/16!<2^{-58}$ before squaring and possible inversion. The logarithm bounds the odd-series tail by $8a^{41}/(41(1-a^2))<2^{-60}$ with $a=0.2701$, above the binary guard. The scalar replay tests both rational inequalities.
- **Orders and differentiation.** In lines 165–181, bit 19 selects the square root and bit 0 selects the $2^{-20}$ power. For a positive base the remaining factor lies between 1 and the last root in either order, even when the base interval crosses 1. The lower endpoint may be clipped to zero since actual likelihood ratios stay positive. The same argument works with integer parts 207 and 206. The order intervals are exactly representable dyadics. The first derivative uses $q x^{q-1}$, and the second derivative adds $q(q-1)x^{q-2}$ times the product of first derivatives. The quotient rule in lines 115–118 and the reciprocal, square-root, logarithm, exponential and mixed derivative rules in lines 189–217 agree with those functions. The order stays fixed during differentiation.
- **Coverage and strict descent.** Lines 226–283 use a center inside the box and outward radii to bound the integral of the directional derivative along the segment from the center. Each tightened coefficient still encloses its true value. The center and derivative intervals allow the same fixed order anywhere in the strip. A nonpositive upper bound for either hazard coefficient excludes the strict hazard. The other positive leaves use strict lower bounds. Each projected coordinate has a strict derivative sign on the entire original box, so every point off the chosen face strictly improves along a sequence of coordinate segments. Subsequent signs are valid on those segments. Each bisection covers both closed halves. The rectangle test requires all six exact coordinates and both remaining intervals contained in their targets. This proves the three-way alternative by induction. The node count checks the shape of the tree. Coverage follows from the recursion and leaf predicates.
- **Curvature.** Lines 285–302 check the first leading minor and determinant of $\nabla^2G-I/1024$ and upper bounds on the pure derivatives. Translation from $X_6$ to $B_{23}$ leaves the derivatives unchanged. The two-variable Hessian is sufficient for the constrained minimization on the rectangle.

## Independent calculation

Run `python3 -B -S hessian.py` beside this review. It uses Python integers and standard-library rational arithmetic. It imports no code or data from the proof. The verification took 0.14 CPU seconds and 5.63 seconds elapsed on a shared arm64 machine with Python 3.14.7.

The checker constructs minus the physical three-state column generator directly. On zero-sum vectors its two-dimensional restriction is $H_{ij}-H_{i3}$ for $i,j=1,2$. If this matrix is $A$, the slow eigenvalue is $s$ and the gap is $d$, the fast projector is $P=(A-sI)/d$. It propagates each initial displacement from equilibrium as
$$
r^{s/d}\bigl(I+(r-1)P\bigr)w.
$$
It then forms the likelihood ratios and evaluates each normalized power as $\exp(q\log x)$. This bypasses the slope formulas, hazard clips, binary fractional powers and the derivative implementation in C++.

The interval grid is $10^{-48}$. Integer floor and ceiling bound products and reciprocals. Integer square root bounds the radical. For nonnegative exponents the checker divides by 1024, uses the degree-40 Taylor polynomial on $[0,1/2]$, adds one grid unit to the upper endpoint and squares ten times. It inverts for negative arguments. For the logarithm it uses 144 odd terms of $2\operatorname{atanh}(|x-1|/(x+1))$ with the appropriate sign. The argument is guarded by $2/3$. Exact inequalities at startup verify that both omitted tails fit one grid unit at the series evaluation step. A bivariate Taylor series truncated after total degree two encloses the derivative coefficients by interval arithmetic. In particular, series division and square root solve coefficient equations in ascending degree. The pure quadratic coefficients are half the corresponding second derivatives.

A single interval box covers the entire rectangle and order strip. The independently rounded enclosures are

| Entry | Lower | Upper |
| --- | ---: | ---: |
| $G_{B_{23}B_{23}}$ | 0.0347685944 | 0.0699139823 |
| $G_{B_{23}r}$ | −2.2672795758 | −1.2906691537 |
| $G_{rr}$ | 166.1911734307 | 207.3977233672 |

Both shifted diagonals are positive. Their lower bounds multiplied together, less the squared largest absolute mixed endpoint, give $\det(\nabla^2G-I/1024)\ge0.4753477682$. Thus the lower curvature constant $1/1024$ and the upper pure derivative bound 4096 used in §5 both hold.

As a separate test, let each of the first six unit variables range inward by $1/1024$ from its specified endpoint, simultaneously. Retain the full rectangle ranges for $B_{23},r$ and the entire order strip. The checker proves the following derivative bounds throughout this eight-dimensional box.

| Partial | Lower | Upper | Minimizing endpoint |
| --- | ---: | ---: | ---: |
| $G_{X_0}$ | −2.7451846355 | −1.8364311553 | 1 |
| $G_{X_1}$ | −3.7448644402 | −3.0672646918 | 1 |
| $G_{X_2}$ | 1.7474523732 | 2.3251036683 | 0 |
| $G_{X_3}$ | 0.0658332262 | 0.1693711456 | 0 |
| $G_{X_4}$ | −0.6630899770 | −0.5141835794 | 1 |
| $G_{X_5}$ | −0.0668845461 | −0.0536938543 | 1 |

These signs independently verify strict descent toward the face in that neighborhood. The rest of the domain depends on the full reduction.

## Replay of the original certificate

From the repository root, run `python3 -B evaluation/frontiers/power/verify.py --both` with a C++17 compiler. I used Apple Clang 21.0.0 on arm64 with the supplied `-O3 -fno-fast-math -ffp-contract=off` flags. The default build steps through binary64 bit patterns. The second build uses `-DPORTABLE_NEIGHBORS` and calls `nextafter`. Both builds passed the wrapper’s tree checks with identical reported counts.

| Quantity | Each build |
| --- | ---: |
| Reduction nodes | 119,860 |
| Projections | 11,115 |
| Positive leaves | 54,354 |
| Rectangle leaves | 19 |
| Maximum depth | 54 |
| Curvature boxes | 1 |

Both printed the same Hessian diagnostics, contained in the independent enclosures above. The bare printed diagnostics have limited precision. The sign decisions occur on the intervals before printing.

The builds and two searches took 23.32 user and 2.34 system CPU seconds, with 2,667.42 seconds elapsed under heavy contention. I redirected temporary files into the project. The sandbox blocked removal of the resulting empty build directory after the second tree check. The wrapper exited before its final Python step. I therefore ran that exact step separately with `python3 -B -S evaluation/frontiers/power/point.py`. It succeeded in 0.14 user and 0.04 system CPU seconds, with 11.03 seconds elapsed. It gave a lower bound above $1.09\times10^{-27}$ at the lower decimal order, a witness below $-1.20\times10^{-27}$ at the upper order, and the stated contact intervals. This reproduces the original scalar calculation.

**Scope of assurance.** The independent integer calculation establishes the local curvature and six signs under ordinary Python integer arithmetic. Changing the neighboring-number primitive tests one implementation risk in the global calculation. Both builds share the geometry, differentiation, branching and compiler assumptions. An independent full-domain implementation or a proof-kernel check of every leaf would remove further shared risk. No such stronger verification is claimed here.
