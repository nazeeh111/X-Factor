# An Apéry rectangle identity and the first gap

**Theorem.** Under the hypotheses in the question, $E\ge 0$ if $d=a-m=1$, for arbitrary depth and conductor. More generally a necessary condition for $E<0$ at any $d$ is an Apéry representative $ia+jb$ below $c+m$ with $di+(jb\bmod m)\ge m$, with the representatives selected below.

Set $T=\langle m,a,b\rangle$, $\rho=qm-c$ and, for each represented residue modulo $m$, take its least member of $T$. Such members have the form $ia+jb$ for $i,j\ge 0$. Resolve any ties by least $i$, and keep the pairs with $ia+jb<c+m$ in a set $X$. This is a downset in both coordinates, since replacing a subpair by a smaller or tie-preferred representative would improve the original choice. It has distinct residues even if $T$ does not have finite complement.

The decomposable members in $[c,c+m)$ are exactly the members of $T$ in that interval. Indeed each summand is below $c$, and all generators of $T$ lie below $c$. Each residue represented in $X$ gives exactly one such member by adding multiples of $m$, hence $D=|X|$. Define
$$
 h_{ij}=\left\lfloor(\rho+ia+jb)/m\right\rfloor,
 \quad R_{ij}=\rho+ia+jb-m h_{ij},
 \quad B_j=\left\lfloor jb/m\right\rfloor,\quad f_j=jb-mB_j.
$$
A pair gives precisely $q-h_{ij}\ge 0$ members below $c$ by translation, counting zero. Thus
$$E=\rho+\sum_X(2q-3h_{ij}).$$
Let $p_j$ be the maximal first coordinate in row $j$, $n_i$ the maximal second coordinate in column $i$. Put
$$w_{ij}=\left\lfloor(di+f_j)/m\right\rfloor,\qquad
K_{ij}=h_{p_j,j}-h_{ij}-(p_j-i)\ge0.$$
The following exact identity records all rounding effects, with brackets denoting indicators:
$$
E=\rho-\sum_X[R_{ij}<\rho]
 +\sum_X\big((q-h_{p_j,j})+(q-h_{i,n_i})+K_{ij}+[f_j>R_{i,n_i}]-w_{ij}\big).
$$
Indeed split $2q-3h_{ij}$ as $(q-i-h_{ij})+(q+i-2h_{ij})$. In the first sum substitute $h_{ij}=h_{p_j,j}-(p_j-i)-K_{ij}$ and sum $p_j-2i$ to zero in each row. In the second sum replace one copy of $h_{ij}$ by $h_{i,n_i-j}$ by reversal. Use
$$h_{i,n_i-j}=h_{i,n_i}-B_j-[f_j>R_{i,n_i}],\quad
h_{ij}=i+B_j+w_{ij}+[R_{ij}<\rho].$$
The residues $R_{ij}$ are distinct, so $\rho-\sum_X[R_{ij}<\rho]\ge 0$. All summands except $-w_{ij}$ are nonnegative. If $d=1$, $w_{ij}>0$ would imply $(m-f_j,j)\in X$ by downward closure, giving the same residue as $(0,0)$ with positive first coordinate. This is impossible and proves the theorem. More generally every crossing of a multiple of $m$ along $di+f_j$ in a row has first residue above the crossing in $\{1,\ldots,d-1\}$ for $d<m$. Each such residue occurs only once throughout $X$.
