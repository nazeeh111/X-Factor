# Four versus five thermal levels

**Claim.** Under the [four-state question's conventions](question.md), extended to every ordered triple of $n$ levels, every $n\ge5$ admits distinct energies with hot and cold ratios $h=1/10,\ c=3/20$, triplet margin $m>0.001$ and gain $G>0.014$. The [four-level theorem](../limits/results/physics/paper-08/report.md) excludes even positive gain under strict signs at this $h$ for four levels. No limit on the energy span is imposed here.

The construction is post-trial. Its slow eigenvector is prescribed. There is no reliance on rounding a small eigenvalue gap, and the five-level example can be checked entirely in rational arithmetic.

## The model and the sign of the slow mode

Set $0=x_1<x_2<\cdots<x_n$, $q_i=\exp(-x_i)$ and take positive symmetric conductances $d_{ij}$. The off-diagonal rates of the column generator are $q_i d_{ij}$. The negative transpose acts on observables by

$$
(Lf)_i=\sum_{j\ne i}q_j d_{ij}(f_i-f_j).
$$

Write $Z(t)=\sum_i q_i^t$ and $b(t)=\sum_i q_i^t f_i/Z(t)$ for a simple slow mode. We compare $G=1-|b(h)|/|b(c)|$. Only the late-time mode is tested.

For each $i<j<k$ put $z=q_j/q_i,\ A=d_{ij},\ B=d_{ik},\ D=d_{jk}$. On dividing the triplet residual by $q_i$, its low and high formulas are

$$
R_l=z(D-B),\qquad R_h=(1-z)(A-B)+(z+q_k/(2q_i))(D-B).
$$

Use the high formula when $B+zD>(1+z)A$, low on the reversed inequality and the smaller at equality. Divide by $\max(A,B,zD)$ before taking the minimum over triples. If the applicable sign is positive then $D>B$. Otherwise the low formula fails and the high branch would require $A\le B$, also impossible.

To see which mode we are constructing, use the $q$-weighted inner product. For $i=2,\ldots,n$ let $u_i$ be one on the preceding indices, $-\sum_{a<i}q_a/q_i$ at $i$ and zero elsewhere. These are an orthogonal basis of the centered space. For $i<j$ the bilinear form $\langle u_i,L u_j\rangle_q$ is

$$
\sum_{k\ge j}q_k(1-u_j(k))\sum_{a<i}q_a(d_{ak}-d_{ik})<0.
$$

This follows by expanding the edge sum. It extends the [three-contrast calculation](../limits/results/physics/paper-08/evidence/reduction.md). The matrix in the normalized basis is symmetric with strictly negative off-diagonals. Taking absolute values of coordinates strictly lowers the Rayleigh quotient for mixed signs. A nonnegative minimizer cannot have a zero coordinate by its eigenvalue equation. Two minimizing eigenvectors therefore cannot be orthogonal. The slow mode is simple and its coordinates can all be chosen positive. Conversely, a centered eigenvector with all these coordinates positive must be this mode by orthogonality.

## A construction with only two unknown edges

Write $r=q_2,\ s=q_3,\ U=\sum_{k\ge4} q_k$. Set
$$
f_1=1,\qquad f_2=v=(-1+as+b_* U)/r,\qquad f_3=-a,\qquad f_k=-b_*\ \ (k\ge4)
$$
for $a,b_*>0$. This enforces centering. Set $d_{23}=3$ and choose
$$
d_{1k}=1,\quad d_{2k}=E,\quad d_{3k}=F\quad(k\ge4),\qquad
d_{jk}=2^j/q_j\quad(4\le j<k).
$$

All rows with $k\ge4$ require the same eigenvalue

$$
\lambda=1+r+s+U-\frac{r(E-1)(-b_*-v)+s(F-1)(a-b_*)}{b_*}.
$$

Rows two and three specify the missing edges

$$
d_{12}=\frac{(\lambda-EU)v-3s(v+a)-EU b_*}{v-1},
\qquad
d_{13}=\frac{-a\lambda+3r(a+v)+FU(a-b_*)}{-a-1}.
$$

The first row follows since the weighted sum of the residuals vanishes. In both applications $v<0$, so all contrast coordinates are positive. Indeed $\sum_{j<i}q_j f_j=-\sum_{j\ge i}q_j f_j>0$ for $i\ge2$. After checking the signs, this proves the desired eigenvalue is slow.

## Uniform margins

Put $k=n-3\ge2$. Specify twentieth roots of the bath weights by

$$
q_2^{1/20}=R=0.999995,\qquad q_3^{1/20}=S=0.988,\qquad
q_{3+j}^{1/20}=(2/k)^{1/3}\left(0.650-0.001\frac{j-1}{k-1}\right)\quad(1\le j\le k).
$$

Use exact decimals $a=0.3767,\ b_*=0.00161,\ E=1.0013,\ F=1.006$. The weights decrease strictly. They obey

$$
0<U\le2(0.650)^{20}<0.0004,\quad
T_2=\sum_{i\ge4}q_i^{2/20}\ge 2(0.649)^2,\quad
T_3=\sum_{i\ge4}q_i^{3/20}\le 2(0.650)^3.
$$

The first bound uses $(2/k)^{20/3}\le 2/k$, the second uses $(2/k)^{2/3}\ge 2/k$. The eigenvalue is affine in $U$ with slope $E$, so $d_{12}$ is a ratio of two affine functions with denominator of fixed sign. The entry $d_{13}$ is affine. Evaluating both ends of $[0,0.0004]$ gives

$$
-0.704178<v<-0.704176,\quad 0.010<d_{12}<0.011,\quad 1.020<d_{13}<1.021.
$$

These bounds also yield the following triplet checks. Here $\ell$ is any level at least four.

| Indices | Branch | Lower bound after normalization |
|---|---|---:|
| $1,2,3$ | high | $0.5$ |
| $1,2,\ell$ | high | $0.00119$ |
| $1,3,\ell$ | low | $0.004$ |
| $2,3,\ell$ | low | $0.00122$ |
| $i,j,\ell$ with $j\ge4$ | high | $0.5$ |

For the last row $A=B$ and $zD=2^j/q_i\ge 2A$, so even $z(D-B)$ gives at least half the denominator. The other four rows use $r>0.9999$, $0.785<s<0.786$ and direct substitution. The [exact check](check.py) gives rational bounds and verifies all ten triples for five states from the original rates.

Finally put
$$
P_i(T)=\frac{-1-R^i v+S^i a+b_* T}{1+R^i+S^i+T}\quad (i=2,3).
$$
Each decreases in $T$ to $b_*>0$ because its value at zero exceeds $b_*$. Substituting the bounds for $T_i$ and $v$ gives
$$
|b(h)|=P_2(T_2)<0.01918031,\qquad |b(c)|=P_3(T_3)>0.01945279.
$$
Their ratio is less than $0.986$. The construction does not impose uniform bounds on individual rates or energies as $n$ grows.
