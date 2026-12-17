# Heating throughout the physical rounding region

This is a further deduction from the hypotheses in §5 of packet `53a528b3208381135e2ad2817fb1071199ff80454780f116c95a9232de77aa0f`. It was developed during independent review. The packet itself concludes strict ordering of the slow weights over this region. No priority is claimed.

**Claim.** In the [Lu–Raz Fig. 4 model](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/) with common attempt rate, assume $E_1=0$, half a unit of the last displayed digit for every other input and $B_{ij}\ge\max(E_i,E_j)$. For every admissible parameter choice and every finite $\tau\ge0$,

$$
D_{\rm KL}(p_c(\tau)\Vert\pi) >
\frac{27098}{26825}\,D_{\rm KL}(p_h(\tau)\Vert\pi)
>1.01\,D_{\rm KL}(p_h(\tau)\Vert\pi).
$$

Here $\pi$ is the bath equilibrium. The independent script [rounding_proof.py](rounding_proof.py) certifies the scalar inequalities below with rational arithmetic. Run `python3 -B -S rounding_proof.py`. It bounds each exponential of a positive rational by the degree-40 Taylor sum and that sum plus the next term times $1/(1-t/42)$ for argument $t<42$. It uses reciprocal bounds for negative arguments.

## 1. The two Gibbs chords

Write $e=E_2\in[.05,.15]$, $d=E_3\in[.5,1.015]$. The upper limit on $d$ follows from $B_{13}\le1.015$. The intervals for $(B_{12},B_{13},B_{23})$ are $[1.5,2.5]$, $[1.005,1.015]$, $[9.5,10.5]$. Those for $(T_b,T_c,T_h)$ are $[9.5,10.5]$, $[.25,.35]$, $[.775,.785]$.

Set $N=\pi(T_h)-\pi$ and $V=\pi(T_c)-\pi(T_h)$. Each chord $J$ has form $R_J x(z_J)$, where $R_J=-J_3>0$, $x(z)=(z,1-z,-1)$. For increasing inverse temperature $\beta$, its slope $z_J$ is the average of

$$
\frac{\partial_\beta\pi_1}{-\partial_\beta\pi_3}
=\frac{e\exp[(d-e)\beta]+d}{d+(d-e)\exp(-e\beta)}
$$

with weights $-\partial_\beta\pi_3>0$. This function is strictly increasing, so $0<z_N<z_V$ and $z_V$ is maximized over temperatures at $a=1/T_h=1/.775$, $b=1/T_c=4$.

Put $h=\exp(-ae)$, $c=\exp(-be)$, $g=\exp(-ad)$ and $B=\exp(-bd)$. Then

$$
z_V=\frac{h-c+g-B}{g-B+gc-Bh}.
$$

For these $a,b$ the numerator increases with $e$ since $bc-ah>0$ even at $e=.15$ after dividing by $h$. The positive denominator decreases since $gc>Bh$ and $b>a$. For fixed $e$, the derivative with respect to $d$ has the sign of

$$
a(1+c)-b(1+h)\exp[-(b-a)d]-(b-a)\exp(-bd).
$$

This expression increases, so the maximum is attained at one of the two $d$ endpoints. At $e=.15$, $d=.5,1.015$ the slopes are approximately $1.17475469,1.36553003$. Hence $z_V<1.366$.

Now allow the full temperature ranges again and use the same definitions of $a,b,h,c,g,B$. Put $\omega=B/g$. We have $.26<g<.54$, $c>.54$ and $\omega<.46$. Thus $\pi_3(T_h)>.26/(2+.26)=13/113$ and

$$
\frac{\pi_3(T_c)}{\pi_3(T_h)}
=\frac{\omega(1+h+g)}{1+c+\omega g}<\frac23,
$$

since $\omega[3(1+h)+g]<.46(6+.54)<2(1+.54)$. As $\pi_3(T_b)<1/3$, this gives $R_V/R_N>13/74$.

