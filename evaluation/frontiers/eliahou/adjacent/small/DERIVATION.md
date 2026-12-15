# Independent argument before inspection

I obtain both claims by pairing each coordinate fibre with its reverse.

Let the other left primitives be $a_1,\ldots,a_n$, put $a_i=m h_i+d_i$ with $h_i\ge1$ and $0<d_i<m$, and let $T=\langle m,a_1,\ldots,a_n\rangle$. Every left member of $S$ is in $T$ by induction on positive summands. Every member of $T$ lies in $S$. A right member $c\le x<c+m$ is decomposable in $S$ exactly when it lies in $T$, since both positive summands must be below $c$, and no generator of $T$ is in the right interval.

For each reachable residue choose a nonnegative exponent vector $v$ minimizing the tuple
$$
(W(v),\delta(v),v_1,\ldots,v_n),\qquad W(v)=\sum_i v_i a_i,\quad \delta(v)=\sum_i v_i d_i
$$
in lexicographic order. Minima exist by well-ordering and finite dimension. Any multiple of $m$ can be dropped when minimizing the weight in its residue. Keep just those representatives with $W(v)<c+m$, and call their set $A$. It is a finite order ideal. Replacing any subvector by a lexicographically smaller candidate in its residue improves the full vector, and weights do not increase under taking subvectors. In each represented residue, a point of $T$ is precisely the minimum plus a nonnegative multiple of $m$. Consequently
$$
D=|A|,\qquad L=\sum_{v\in A}(q-F(v)),\qquad F(v)=\left\lfloor\frac{W(v)+\rho}m\right\rfloor\le q.
$$
The $0$ vector contributes $q$ to $L$ and one right decomposable. The choice of floor is safe also for $W=c$ and $W=c+m-1$.

Fix a coordinate $i$ and fix all other coordinates. Its nonempty fibre is $0\le t\le M$. If the weight at $t=0$ is $x$, then
$$
F(t)+\left\lfloor\frac{(M-t)a_i}m\right\rfloor
\le \left\lfloor\frac{x+Ma_i+\rho}m\right\rfloor\le q.
$$
Pairing by reversal and summing over fibres yields $L\ge\sum_{v\in A}\lfloor v_i a_i/m\rfloor$. In particular,
$$
nL\ge \sum_{v\in A}\sum_i\left\lfloor\frac{v_i a_i}m\right\rfloor.
$$

For any $v\in A$ with $v_i>0$ and $i\ne j$, the final step from $v-e_i$ to $v$ cannot wrap the residue. If it did, $r=\delta(v)\bmod m<d_i$, $\delta(v)\ge m+r$, and $\sum v_i\ge2$. Thus $W(v)\ge3m+r$. The hypothesis supplies a same-residue choice with no larger weight and strictly smaller $\delta$, impossible even at equality. This holds for every subvector. Taking all exceptional copies first and then all remaining copies proves
$$
\left\lfloor\frac{\delta(v)}m\right\rfloor=\left\lfloor\frac{v_jd_j}m\right\rfloor
=\sum_i\left\lfloor\frac{v_i d_i}m\right\rfloor,
$$
where the final equality also follows by superadditivity of floors and nonnegativity. Hence $nL\ge\sum_{v\in A}\lfloor W(v)/m\rfloor$. Passing from this last floor to $F$ costs at most one in each distinct residue $m-\rho,\ldots,m-1$, for a total at most $\rho$. Since $qD-L=\sum_A F$, this is exactly $(n+1)L-qD+\rho\ge0$.

For target 1, primitivity forces $m>k$ since otherwise $m+k$ is a sum of copies of $m$ and $m+1$. Take the exceptional primitive to be $b$. For each $0\le r<k\le4$, $r$ copies of $m+1$ suffice. There is no depth bound. For an infinite family take $m\ge6$ and $S=\langle m,m+1,m+4,m+5\rangle$ with $m$ large enough that $c>m+5$. No interval $[tm,t(m+5)]$ with $5t<m-1$ contains $(t+1)m-1$, which lies in no other interval either. This gives unbounded depth as $m$ grows. A family with more primitives or no step one should be tested for scope.

This proof needs just the particular chosen order ideal with no carry between coordinate blocks. It does not imply that the hypotheses are necessary, nor that all Eliahou numbers are nonnegative.
