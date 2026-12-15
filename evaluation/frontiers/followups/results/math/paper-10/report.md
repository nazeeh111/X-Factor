# An inequality by reflection in the two coordinates

**Result.** For every conductor and depth in the question, $E\ge0$ if $d=a-m=1$. More generally, the same conclusion holds at any gap if
$$
(jb\bmod m)+id<m
$$
for every canonical pair $(i,j)$ defined below. This includes every $d\le 6$ dividing both $m$ and $b$. No coprimality condition is required.

## Proof

Write $t=qm-c$ and $T=\langle m,a,b\rangle$. Below $c$, all semigroup elements are in $T$ by induction on decomposition. In $[c,c+m)$ a decomposition must also use two elements below $c$, as every positive element is at least $m$. Conversely, every member of $T$ in that interval is decomposable since all three generators are below $c$.

In each residue modulo $m$ represented by $T$, take the least element, then choose its representation $ia+jb$ with least $j$. There is no positive coefficient of $m$ in a least element. Keep the pair just when $ia+jb<c+m$. Call this set of canonical pairs $A$. It is a downset for coordinatewise order. A preferable choice for a subpair would also improve the full pair on adding back the difference. The chosen elements have distinct residues and each extends by multiples of $m$ to exactly one element of $[c,c+m)$, so $D=|A|$. With
$$
h(i,j)=\lfloor(ia+jb+t)/m\rfloor,
$$
we have $h\le q$ on $A$, and $L=\sum_A(q-h)$ by counting the nonnegative translates below $c$, including zero. Thus
$$
E=t+\sum_A(2q-3h).
$$

Fix a row $j$, with last column $I$. For each $i$ in it, $h(i,j)+(I-i)\le h(I,j)\le q$. Reflection in the row gives $\sum_A(h+i)\le qD$. Fix a column $i$, with last row $J$. By the floor inequality,
$$
h(i,j)+\lfloor(J-j)b/m\rfloor\le h(i,J)\le q.
$$
Summing by column reflection gives $\sum_A(h+\lfloor jb/m\rfloor)\le qD$. Consequently
$$
E\ge t-\sum_A(h-i-\lfloor jb/m\rfloor).
$$
Replacing $h$ by $h_0=\lfloor(ia+jb)/m\rfloor$ costs at most $t$ in the sum since only residues in $[m-t,m)$ can change, each by one. This proves
$$
E\ge -\sum_A\left\lfloor\frac{(jb\bmod m)+id}{m}\right\rfloor.
$$