## 2. Locating both decay directions

Take $H=-R$ on zero-sum vectors in the column convention of [Lu and Raz, Eqs. 2–4](https://www.pnas.org/doi/pdf/10.1073/pnas.1701264114). Write $A,B,C$ for the conductances $\exp(-B_{ij}/T_b)$ in edge order $12,13,23$, and $L=\exp(e/T_b)$, $M=\exp(d/T_b)$. Taking a determinant in the first two coordinates gives

$$
Q(z)=\det(x(z),Hx(z))=A[(1-z)L-z]+B(z-1)(z+M)+Cz[(1-z)L+M].
$$

The leading coefficient $B-CL$ is positive because $B_{13}<B_{23}-e$. Also $Q(0)=AL-BM<0$ since $B_{12}-e>B_{13}-d$. At $z=1.45$, using $L\ge1$, $M\le M_*=\exp(1.015/9.5)$, one obtains

$$
Q(z)\le \exp(-2.5/9.5)(1-2z)+\exp(-1.005/10.5)(z-1)(z+M_*)+
\exp(-9.5/10.5)z(1-z+M_*)<-.0235.
$$

The script checks this upper bound, whose value is about $-.02354408$.

The two real roots satisfy $z_-<0<1.45<z_+$. Their vectors $x_-,x_+$ are eigenvectors of $H$ with distinct eigenvalues. If the restriction were scalar, $Q$ would vanish identically. Both $N$ and $V$ have positive coefficients in this basis, because

$$
R_Jx(z_J)=
\frac{R_J}{z_+-z_-}\left[(z_+-z_J)x_-+(z_J-z_-)x_+\right].
$$

The ratio of the $V$ coefficient to the $N$ coefficient is larger than

$$
\eta=\frac{13}{74}\left(1-\frac{1.366}{1.45}\right)=\frac{273}{26825}
$$

on each eigenvector. For $x_-$ use $0<z_N<z_V<1.366$, $z_+>1.45$. For $x_+$ use $z_V>z_N$. Evolution multiplies each coefficient by a positive exponential and preserves these ratios.

## 3. Relative entropy is strictly ordered

Write $u=x_-/\pi$, $v=x_+/\pi$, componentwise. They have mean zero and are orthogonal with weights $\pi$ by detailed balance. Their signs are $(-,+,-)$ and $(+,-,-)$. Both attain a strict minimum at index 3. Indeed $\sum_i\pi_i(u_i-u_3)v_i=0$ forces $u_1>u_3$, and interchanging $u,v$ gives $v_2>v_3$.

At a finite time let $z=p_h/\pi-1$ and $w=(p_c-p_h)/\pi$. By §2 both $z$ and $w-\eta z$ are positive linear combinations of $u,v$. Thus $z_3$ is minimal. For $0\le t\le1$ all denominators below are positive, and

$$
\sum_i\frac{\pi_i u_i v_i}{1+t z_i}\ge0
$$

because $\sum_i\pi_i u_iv_i=0$, the signs of $u_iv_i$ are $(-,-,+)$, and the largest reciprocal denominator is at index 3. The two analogous sums with $u_i^2,v_i^2$ are strictly positive. Expanding in this basis yields

$$
\sum_i\frac{\pi_i(w_i-\eta z_i)z_i}{1+t z_i}>0 .
$$

Integrating over $t$ and applying the supporting hyperplane inequality for relative entropy at $p_h$ gives

$$
D_c-D_h\ge\sum_i\pi_i w_i\log(1+z_i)>
\eta\sum_i\pi_i z_i\log(1+z_i)
=\eta[D_h+D_{\rm KL}(\pi\Vert p_h)].
$$

This proves the claim. The strict conclusion is for finite times. Both distances vanish at equilibrium. The argument uses the logarithm and does not imply analogous ordering for every convex divergence. The counterexample in §4 of the packet still has a transient reversal for its hinge-plus-quadratic cost.
