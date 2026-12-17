# A bounded near-relation forced by a negative Eliahou number

Take the hypotheses in the question, set $d=a-m$, $\rho=qm-c$, and put $r=d-1$. No restriction on the gcd or on $\rho$ is used. I first derive necessary conditions for a counterexample. In particular, **gaps 1 and 2 are impossible at every depth**, and for $3\le d\le 6$ the conditions reduce the entire question to a finite check.

## 1. An array of representatives

In $\langle m,a,b\rangle$ choose the least value in each available residue modulo $m$, breaking ties between representations by least coefficient of $b$. The chosen representations have no $m$ term. Retain just those $ia+jb<c+m$ and write $I$ for their index pairs. This is a downset, since any improvement of a subrepresentation improves the full representation, including in the tie rule. The values are distinct modulo $m$. No value has shifted residue $-1$ modulo $m$ after adding $\rho$, since it would be congruent to $c-1$ and at most $c-1$, making $c-1$ representable. The all-zero pair is present.

Write $n_j$ for row length and $J_i$ for the last row in column $i$ (both indexed from zero, so a row ends at $n_j-1$). Put
$$
U_i=\rho+di,\quad h_{ij}=\left\lfloor (U_i+jb)/m\right\rfloor,\quad
R_{ij}=U_i+jb-mh_{ij}.
$$
Then $D=|I|$ and $L=\sum_I(q-i-h_{ij})$. Indeed in each retained residue, adding multiples of $m$ gives exactly one element of the generated monoid in $[c,c+m)$, with $q-i-h_{ij}$ elements below $c$. All generated elements of this interval are decomposable since the generators are below $c$. Conversely a decomposition there uses only positive summands below $c$, hence is generated.

Thus, with $k=J_i-j$ in the column of each cell,
$$
E=\rho+\sum_I A_{ij}+\sum_I B_{ij},
\quad A_{ij}=q+1-n_j-h_{ij},\quad B_{ij}=q-i-h_{ij}-h_{ik}.
$$
This follows by reversing each column and summing $n_j-1$ in place of $2i$ along each row. All $A_{ij}\ge0$ by applying the cutoff at the row end and monotonicity of $h$.

## 2. Account for every negative unit

