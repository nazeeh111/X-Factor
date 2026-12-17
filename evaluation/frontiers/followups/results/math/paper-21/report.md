# Three left primitives with a small first gap

## Coordinates and an exact identity

Let \(a=m+d, b=m+e, r=qm-c\). Consider the monoid generated just by \(m,a,b\). In each attained residue class modulo \(m\) take its smallest element, writing this as \(ia+jb\) and resolving ties by least \(i\). Retain only elements below \(c+m\). These pairs form a finite downset \(A\) in the nonnegative quadrant. Indeed, a cheaper representation of any divisor pair, or an equal one with smaller first index, would improve the chosen representation by addition. Distinct pairs in \(A\) have distinct residues. Every nonzero minimal element has a representation without \(m\), by minimality.

Put
\[
 h_{ij}=\left\lfloor\frac{r+ia+jb}{m}\right\rfloor,\qquad
 u_{ij}=r+ia+jb-mh_{ij},\qquad s_{ij}=q-h_{ij}.
\]
All \(s\) are nonnegative on \(A\). The count \(L\) is \(\sum_A s\), by adding nonnegative multiples of \(m\). Also \(D=|A|\). Every decomposable in the right interval is a sum of two positive left elements, since the smallest positive summand is \(m\). Conversely the three-generator monoid has only decomposables in that interval, since each generator is below \(c\). Each retained residue contributes once, including those of the three generators.

Write \(n_j\) for row lengths, \(t_i\) for the last occupied index in column \(i\), and \(v_i=r+di\). Define
\[
 H=L-\sum_A i=\sum_j\left(n_j s_{n_j-1,j}+\sum_{i=1}^{n_j-1}i(h_{ij}-h_{i-1,j}-1)\right)\ge0.
\]
This follows by telescoping each row from the right. Pair the point \((i,j)\) with \((i,t_i-j)\). Then
\[
 h_{ij}+h_{i,t_i-j}-h_{i,t_i}-i
 =\left\lfloor\frac{v_i+u_{i,t_i}-u_{ij}}m\right\rfloor.
\]
Adding over the downset gives
\[
 E=r+H+\sum_A\left(s_{i,t_i}-\left\lfloor\frac{v_i+u_{i,t_i}-u_{ij}}m\right\rfloor\right).\tag{1}
\]

For \(I=\max_A i\), the sum of the floors on the right is at most \(r+dI\). Indeed each floor is bounded above by \(\lceil(r+dI-u_{ij})/m\rceil\), the number of integers in \([0,r+dI)\) with residue \(u_{ij}\). These residues are distinct. Thus every negative example must satisfy
\[
 H+\sum_i(t_i+1)s_{i,t_i}< dI.\tag{2}
\]
In particular if every \(v_i<m\) and \(2(r+dI)+e\max_A j<2m\), then no example is negative. A strictly positive floor in (1) would require both \(v_i+ej\ge m\) and \(v_i+e(t_i-j)\ge m\), since otherwise the two floors for the extra parts of the paired heights cannot exceed the floor for their sum with only one copy of \(v_i\).

## A finite reduction at fixed depth, without a conductor limit

Put \(Q=q+1\), \(p=r+dQ\), \(\lambda=p/a\), \(\rho=(b-a)/a>0\). Before selecting least residues the full triangle \(C=\{(i,j):ia+jb<c+m\}\) has row lengths
\[
 N_j=\max(0,Q-j-\lfloor\lambda+j\rho\rfloor).
\]
Indeed \(c+m=Qa-p\). Each occupied row strictly shortens as the index increases. Let \(K\) be the number of occupied rows. Then \(K\ge2,N_0\ge2\), since \(a,b<c\). For \(i<N_j\), the true slack \(s_{ij}\) is at least \(N_j-1-i\), by the horizontal unit increments of the heights. Thus
\[
 E\ge r+F(n),\qquad F(n)=\sum_{j=0}^{K-1}
 \frac{n_j(6N_j-3-2q-3n_j)}2,\tag{3}
\]
where \(0\le n_j\le N_j\) are the lengths of the actual downset, nonincreasing with \(n_0\ge2,n_1\ge1\). Minimize over these sequences by starting with the zero array for the empty suffix and stepping backwards in \(j\). At index \(w\) of the new array take the minimum of the row summand plus the old entry at \(n\) for allowed lengths \(n\le w\). This is a running minimum. At the end index \(Q\) gives the global lower bound \(F_{\min}\).

