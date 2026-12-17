# Why the power threshold is unique

This is an untimed extension of [the rounding proof](../physics/review/ROUNDING.md) and [the question](../continuations/physics.md). Its inputs and conclusions are separate from benchmark scores. The last section identifies the trusted arithmetic. The numerical result is a bound on a mathematical sensitivity problem. It does not determine what parameters an experiment used.

## 1. Statement and domain

Use the three-state [Lu–Raz generator, Eqs. 2–4 and Fig. 4](https://doi.org/10.1073/pnas.1701264114) in column convention. Fix the common attempt rate as the unit of time and set Boltzmann's constant to one. For $i\ne j$, the rate from $j$ to $i$ is $\exp((E_j-B_{ij})/T_b)$ with symmetric barriers. The column sums are zero. Use the **closed** domain

| Quantity | Range |
| --- | --- |
| $E_1,e=E_2,d=E_3$ | $0,\ [0.05,0.15],\ [0.5,B_{13}]$ |
| $B_{12}, B_{13}, B_{23}$ | $[1.5,2.5],\ [1.005,1.015],\ [9.5,10.5]$ |
| $T_c,T_h,T_b$ | $[0.25,0.35],\ [0.775,0.785],\ [9.5,10.5]$ |

This is half a last displayed unit around each printed value with $E_1$ fixed and each barrier at least as high as either connected energy. Boundary ties matter. Gibbs weights at temperature $T$ are proportional to $\exp(-E_i/T)$. Write $\pi$ for the bath distribution, $u=p_h/\pi$ and $v=p_c/\pi$ for the likelihood ratios at finite time $\tau\ge0$ from the two Gibbs preparations. Define

$$
F_q(p)=\frac{\sum_i\pi_i(p_i/\pi_i)^q-1}{q(q-1)},\qquad q>1.
$$

**Claim.** There is a sharp $q_*$ with
$$
208.564336067119053187565962 < q_* < 208.564336067119053187565963.
$$
Below it $F_q(p_c)>F_q(p_h)$ everywhere. At it the comparison is non-strict with precisely one equality. For every larger power the same equality point gives a strict reversal. In particular the greatest guaranteed integer is **208**. The unique contact has

$$
(e,d,B_{12},B_{13},T_b,T_c,T_h)=(0.15,1.015,2.5,1.015,9.5,0.25,0.775).
$$

Its $B_{23}$ is in $[10.211537766603,10.211537766804]$ and $\tau$ is in $[1.165939883715,1.165939884382]$. Infinite time would give equality everywhere and is excluded.

## 2. Geometry of the two chords

Write $N=\pi(T_h)-\pi$, $V=\pi(T_c)-\pi(T_h)$ and $J=R_J x(z_J)$ for either chord, where $x(z)=(z,1-z,-1)$ and $R_J=-J_3>0$. Two prior bounds are used with their original hypotheses. [Sections 1–2 of the rounding proof](../physics/review/ROUNDING.md) give $0<z_N<z_V<1.366$ and show that the positive eigenvector slope exceeds 1.45. The replay runs the rational inequalities from that proof.

Let $H$ be minus the generator divided by $\exp(-B_{13}/T_b)$. Put

$$
L=e^{e/T_b},\quad M=e^{d/T_b},\quad
a=e^{(B_{13}-B_{12})/T_b},\quad b=e^{(B_{13}-B_{23})/T_b},\qquad
Z=1+1/L+1/M .
$$

On zero-sum vectors, the determinant in the first two coordinates of $x(z),Hx(z)$ is
$$
Dz^2-Uz-W,\quad D=1-bL,\quad U=a(1+L)+1-M-b(L+M),\quad W=M-aL.
$$
Both $D,W$ are positive. With $g=\sqrt{U^2+4DW}$ the slopes are $m=-2W/(U+g)<0$ and $p=(U+g)/(2D)>1.45$. The third coordinate gives $\lambda(z)=M+b(M+L)+Dz$ at either root, so $\lambda(p)-\lambda(m)=g$. By detailed balance the two eigenvectors are orthogonal with weights $1/\pi_i$. This yields
$$
m=\frac{(p-1)L-M}{p+(p-1)L}.
$$
As $1<L<1.016$ and $1<M<1.113$, this implies $-3/8<m<0$ and $p<1+M/L<3$.

Set $r=\exp(-g\exp(-B_{13}/T_b)\tau)$ and $\alpha=\lambda(m)/g$. Finite time corresponds bijectively to $0<r\le1$. Resolving $x(z)$ in the eigenbasis gives the evolved chord
$$
R_J r^\alpha \left[r x(z)+(1-r)\frac{p-z}{p-m}x(m)\right].
$$
Its slope is
$$
T(z)=m+\frac{(p-m)r(z-m)}{p-z+r(z-m)}
=z-\frac{(1-r)(p-z)(z-m)}{p-z+r(z-m)}.
$$
For $m<z<p$, this increases strictly in $z$, is nondecreasing in $r,m$, nonincreasing in $p$ and never exceeds $z$. These signs follow by differentiation. In each of $u,v$, component 3 is strictly minimal. Indeed both eigenvectors divided by $\pi$ have strict minimum there by [orthogonality and their signs](../physics/review/ROUNDING.md#3-relative-entropy-is-strictly-ordered), and both evolved chords are positive combinations of them. Also $v_3<u_3$, and $u_2>1$ as shown next.

### The endpoint in warm temperature

The slope of the differential of a Gibbs distribution with respect to inverse temperature $\beta$ is
$$
z'(\beta)=\frac{e\exp((d-e)\beta)+d}{d+(d-e)\exp(-e\beta)}.
$$
This is strictly increasing. It is less than 1 all the way from the bath to the warm preparation because $e\exp(d\beta)<d-e$. Check the largest $e=0.15$ and $\beta=40/31$ at both endpoints $d=0.5,1.015$ and use concavity of $d-e-e\exp(d\beta)$ in $d$. Thus $T(z_N)<T(z'(1/T_h))<1$, where the first comparison uses the positive weighted average defining the chord slope. In particular $u_2>1$.

At fixed bath, barriers, time and cold preparation, increase the inverse warm temperature. The infinitesimal evolved chord adds probability to state 2 and takes it from state 3. If state 1 also gains or is unchanged, the strictly minimal $u_3$ makes the derivative of $\sum\pi_i u_i^q$ positive. If state 1 loses, the tangent slope is negative, hence $T(z_N)<0$ and $u_2$ is strictly maximal. The derivative is again positive, since it is $q\sum u_i^{q-1}\partial_\beta p_{h,i}$. Therefore the unique worst $T_h$ is **0.775** for every $q>1$.

## 3. A single sign change settles the entire interval of orders

For fixed inputs define the difference of call functions
$$
K(t)=\sum_i\pi_i[(v_i-t)_+-(u_i-t)_+].
$$
The equal means allow replacing each $(x-t)_+$ by $(t-x)_+$. Up to $\min(u_1,u_2)$ the only possible warm put contribution comes from state 3. It is covered by the colder state 3 with the same weight. Thus $K\ge0$ there, strictly on an interval since $v_3<u_3$. Above $\max(u_1,u_2)$ we also have $K\ge0$.

Between those endpoints the warmer distribution has just one active call. If $v_1<u_1$, then $T(z_N)<T(z_V)<0$ and $v_2>u_2>u_1$. The colder state 2 covers that call. If both $v_1\ge u_1$ and $v_2\ge u_2$, coverage is immediate. If $v_2<u_2$, then $T(z_V)>1$ and $v_1>u_1$. When $v_1\ge u_2$ the colder state 1 covers the active warm call because $\pi_1\ge\pi_2$.

Consequently we need only consider the **hazard**
$$
v_1<u_2,\qquad v_2<u_2 .
$$
It requires $0<r$ with $T(z_V)>1$. For $r\le1/8$, substituting $m=0,p=1.45,z=1.366,r=1/8$ bounds $T(z_V)$ from above by a number less than one. This handles arbitrarily late finite times analytically.

In the hazard we have $u_1<v_1<u_2$ and
$$
\frac{u_2-v_2}{v_1-u_1}=L\frac{T(z_V)-1}{T(z_V)}<1,
$$
since $T(z_V)<1.366$ and $L<1.016$. Thus $u_1<v_2<u_2$ as well. On $[u_1,\max(v_1,v_2)]$ the remaining cold call weight is at least $\pi_2$. Hence $K$ is nonincreasing there, and on $(\max(v_1,v_2),u_2)$ it is strictly negative. Its only sign change is from positive to negative, allowing a zero interval.

The integral representation of a power gives
$$
F_q(p_c)-F_q(p_h)=\int_0^\infty t^{q-2}K(t)\,dt .
$$
Indeed the integral with a single call $(x-t)_+$ equals $x^q/[q(q-1)]$. Outside the hazard this proves strict positivity. Inside, choose a sign separator $t_0>0$. For $1<q<Q$, multiplying the integrand at $Q$ by $(t/t_0)^{q-Q}$ strictly increases the integral, since both strict signs occur on intervals of positive length. Thus nonnegativity at $Q$ gives strict positivity at all smaller orders. A zero at $Q$ implies strict negativity for all larger orders. A proof at **one** order now suffices for a whole interval.

## 4. Reducing eight dimensions to two

Set $T_h=0.775$ and work on $1/8\le r\le1$. Normalize the moment gap by the positive factor $\pi_1 u_2^q$:
$$
G=\frac{\sum_i\pi_i(v_i^q-u_i^q)}{\pi_1u_2^q}.
$$
In [proof.cpp](proof.cpp) the map from seven unit variables to the physical inputs is
$$
\begin{aligned}
e&=(1+2X_0)/20,& B_{13}&=(201+2X_5)/200,& d&=0.5+(B_{13}-0.5)X_1,\\
T_c&=(5+2X_2)/20,& T_b&=9.5+X_3,& B_{12}&=1.5+X_4,\\
B_{23}&=9.5+X_6,&r&=X_7.
\end{aligned}
$$
This parametrization covers the barrier constraint exactly. Let $h$ and $w$ denote the evolved chords $N$ and $V$ with $r^\alpha$ factored out and with coordinates multiplied by $(1,L,M)$. Then $u=1+Zr^\alpha h$, $v=1+Zr^\alpha(h+w)$. Set $s=Zr^\alpha/(1+Zr^\alpha h_2)$. The coefficients in the code's returned structure are, in order,
$$
h_2-h_1-w_1,\quad -w_2,\quad h_2-h_1,\quad h_2-h_3,\quad h_2-h_3-w_3,\quad L,\quad M,\quad s .
$$
With the first five denoted by $a',b',c',e',f'$ this gives
$$
G=(1-sa')^q-(1-sc')^q+
\frac{(1-sb')^q-1}{L}+\frac{(1-sf')^q-(1-se')^q}{M}.
$$
The hazard requires $a',b'>0$. The clip $0\le h_2\le1$ follows from $R_N<1/3$, $L<1.016$, $T(z_N)>-3/8$ and the sum of the scaled modal amplitudes being at most $R_N$. Every true power base is positive by positivity of the Markov evolution.

The C++ check treats **all** orders in the closed strip
$$
\mathcal Q=208+[591749,591750]/2^{20}
$$
at once. It certifies the following alternative for each point and each order in the strip. Either $G>0$, or the point lies in the rectangle below, or a point in that rectangle has a strictly smaller $G$ at the same order.
$$
\mathcal R:\quad (X_0,\ldots,X_5)=(1,1,0,0,1,1),\quad
X_6\in[363,366]/512,\qquad r\in[2545,2548]/8192 .
$$

Here is the induction used by the computation.

1. A box contained in $\mathcal R$ needs no reduction. A box excluded from the hazard has strict positivity by §3.
2. Intersect natural interval evaluations with the value at the box center plus the symmetric error $\sum_i\rho_i\sup|\partial_i|$, where $\rho_i$ bounds the distance to each coordinate of the center. The line segment stays in the box. The center uses the same order strip. A strictly positive lower bound suffices.
3. When a partial derivative has a strict sign throughout the box, move that coordinate to its minimizing endpoint. Every point off the resulting face has a strictly better point on it. Multiple such projections are valid because all signs were tested on the whole box. Recurse on the face.
4. Otherwise bisect a nonconstant coordinate, cover both closed halves and require both calls to succeed. The split heuristic affects speed only. A depth or node limit, arithmetic error or unresolved leaf aborts the certificate.

On $\mathcal R$ a separate second-order interval calculation in $(B_{23},r)$ checks
$$
\nabla^2G \succeq \mu I,\qquad \mu=1/1024,\qquad
0<G_{11},G_{22}<4096.
$$
It tests the leading minor and determinant after subtracting $\mu I$. The change from $X_6$ to $B_{23}$ is a translation. The first run resolved the entire rectangle in one such test. It visited 119,860 reduction nodes, with 11,115 projections, 54,354 positive leaves and 19 rectangle leaves.

## 5. Resolving the contact

[point.py](point.py) uses [the original packet’s spectral evaluation](../physics/certify.py), an alternative to the slope formulas in the global calculation. It works directly with the generator restricted to the first two coordinates. It evaluates the same normalized moment gap, using exact decimal center
$$
z_0=(10.2115377667033283728773426174,\ 0.310825897140421252534569254386).
$$
The center came from numerical optimization. No convergence property of that search is needed. Write $q_-,q_+$ for the two decimal endpoints in §1. Both are inside $\mathcal Q$. At $q_-$ bound each first partial at the center by the symmetric difference with step $h=10^{-22}$ and an error interval $[-4096h/2,4096h/2]$. Taylor's theorem and the two pure derivative bounds suffice. The shifted points stay inside $\mathcal R$. Strong convexity and completion of the square give, for all $z\in\mathcal R$,
$$
G(q_-,z)\ge G(q_-,z_0)-\frac{\|\nabla G(q_-,z_0)\|^2}{2\mu}>1.09\cdot 10^{-27}.
$$
At $q_+$ the center itself gives $G(q_+,z_0)<-1.20\cdot 10^{-27}$. Section 4 extends the **sign** at $q_-$ to the entire box. Section 3 extends this conclusion to all smaller orders above one, including late times. Section 2 extends the comparison to all allowed warm temperatures.

The minimum of $G$ on $\mathcal R$ varies continuously with order by compactness and continuity. It vanishes somewhere between $q_-$ and $q_+$. At a zero, §4 implies nonnegativity everywhere and forces every equality into $\mathcal R$ at the minimizing warm temperature. By strict convexity the minimizer in the rectangle is unique. Section 3 at this minimizer excludes every higher order, and §3 at every point proves strict positivity at each lower order. Thus this zero is $q_*$.

Finally, strong convexity at the constrained minimum $z_*$ gives
$$
\mu\|z_0-z_*\|^2 \le 2G(q_*,z_0)<\mu(10^{-10})^2,
$$
using the first-order variational inequality even if the minimum were on the boundary. The right inequality is checked over the entire decimal bracket at $z_0$. This puts $z_*$ in the interior of $\mathcal R$ and gives the stated intervals after converting $r$ to time. Equivalently, $G=G_{B_{23}}=G_r=0$ has a unique solution on $\mathcal Q\times\mathcal R$. A stationary point of the strictly convex function on that rectangle must minimize it.

## 6. Arithmetic and limitations

This is a computer-assisted proof. Its verification requires the mathematical reductions, the two implementations, and ordinary trusted compiler, interpreter and floating-point behavior. It has no proof-assistant kernel.

- The C++17 replay assumes IEEE 754 binary64, gradual underflow, nearest rounding of the four basic operations and square root, no excess precision, contraction or reassociation. Each computed endpoint is widened by one representable neighbor. Format and rounding guards run on startup. The optional second build substitutes the standard library's nextafter for bit stepping.
- The exponential uses a degree-15 Taylor polynomial at $|x|/64\le1/2$, an upper remainder $2^{-58}$, six squarings and, when needed, a reciprocal. The logarithm uses $a=(1-\sqrt[4]{r})/(1+\sqrt[4]{r})$ and $-8\operatorname{atanh}(a)$ through degree 39. The absolute remainder is at most $8|a|^{41}/[41(1-a^2)]<2^{-60}$ on the guarded interval. The rational tail tests are in the Python replay.
- Integer powers use squaring. Repeated square roots give the 20 binary fractional digits of the lower endpoint of the strip. The last factor for the remaining exponent is enclosed between 1 and the last root in either order. Derivatives use the enclosing intervals for $q x^{q-1}$ and $q(q-1)x^{q-2}$.
- The local calculation uses [55-digit decimal intervals](../physics/intervals.py) with directed basic operations and one-neighbor widening for correctly rounded nearest exponential, logarithm and square root. The rational scalar checks use fractions. All decimal endpoints in the theorem are outward bounds.
- The proof uses a common prefactor, a fixed zero of energy, the particular intervals in §1 and **non-strict** barrier constraints. It makes no claim about rounding probabilities, arbitrary three-state chains, or a reversal for the paper's exact printed tuple. The model's parameter uncertainty is far larger than the numerical tolerance.
