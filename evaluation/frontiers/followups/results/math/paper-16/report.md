# An Apéry comparison for three left primitives

**Proved here for gap one at every conductor and every depth.** More generally the argument gives a necessary restriction for each remaining gap. It uses no coprimality, divisibility of the conductor or enumeration. All variables and hypotheses are as in the question.

Write \(a=m+d\), \(H=\langle m,a,b\rangle\), \(q=\lceil c/m\rceil\), \(\rho=qm-c\), \(C=c+m-1\). In the interval \([c,C]\), decomposable elements of the completed semigroup are exactly the elements of \(H\). Indeed a summand at least \(c\) would push a decomposition beyond \(C\), and every generator of \(H\) is below \(c\).

For each residue modulo \(m\) reached by \(H\), take its smallest representative in \(H\). It has the form \(w=ia+jb\) as otherwise subtracting \(m\) is possible. Break ties by smaller \(j\), and retain the pairs with \(w\le C\) in a diagram \(A\). It is closed downwards in both coordinates, since improving a smaller pair by weight or tie-break improves every translate. It has exactly \(D\le m\) cells. Each reached residue contributes an arithmetic progression with step \(m\) from its smallest member onwards. Precisely the retained ones hit \([c,C]\) once each. With
\[
h_{ij}=\lfloor(w+\rho)/m\rfloor,\qquad g_{ij}=\lfloor w/m\rfloor,
\]
we have \(L=\sum_A(q-h_{ij})\) and \(\sum_A(h_{ij}-g_{ij})\le\rho\), by distinct residues. Thus
\[
-E\le \sum_A(2h_{ij}+g_{ij}-2q).
\]
For row \(j\), put \(n_j=\#\{i:(i,j)\in A\}\), and for column \(i\) let \(t_i=\max\{j:(i,j)\in A\}\). Put \(s_i=C-ia-t_i b\ge0\). These slacks are distinct even modulo \(m\). As \(h\le q\) and increases at least once per horizontal step,
\(R=\sum_A(q-h_{ij}-i)\ge0\) by summing each row backwards. In the second copy of \(h\), reverse each column. Directly
\[
g_{ij}-i+h_{i,t_i-j}-q
=\left\lfloor\frac{id+jb}{m}\right\rfloor-
 \left\lfloor\frac{s_i+jb}{m}\right\rfloor .
\]
Indeed \(ia+t_i b+\rho=(q+1)m-1-s_i\). Consequently
\[
-E\le -R+\sum_j\sum_{i=0}^{n_j-1}
\left(\left\lfloor\frac{id+jb}{m}\right\rfloor-
 \left\lfloor\frac{s_i+jb}{m}\right\rfloor\right).\tag{1}
\]
If \(d=1\), sorting the slacks in each inner sum gives the respective lower bounds \(0,1,\dots,n_j-1\) by distinctness. Every inner sum is nonpositive. This proves the claimed unrestricted result.

For arbitrary \(d\), the same sorting works if the slacks are separated by at least \(d\). In particular any counterexample must have positive \(p,l\) with \(0<|pa-lb|<d\), namely differences of column indices and column tops, with \(p<n_0\) and \(l\le t_0\). A zero difference of tops would give separation at least \(a\). This is only a necessary condition.

## Reduction for the five larger gaps

Here is a uniform finite reduction. Take \(2\le d\le6\), and assume \(E<0\). Write
\[
 N=n_0,\quad y=b/a>1,\quad
 T_j=\sum_{i<n_j}\lfloor(id+r_j)/m\rfloor,\quad
 K_j=\sum_{i<n_j}\lfloor(s_i+r_j)/m\rfloor,\quad r_j=jb\bmod m.
\]
All indices start at zero. Write \(T=\sum_j T_j, K=\sum_j K_j\). Equation (1) gives
\[
 R+K<T\le d(N-1).\tag{2}
\]
For the upper bound, each floor contributing to \(T\) counts the nonnegative integers strictly below \(id\) congruent to \(ia+jb\) modulo \(m\). Indeed, for \(0\le r_j<m\) these numbers are \(id+r_j-um\) for positive integers \(u\) up to the floor. All the counted integers are different by distinct cell residues. In row zero, \(R\) includes at least \(N\lfloor(C-(N-1)a)/m\rfloor\), by applying the same horizontal bound from its endpoint. Consequently
\[
 (N-1)a\le C<(N-1)a+dm,\qquad t_0<N-1+d. \tag{3}
\]
In particular \(N\ge2\), since \(a<c\) is primitive.

### If \(m\le4dN\)

For \(y<2\), use \(s_i/a\ge N-1-i-y t_i\) and \(\sum_i t_i=D-N\le m-N\). Then
\[
 d(N-1)>K_0\ge N(N-3)/2-y(m-N)\ge N(N-3)/2-2(4d-1)N.
\]
So \(N<18d-1\), in particular \(N\le106\).

For \(y\ge2\), put \(r=\lfloor y\rfloor\). Divide the columns into consecutive blocks of \(r\), with a possibly shorter final block. Within any block the slacks differ by at least \(a\), since the index difference is at most \(r-1\) and \(b\ge ra\). Thus if the zero-based rank of \(s_i\) within its block is \(u\), then \(v_i=\lfloor s_i/a\rfloor\ge u\). We have
\[
 N-i\le (C-ia)/a+1\le y t_i+ v_i+2 .
\]
For the sharper estimate needed here, \(N-1-i\) is integral and \(s_i/a<v_i+1\), hence \(N-i\le \lceil y t_i\rceil+v_i+1\le(r+1)t_i+v_i+1\).
Since \((r+1)v_i\ge u(v_i+1)\) and \(v_i\ge u\), this gives
\[
 (t_i+1)\lfloor s_i/m\rfloor\ge (N-i)u/(r+1).
\]
The smallest weighted rank sum occurs with ranks increasing in each block, by swapping inversions. Therefore
\[
 K\ge \sum_i(t_i+1)\lfloor s_i/m\rfloor
 \ge V/(r+1),\qquad V=\sum_{i=0}^{N-1}(i\bmod r)(N-i).
\]
For \(N\ge10\) this gives \(K\ge N(N-1)/12\). Here are details. If \(r>N\), then \(6V=N(N-1)(N+1)\) and \(r<N-1+d\) by \(b<C\) and (3). For \(2\le r\le N\), write \(h=N\bmod r\). Summing complete blocks and the remainder gives
\[
 12V=(r-1)(N-h)(3N+3h-r+2)+2h(h^2-1).
\]
For \(r=2\) the assertion follows by \(h=0,1\). For \(r=3,4\), use \(h\le N/3\), so \((N-h)(2N+3h)\ge2N^2\) and \((r-1)/(r+1)\ge1/2\). For \(r\ge5\), \(h\le N/2\), giving \((N-h)(2N+3h)\ge7N^2/4\) and \((r-1)/(r+1)\ge2/3\). This proves the estimate. Hence \(N<12d\) if \(N\ge10\) by (2), and in all cases here \(N\le71\). In this multiplicity regime the upper bound on \(m\) is thus \(4d\cdot106\) for \(y<2\), \(4d\cdot71\) otherwise.

### If \(m>4dN\)

In this case \(id<m/4\) throughout. Choose a row \(k\) with \(T_k>K_k\), necessarily \(k\ge1\). Sorting its slacks as in (1) gives positive differences of indices and tops with \(0<|p_0a-l_0b|<d\), where \(p_0<n_k\). Reduce these by their gcd to obtain coprime \(p,l\), and set \(\delta=pa-lb\). Thus
\[
 1\le l\le p<n_k,\qquad 0<|\delta|<d.
\]
We first bound all positive row contributions, using this one choice of \(p,l\).

Set \(v=\lfloor (N-1)/p\rfloor\ge1\), \(u=v+1=\lceil N/p\rceil\). In any consecutive block of at most \(p\) columns the slacks are separated by at least \(b/p-d\). In fact the difference for columns at distance \(h<p\) is a nonzero multiple of \(b/p\) perturbed by \(\pm h\delta/p\), since \(p,l\) are coprime. We have \(b/p-d>(2u-1)d\), using \(b>4dN\) and \(2N/p\ge u\).

For any row \(j\) with positive contribution put \(w_j=m-r_j\), \(t=\lceil w_j/d\rceil\). Then \(T_j=n_j-t>0\), and \(K_j\ge n_j-\#\{i<n_j:s_i<w_j\}\). The latter cardinality is at most \(u\lceil t/(2u-1)\rceil\), by splitting into blocks of \(p\). For \(t\ge u\) this is at most \(t\): for ceiling 1 this is immediate, and for ceiling \(z\ge2\) use \((z-1)(2u-1)+1\ge zu\). Thus necessarily \(t\le v\), the cardinality is at most \(u\), and the surplus \(T_j-K_j\le v\). At most \(d\) rows have \(T_j>0\). Indeed at the first crossing, \(i=\lceil w_j/d\rceil<n_j\), the cell residue is in \([0,d)\). Therefore
\[
 R+\sum_j\max(0,K_j-T_j)<dv,\quad K_0<dv,\quad w:=w_k\le dv. \tag{4}
\]

The congruence \((dp-\delta)a\equiv dl b\pmod m\) implies \(N\le dp-\delta\) or \(t_0<dl\), since both axis cells cannot occur. If \(N>6p+5\), necessarily the second holds, so
\[
 s_i\ge(N-1-i)a-(dl-1)b=(N-dp-1-i)a+d\delta+b.
\]
Here \(d\delta+b>0\) by \(b>4dN\). With \(z=N-6p>5\), summing gives
\(z(z-1)/2\le K_0<6v\le6(6+z-1)\).
Hence in every case \(N\le6p+16\).

To control \(p\), write \(kb=Bm-w\) for an integer \(B\). Comparing \(b/m\) using both approximations yields
\[
 0<(lB-pk)m=k(pd-\delta)+lw <d\big(k(p+1)+N\big), \tag{5}
\]
where \(lw\le p d v<dN\). In particular \(k(p+1)>3N\). The reduced denominator \(Z\) of \(B/k\) is at least 2, since otherwise \(lB-pk\ge k\), which would force \(m<2dN\).

Among rows \(j=1,\ldots,k\), each value \(A=h/Z\) of the fractional part of \(jB/k\) occurs \(k/Z\) times. For \(1\le h\le J=\lfloor3Z/4\rfloor\), such a row has
\[
 \max(0,K_j-T_j)\ge\lfloor p A-1/2\rfloor.
\]
To check this, we only need positive right hand side. Then \(r_j/m=A-jw/(km)\in[A-w/m,3/4]\) since \(p w/m<1/4\), and \(T_j=0\). The first \(p\) columns occur as \(j\le k\). Their sorted slacks have zero-based rank \(z\) value at least \(z b/p-d\). Indeed relative to their minimum they have distinct multiples of \(b/p\) perturbed by less than \(d\), with all nonzero multiples positive since \(b/p>d\). Thus for each \(1\le x\le\lfloor pA-1/2\rfloor\), rank \(p-x\) has slack at least \((p-x)b/p-d\ge m-r_j\), using \(p(w+d)/m<1/2\). This proves the row bound.

Averaging and using (4) now gives
\[
 dv> k\left(\frac{pJ(J+1)}{2Z^2}-\frac{3J}{2Z}\right)
 \ge k(6p/25-9/8).
\]
Indeed \(J(J+1)/(2Z^2)\ge6/25\) is immediate at \(Z=2,3,4\), and follows for \(Z\ge5\) by \(J\ge3(Z-1)/4\). For \(p\ge6\) this implies \(k(p-5)<5dv\). Combining with \(k(p+1)>3N>3pv\) gives \(3p(p-5)<30(p+1)\), so \(p\le15\).

Thus \(N\le106\). If \(p\le8\), then \(N\le64\), \(k\le t_0\le68\), and (5) gives \(m<4056\). Otherwise \(v\le7\) by \(N\le6p+16\) and \(k(p+1)<210(p+1)/(p-5)\le525\), so again \(m<4056\). This proves the finite reduction, with the additional restriction \(0<|pa-lb|<d\), \(1\le l\le p\le15\) for this regime.

### Exact finite check

For any remaining hypothetical counterexample we have \(2\le m\le4055\), \(N\le106\), \(C<105a+dm\) and \(0<|pa-lb|<d\) for some \(1\le l\le p\le105\). We need only \(p\le15\) if \(m>4d\cdot106\), or if \(b\ge2a\) and \(m>4d\cdot71\). The code in evidence/search.cpp uses these bounds. It includes multiplicities smaller than or equal to the gap. No conductor lower bound or prior search is used.

For a fixed triple, find the least weight per residue under the strict cutoff by scanning increasing rows and, within each, increasing columns. A collision against an already stored value no larger than the current weight disqualifies the rest of that row, by adding copies of \(a\). A collision at its start disqualifies all later rows by adding copies of \(b\). Excluding an equal weight has no effect on the least value. The second primitive must itself be least in its residue, and so must the third. Also reject multiples of \(a\) as third primitive. These tests exactly exclude decompositions, since one using \(m\) allows subtraction of \(m\), while without it the only possibility for \(b\) is a multiple of \(a\).

For \(C=qm+r\), \(0\le r<m\), put \(P\) equal to the number of least weights with quotient strictly below \(q\), \(S\) the sum of those quotients, \(f\) the number with quotient \(q\), and \(u\) the number among the earlier \(P\) with residue above \(r\). If \(v\) of the \(f\) have residue at most \(r\), then
\[
 D=P+v,\quad L=qP-S-u,\quad E=3L-qD+m-1-r.
\]
Since \(u\le m-1-r\), \(-E\le3S-2(q-1)P+qf\), so the entire quotient can be skipped if this bound is nonpositive. Otherwise evaluate the formula for every residue under the cutoff. Require \(C\ge b+m\) and exclude \(c-1=C-m\in H\), equivalently a least weight in residue \(r\) strictly below \(C\). This verifies the conductor and three primitive conditions.