A label $(j,p)$ has $s=pm-jb>0$. If $B_{ij}=-z<0$, take $z$ ordered pairs of labels $(j,p),(k,p')$, called tokens, with
$$
p=h_{ij}-v,\quad p'=h_{ik}-(z-1-v),\quad 0\le v< z.
$$
In fact $p+p'=q+1-i$, $s,s'\le U_i$, and
$$
s+s'=(q+1-i)m-J_i b>U_i
$$
by the cutoff at $(i,J_i)$. Hence $s,s'>0$. The labels determine the token uniquely since they determine $i$, then the cell and $v$.

If $s>di$, then $0\le U_i-s<\rho<m$, so $p=h_{ij}$ and the token uses the distinct slot $R_{ij}$ among $0,\ldots,\rho-1$. Such tokens are called paid. Let $P$ count them. Call all remaining tokens excess and denote their count by $N$. Thus
$$
E=(\rho-P)+\sum A_{ij}+\sum\max(B_{ij},0)-N.\tag{1}
$$

For an excess token, $0<s\le di$. Its first label is **active** in the following sense:
$$
t=\lceil s/d\rceil,\quad (t,j)\in I,\quad 1\le\delta=dt-s\le d-1 .
$$
Indeed $t\le i$, and $ta+jb=(t+p)m+\delta$ cannot have residue zero. Active labels are determined by $\delta$, by distinctness of the residues and then uniqueness of $p$. So at most $r$ exist.

The second label of every excess token has $s'>\rho$, since $s+s'>U_i$. Call a label $(k,p')$ **late** if
$$
s'>\rho,\quad w=\lceil (s'-\rho)/d\rceil,\quad(w,k)\in I.
$$
These conditions hold here since $s'\le U_i$. For any late label, $0\le\eta=\rho+dw-s'\le d-2$, since $\eta=d-1$ would give shifted residue $-1$ at $(w-1,k)$. Distinct late labels have distinct $\eta$, by the same uniqueness argument at $(w,k)$. In particular $N\le r^2$. The sum of $w$ over all late labels is at most $\sum A_{ij}$: each increases the row's floor at index $w$, contributing one to $h_{n_k-1,k}-h_{u,k}$ at every $u<w$. Different labels count distinct threshold crossings even when they occur at the same step.

## 3. A collision and a bound on its size

Suppose $E<0$. Equation (1) gives $N>\sum w$. Map an excess token to its second label and $\ell=i-t$. Then
$$
0\le d\ell+\delta=di-s<s'-\rho\le dw,
$$
so $0\le\ell<w$. Two tokens use the same slot. Their distinct first labels therefore have the same integer
$$
p+t=q+1-p'-\ell .
$$
For $d=1,2$ there are never two active labels. For larger $d$, write their corresponding active cells as $(t,j)$ and $(t-T,j+H)$, ordering them by increasing second coordinate. This notation is valid with $T\ge H\ge1$: their values differ by a nonzero integer $\epsilon$ of absolute value at most $d-2$, and $b>a>d$. We have forced
$$
Hb=Ta+\epsilon,\qquad 1\le |\epsilon|\le d-2.\tag{2}
$$

Here is a uniform bound on $t$ for any active label used in an excess token. Set $u=\lfloor t/2\rfloor$. For each column $t-u\le i<t$ in this label's row consider the potential token with first label $(j,p)$ there. At most one can occur and it would be paid. If $U_i<s$, use one unit of $A_{ij}$, since $h_{ij}<p\le h_{n_j-1,j}$. Otherwise $U_i-s\in[0,\rho)$, and if the token is absent this is an unused slot among the $\rho$ slots. Thus the number absent is bounded by $\sum A_{ij}+\rho-P$.

Of the tokens present, those with a late partner together with all excess tokens of this first label number at most $r$ by uniqueness of a token from its labels. For other partners $s'\le\rho$, and
$$
0\le\rho-s'<s-di\le du.
$$
There are at most $d$ such partners. In row $k$ of each partner, the numbers $\rho-s'+dv$ for $0\le v\le u$ include a value in $[du,du+d)$, and all corresponding cells belong to $I$ since $i\ge u$. These integers are distinct for distinct partners by residue uniqueness, then uniqueness of $p'$. By (1), if $N_j^*$ denotes the excess count with this fixed first label,
$$
u < N+r+d-N_j^*\le (r-1)r+r+d=d^2-d+1.
$$
Consequently $t\le 2d^2-2d+1$, in particular $T\le 60$.

## 4. A tighter count, needed to make the check small

Let $X$ be the set of first labels actually used in excess tokens, $n=|X|\le r$. For $x\in X$ write $t_x=t$, and $f_x$ for the number of **all** tokens with first label $x$. Then
$$
\sum_{x\in X}(f_x-t_x)>0,\quad
 f_x-t_x\le r,\quad
 f_x(f_x+1)/2\le d t_x + nr-1. \tag{3}
$$

For the first inequality apply the missing-slot argument above now to **all** $0\le i<t_x$. A missing paid token with $U_i<s$ uses a unit of $A_{ij}$ corresponding to its own threshold $p$. Different thresholds are counted separately in $h_{n_j-1,j}-h_{ij}$. Otherwise it uses the unused residue $U_i-s<\rho$. A residue cannot recur by uniqueness of the cell and the fact that $p=h_{ij}$ in this case. The total number missing is at most $\sum A_{ij}+\rho-P<N$ by (1). There are $N$ tokens with these first labels at $i\ge t_x$, proving the first inequality. The second follows from at most $r$ late partners at $i\ge t_x$.

For the third, fix $x$. For each of its tokens, let $w$ equal the partner's late crossing index or zero if $s'\le\rho$. The integers
$$
\rho+dv-s' \qquad (w\le v\le i)
$$
belong to $[0,s)$ since $s+s'>U_i$. They are distinct across all these tokens: they are shifted residues modulo $m$ of cells $(v,k)$, so equality forces the same cell, then the same $p'$, hence the same partner and token. Therefore $\sum(i+1-w)\le s\le dt_x$. The $i$ indices are distinct for a fixed first label and $\sum w\le \sum A_{ij}<N\le nr$, proving (3).

## 5. Bounds for a complete enumeration

Use the collision from (2). Put $K=dT+\epsilon>0$, so $Hb=Tm+K$ and
$$
dHb=Ka-\epsilon m.
$$
If $\epsilon>0$, then $(K,0)$ is excluded from $I$ since $dHb$ is smaller in that residue. Thus $n_0\le K$ and $A_{00}=q+1-n_0<r^2$. If $\epsilon<0$, then $(0,dH)$ is excluded by the reverse comparison and $J_0<dH$. Also $B_{00}=q-h_{0,J_0}\ge0$ is less than $r^2$ by (1), with
$h_{0,J_0}<1+dT+dK/m$. Since $m\ge t+1>T$ by the downset property, $dK/m<d^2$ in this case. Hence in both cases
$$
q\le Q=dT+d^2+r^2,\qquad J_0\le J=dH+d+r^2.
$$
For the second bound when $\epsilon>0$, use $J_0<(q+1)m/b\le(K+r^2)H/T$.

From the first tied cell we have $dt-\delta=pm-jb$ and
$$
S=(dt-\delta)H+jK=zm,\qquad z=pH-jT>0.
$$
Since at least one residue is absent, the union of the two rectangles down to the tied cells forces
$$
m\ge M=(t+1)(j+1)+(t-T+1)H+1.
$$
Consequently enumerate $1\le H\le T<t\le 2d^2-2d+1$, $0\le j\le J-H$, $\epsilon$ as in (2), $\delta,\delta+\epsilon$ in $[1,r]$, then positive $z\equiv-jT\pmod H$ with $zM\le S$. Keep integral $m=S/z$ and integral $b=(Ta+\epsilon)/H>a$. The resulting triples, checked at all eligible conductors up to $Qm$, suffice.

A useful filter applies (3). For each $1\le u\le r$, within
$$
1\le x\le 2d^2-2d+1,\quad 0\le y\le J,\quad xa+yb<(Q+1)m,
$$
find the least value satisfying $dx+yb\equiv u\pmod m$, $dx-u>0$, breaking ties by smallest $y$. Every actual active cell used by an excess token is retained, since the restricted comparison includes that cell and cannot beat its global minimum. Write $n'$ for the number retained. Thus $n'\ge n$. Require that the tied cells survived. For each retained cell of first coordinate $x$, define $g(x,n')$ as the smaller of $r$ and $v-x$ for the largest nonnegative integer $v$ with $v(v+1)/2\le dx+n'r-1$. Require the sum of the two tied cells' $g$ plus the positive parts of all others' $g$ to be positive. This is necessary by (3) even when some of the retained cells are extraneous. The preliminary version using $n'=r$ and giving each of the $r-2$ optional cells contribution $r$ is also safe.

## 6. Sweep and status

The interim implementation is in evidence/search.cpp. Compile in a fresh directory containing evidence/ with
```
c++ -std=c++17 -O3 evidence/search.cpp -o search
./search 5
```
The optional last digit is the maximum gap, with default 6. For each distinct triple use the largest $Q$ found. Reject multiples of $m$ for $a$ and all $b\in\langle m,a\rangle$. For each residue $u$ modulo $m$ compute the quotient $k$ by $m$ of its least representative by enumerating $ia+jb<(Q+1)m$, or $Q+1$ if absent. At fixed depth $q$, write $c=(q-1)m+u+1$. Then $c-1$ is generated iff $k<q$. Start with the counts $L,D$ at the previous multiple of $m$ (for zero, start at $0,1$). As $u$ increases, $L$ increases by one for $k<q$, and $D$ by one for $k=q$ by the representative cutoff. Thus on each run of gaps $E$ is decreasing, and the code counts the conductors $c>b$ there and checks the last one. This also treats the last run ending at $qm$. No tests are needed on non-gaps or when $b\ge c$.

Interim checks for gaps 3 and 4 have minima 0 over 130020 and 34388825 admissible cases, respectively. The unrestricted arguments for gaps 1 and 2 stand independently. Larger runs and proof audit pending.
The gap-5 run also completed with minimum 0 over 1511231309 admissible cases (36523 distinct triples before the primitive checks, 36497 after). Gap 6 remains to check.