If $d\mid m$ and $d\mid b$, a nonzero summand would force a subpair $(i',j)$ with $(jb\bmod m)+i'd=m$ by stepping in increments of $d$. Its residue equals that of $(0,0)$, impossible since both would belong to $A$ and be distinct. Hence all summands vanish. In particular $d=1$ is settled at arbitrary depth.

## Reduction to a finite check for all six gaps

The following sharper reflection argument shows that any negative instance must have
$$
4\le q\le 99,\qquad m\le d q^2.
$$
It also gives much sparser parameters for the finite part. Only the supplied result for $q\le3$ is needed for this reduction. Its hypothesis on depth is exactly $\lceil c/m\rceil\le3$ here.

### An exact accounting identity

Let $I_j,J_i$ be the last column of row $j$ and the last row of column $i$, respectively, and $I=I_0$. Thus $1\le I\le\min(q,m-1)$, since $a$ is primitive below $c$, $h\ge i+j$ and residues are distinct. Put
$$
\alpha_i=\lfloor ia/m\rfloor,\quad x_i=ia\bmod m,
\quad \beta_j=jb\bmod m,\quad f(i,k)=(ia+kb+t)\bmod m.
$$
All residues use $[0,m)$. Define
$$
\begin{aligned}
 U&=\sum_A(h-h_0)\le t,\\
 F_{ij}&=q-h(I_j-i,j)-\alpha_i\ge q-h(I_j,j)\ge0,\\
 V_{ij}&=q-h(i,k)-h_0(i,j)+\alpha_i,\qquad k=J_i-j.
\end{aligned}
$$
Summing by the two reflections gives **exactly**
$$
 E=t-U+\sum_A F_{ij}+\sum_A V_{ij}.
$$
With $s_j=m-\beta_j$ we have
$$
 V_{ij}=q-h(i,J_i)+[f(i,k)\ge s_j]-[x_i\ge s_j]
$$
by the carries in the two additions of $jb$. Brackets denote indicators. Thus every negative term is $-1$ and requires
$$
 h(i,j+k)=q,\qquad f(i,k)<s_j\le x_i.                 \tag{1}
$$

There are at most $d-1$ distinct rows $j$ anywhere in $A$ with $x_i\ge s_j$ for some $i$. Indeed $j>0$, and at $z=\lceil s_j/d\rceil\le i$ the residue of $(z,j)$ is $(zd-s_j)\bmod m$ in $[0,d-1]$, different from zero by canonicity. Across these rows the residues are distinct. Likewise there are at most $d$ different $k$ in (1). In fact $f(i,k)<x_i$ implies $f(0,k)>0$ and $v_k=m-f(0,k)\le x_i$. At
$$
 C_k=\lceil v_k/d\rceil\le i
$$
the shifted residue $f(C_k,k)$ lies in $[0,d-1]$, this time possibly zero. These cells exist by the downset property. Each ordered pair $(j,k)$ can give at most one negative term because $h(i,j+k)$ increases strictly with $i$.

Write $P$ for the number of cells with $h=q$, called boundary cells below. They are in different rows and columns, with column index strictly decreasing as row index increases. Thus $m\ge D\ge P(P+1)/2$ by including all cells to their left, counting the cells themselves. A column with no boundary cell will be called skipped. There are $I+1-P$ such columns. For each skipped column, writing $J=J_i$ and $\delta=q-h(i,J)\ge1$, all its $V$ terms are nonnegative and
$$
 \sum_{j=0}^J V_{ij}\ \ge\ \max\{1,(J+1)\delta-(d-1)\}.        \tag{2}
$$
This follows from the row bound on $[x_i\ge s_j]$ and the zero such indicator at $j=0$.

Suppose henceforth that $E<0$. All nonnegative terms in the accounting identity together sum to at most $d(d-1)-1\le29$. In particular,
$$
 (I+1)(q-h(I,0))+I+1-P\le d(d-1)-1.                      \tag{3}
$$

### Two nearby residues when $m>dq$

Now $x_i=id$ and $\alpha_i=i$ everywhere. For any $k$ occurring in (1), write
$$
 kb+t=u_km-v_k,\qquad 1\le v_k<m .
$$
In row $k$,
$$
 h(i,k)=i+u_k-1+[i\ge C_k].
$$
Since this row reaches $C_k$, its sum of $F$ is exactly
$(I_k+1)(q-h(I_k,k))+C_k$. Reserving $C_k$ in each such row leaves at most $d(d-2)-1\le23$ for all other nonnegative terms, including the row slacks and skipped columns in (3). Indeed each of at most $d$ such rows accounts for at most $d-1$ negative terms and reserves at least one. The gap one case was proved separately.

For some fixed $k$ there must be more than $C_k$ negative terms, hence $C_k\le d-2$. Put $v=v_k$, $u=u_k$ and $N=q+1-u$. For each negative term with this $k$ set $r_j=\lceil jb/m\rceil$, so $jb=r_jm-s_j$ since $s_j\le id<m$. By (1) we have $f(i,k)=id-v$ and
$$
 1\le p_j=id-s_j<v\le d(d-2).
$$
The lower bound follows from distinctness from $(0,0)$. Since $ia+(j+k)b+t=(i+r_j+u)m+p_j-v$, (1) gives
$$
 i=N-r_j,\qquad p_j=Nd+jb-r_j a.                     \tag{4}
$$
These $p_j$ are distinct residues of $(i,j)$. More than $C_k$ positive integers less than $v\le dC_k$ must include two at distance less than $d$. Take these at $j_1<j_2$, abbreviating the corresponding $r,p,s$ by subscripts $1,2$. Put
$$
 n=j_2-j_1,\qquad H=r_2-r_1\ge n,\qquad
 \epsilon=p_2-p_1=nb-Ha,\qquad 1\le |\epsilon|\le d-1.
$$
In particular $s_1-s_2=dH+\epsilon>0$. Hence
$$
 K=j_2 r_1-j_1 r_2=nr_1-j_1 H>0,\qquad
 Km=j_2s_1-j_1s_2\le dq^2.
$$
Eliminating $b$ from (4) gives the enumeration formulas
$$
 Ka=n(Nd-p_1)+j_1\epsilon,\qquad nb=Ha+\epsilon.        \tag{5}
$$
This proves the stated bound on $m$ also in this branch.

### Bounding the depth

Suppose $q\ge100$. Even before assuming $m>dq$, we have $h(I,0)\le I+d$ since $I\le m-1$ and $t<m$. If $I<q-d$, the left side of (3) is at least $(I+1)(q-d-I)\ge q-d>29$. Therefore $I\ge q-6$, $P\ge q-34$ and
$$
 m\ge(q-34)(q-33)/2>3dq.
$$
The last inequality holds at 100 and the difference increases. The preceding branch now applies. As $h(I,0)\le I+1$, the same argument gives $I\ge q-1$. By the improved budget 23 we have $P\ge q-23$.

Write $s=b-a>0$, $w=t+dq$. We must have $s\ge d$, since otherwise $id+j(b-m)<m$ throughout $A$, contradicting (1). On the boundary set $R=q-i-j$ for a cell $(i,j)$. Then
$$
 0\le w+sj-aR<m,
$$
so $R$ is nondecreasing with $j$. For the two negative terms from (4), the boundary cells are $(N-r_1,j_1+k)$ and $(N-r_2,j_2+k)$. Their $R$ values are at least one since $r_j\ge j+1$ and $u\ge k+1$. They differ by $H-n>0$ because $H=n$ would give $\epsilon=ns\ge d$.

Let $R_*$ be the largest $R$, necessarily at least two, and $(i_*,j_*)$ the first boundary cell having that value in order of increasing row. Its predecessor in this order has column at least $i_*+2$ as both row and $R$ increased. Thus column $i_*+1$ exists and is skipped. With $J,\delta$ as in (2), we have $\delta\ge j_*-J-1$. Indeed for $J<j_*$ replacing $j_*-J$ copies of $b$ by one $a$ decreases the value by at least $(j_*-J-1)m$. Consequently $(J+1)\delta\ge J+\delta\ge j_*-1$. By (2) this column costs at least $j_*-d$, so $j_*\le29$.

Writing $j_{\max}$ for the last boundary row, we obtain
$$
 sj_*\ge aR_*-w>m-dq>2m/3,\qquad
 s(j_{\max}-j_*)<m.
$$
Thus $j_{\max}<5j_*/2\le72.5$, contradicting $j_{\max}\ge P-1\ge q-24\ge76$. This completes the finite reduction.

## Finite branch $m\le dq$

Run from a directory containing the supplied evidence folder:

```
c++ -std=c++17 -O3 evidence/small.cpp -o small
./small
```

This branch is settled. For each $d=2,\ldots,6$, each $4\le q\le99$ and $2\le m\le dq$, the code uses (3) for a conservative upper bound on $b$. For each possible $I$ put
$$
 f=(I+1)\max(0,q-\lceil Ia/m\rceil),\qquad B=d(d-1)-1.
$$
The first summand in (3) is at least $f$. If $f>B$ this $I$ is impossible. Otherwise $P\ge p=\max(1,I+1-B+f)$ since some negative term requires a boundary cell. Discard $I$ if $p(p+1)/2>m$. The last boundary row has index at least $p-1$, so $(p-1)b<(q+1)m$. Take the largest upper bound allowed by this and $b<qm$ over remaining $I$, or zero if none remain.

A multiple of $m$ cannot be $a$. For each remaining $m,d,q$ the program tests every $a<b$ through that upper bound excluding $b\in\langle m,a\rangle$. To detect these it suffices to minimize $ia$ by residue for $0\le i<m$, since larger coefficients can be decreased by $m$. Then it minimizes $ia+jb$ below $(q+1)m$ by residue to get $w[r]$, using infinity if absent. The loops over multiples enumerate every such combination.

At $t=0$ each finite entry contributes one to $D$ and $q-\lfloor w[r]/m\rfloor$ to $L$. For $1\le t<m$ only residue $m-t$ changes from the preceding step. A finite entry below $qm$ loses one from $L$, otherwise a finite entry loses one from $D$. The loop visits every $c=qm-t>b$, checking $E$ if $w[m-1-t]\ge c$, exactly the requirement $c-1\notin T$. Integers fit signed 32 bits except that counts use 64 bits. Here $m\le594$, $(q+1)m\le59400$. The output counts valid tuples **after the upper bound on $b$**, allowing every $t$ as above. The rejected column counts invalid conductors among those with the primitive tests passed.

| $d$ | Eligible | Rejected | Largest $c$ | Largest $q$ | Min $E$ | Zeros |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 52 | 143 | 50 | 5 | 5 | 0 |
| 3 | 26772 | 87105 | 507 | 13 | 4 | 0 |
| 4 | 1562118 | 3062064 | 2304 | 25 | 3 | 0 |
| 5 | 26879361 | 49557298 | 7220 | 38 | 2 | 0 |
| 6 | 364510648 | 396592051 | 16854 | 54 | 0 | 1 |

In particular gap two is settled globally, since when $m>dq$ the necessary condition $1\le C_k\le d-2$ cannot hold at $d=2$.