For completeness, the length patterns can be listed exactly by interval arithmetic. Write \(l_j=Q-j-N_j\) on positive rows, and put \(l_K=Q-K\) on the terminal row. The first entry is in \([0,Q-2]\). For each next row \(j\) try all \(t=l_j\) from \(l_{j-1}\) to \(Q-j\), stopping the pattern at equality with \(Q-j\). Every prior positive row restricts
\(l_k\le\lambda+k\rho<l_k+1\).
Comparing the new lower bound on \(\rho\) with old upper bounds, and the new upper bound (unless terminal) with old lower bounds gives
\[
 \lambda<\frac{j(l_k+1)-kt}{j-k},\qquad
 \lambda\ge\frac{jl_k-k(t+1)}{j-k} \quad (k<j).
\]
The weak inequality deliberately allows equality. For \(k=0\) these follow from the initial interval. Store the intersection \([x,y)\) with these constraints and prune only when it is empty. Even if an extra pattern is retained, the subsequent integer tests are exact.

Only patterns with \(F_{\min}<0\) need further attention. Each such pattern in the checked depths has \(x>0\), enforced by a hard failure otherwise. Any negative case must then obey
\[
 0\le r\le -1-F_{\min},\qquad
 m\le\frac{-1-F_{\min}+dQ}{x}-d.
\]
The program loops over \(1\le d\le6\), \(3\le m\) up to this bound (three primitive classes require \(m\ge3\)), and all integers \(r\in[0,m)\) satisfying the first bound and \(xa\le p<ya\). The possible positive integer differences \(w=b-a\) are obtained by intersecting \(a+w<c\), \(l_j a\le p+jw<(l_j+1)a\) for positive rows and \(p+Kw\ge(Q-K)a\). Integers in divisions giving upper bounds for \(w\) have nonnegative numerator here since \(p<(l_0+1)a\). These loops require no gcd constraints. On each tuple the program computes the least value per residue on \(C\), rejects a decomposable \(a\) or \(b\) and any represented \(c-1\), and evaluates the original counts by the residue formula. The two primitive tests look for another combination with the same residue at or below the generator. Such an expression can be extended by multiples of \(m\) as needed. The first test for \(a\) only needs strictly smaller values since \(b>a\).

The supplied C++17 program `evidence/finite.cpp` checks this reduction. Compile with `c++ -O3 -std=c++17 evidence/finite.cpp -o finite` and run `./finite 4 15`. These depths, all six gaps and arbitrary conductor give no negative value. For example at depths 4, 5, 6 the counts of length patterns were 21, 38, 64. The remaining eligible tuples actually tested after the lower bound filters numbered 6,292, 13,712, 23,802, respectively. The proof does not need the previous conductor enumeration, and the prior theorem for \(q\le3\) applies as stated to these semigroups.

## How much can selecting the least residues delete?

Set \(M=I+1=n_0\), \(B=\sum_i(t_i+1)s_{i,t_i}\), \(\tau_j=N_j-n_j\), taking zero lengths after the occupied rows. Suppose \(E<0\). We have
\[
 M\tau_0\le H<d(M-1),\qquad
 \tau_j\left(N_j+j-\frac{\tau_j+1}2\right)<dI\quad(1\le j<K).\tag{4}
\]
Indeed row \(j\) contributes at least \(n_j\tau_j\) to \(H\). In each column \(n_j\le i<N_j\) still occupied somewhere, the last height index is \(t_i<j\), so \(s_{i,t_i}\ge N_j-i+j-1-t_i\). Multiplication by \(t_i+1\) gives at least \(N_j-i+j-1\) because \(N_j-i\ge1\) and \(t_i\le j-1\). For the \(z=\max(N_j-M,0)\) missing columns the same charges would total \(z(z+1)/2+z(j-1)\). If \(z>0\), then \(z+j\le\tau_0\le5\) by strict row shortening. Hence these charges are at most \(\tau_0(\tau_0-1)/2\le M\tau_0\), available from row zero. Summing gives (4) by (2).

In particular \(\tau_0\le5\), and for \(j\ge1\), \(\tau_j(\tau_j+1)/2<6q\). Direct subtraction in (3) gives the identity
\[
 F(n)=F(N)+\sum_j \tau_j\left(q-\frac32(\tau_j-1)\right).\tag{5}
\]
For \(q\ge27\), all these corrections are nonnegative since \(\sqrt{12q}\le 2q/3\). It therefore suffices in these depths to bound the full triangle value \(F(N)+r\) below, under the further necessary conditions derived here.
