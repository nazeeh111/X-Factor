# Small first gap and three primitives on the left

**Theorem.** Let $S$ be a numerical semigroup of conductor $c$ whose primitives strictly below $c$ are exactly $m<a<b$, where $m$ is the multiplicity. Put $d=a-m$, $q=\lceil c/m\rceil$, $\rho=qm-c$, $L=|S\cap[0,c)|$, and let $D$ count the distinct decomposable members of $[c,c+m)$. Then
$$
1\le d\le6\quad\Longrightarrow\quad E=3L-qD+\rho\ge0.
$$
This covers all conductors and depths, including nonmultiples of $m$ and triples with common factors. The bound on the gap is sharp by the supplied gap-seven example, checked below.

The proof is elementary for $d=1,2$ and uses a finite integer computation for $3\le d\le6$. It draws no inferences from prior enumerations or Wilf's inequality. The main reduction is that negativity would force two distinct small residues attained at *nearly equal values*. Their index difference gives a relation $Hb-Ta=\epsilon$ with $1\le|\epsilon|\le d-2$. A second count bounds $T$ independently of $m$ and $c$. Together these facts bound both $m$ and $q$. Two different programs reconstruct the resulting catalogue of 8,059 triples and check all 51,916,828 admissible tuples in that catalogue. Section 8 gives reproduction commands.

## 1. Representatives and a column reversal

Let $G=\langle m,a,b\rangle$. Every member of $S$ below $c$ lies in $G$ by repeated decomposition. The decomposable members of $[c,c+m)$ are exactly its intersection with $G$. Indeed both positive summands must be below $c$, and a generated value in this interval cannot itself be one of the three generators.

In each available residue modulo $m$ take the least value in $G$, breaking ties between representations by least coefficient of $b$. There can be no $m$ term in such a representation, since subtracting it would preserve the residue. Retain the pairs $(i,j)$ with chosen value $ia+jb<c+m$, and denote this set of cells by $I$. They have distinct residues. Also $I$ is closed under coordinatewise decrease, since any improvement of a subrepresentation improves the full representation, including for the tie rule. We have $|I|\le m$. A cell congruent to $c-1$ modulo $m$ is possible, but its value must equal $c+m-1$. Any smaller such value would make $c-1$ representable by adding multiples of $m$.

Write $n_j$ for the length of row $j$ and $J_i$ for the last row in column $i$. Indices start at zero, so row $j$ ends at column $n_j-1$ and column $i$ has $J_i+1$ cells. Put
$$
U_i=\rho+di,\qquad h_{ij}=\left\lfloor\frac{U_i+jb}{m}\right\rfloor,\qquad
R_{ij}=U_i+jb-mh_{ij}.
$$
In each retained residue we add multiples of $m$ to reach $[c,c+m)$. Since $ia+jb+\rho=(i+h_{ij})m+R_{ij}$ with $0\le R_{ij}<m$, the number of steps needed is $q-i-h_{ij}\ge0$. This counts all elements below $c$ in the residue. Therefore
$$
D=|I|,\qquad L=\sum_{(i,j)\in I}(q-i-h_{ij}).
$$
For each cell put $k=J_i-j$, and define
$$
A_{ij}=q+1-n_j-h_{ij},\qquad B_{ij}=q-i-h_{ij}-h_{ik}.
$$
Then
$$
E=\rho+\sum_I A_{ij}+\sum_I B_{ij}. \tag{1}
$$
Indeed $3L-qD=\sum_I(2q-3i-3h_{ij})$. In summing $A+B$, the sum of $n_j-1$ can be replaced by the sum of $2i$ along each row, and reversing each column preserves the sum of $h$. Further, $A_{ij}\ge h_{n_j-1,j}-h_{ij}\ge0$ by applying the cutoff to the end of the row.

## 2. Pairing the negative units

To control the negative terms of $B$, we count how often two floor thresholds can occur together. For a row $j$ and an integer $p$, call $(j,p)$ a label if $s=pm-jb>0$. We use $s'$ for the corresponding number of a second label $(k,p')$.

Whenever $B_{ij}=-z<0$, represent its $z$ negative units by $z$ ordered pairs of labels, one per integer $0\le v<z$, by taking
$$
p=h_{ij}-v,\qquad p'=h_{ik}-(z-1-v).
$$
In fact
$$
p+p'=q+1-i,\qquad s,s'\le U_i,\qquad
s+s'=(q+1-i)m-J_i b>U_i. \tag{2}
$$
The last inequality is the cutoff $ia+J_i b<c+m=(q+1)m-\rho$ at $(i,J_i)$. Thus $s,s'>0$ as required. No ordered pair is used twice since it determines $i$, then the cell and $v$. Also a given first label occurs at most once at each $i$.

If $s>di$, then $0\le U_i-s<\rho<m$, so $p=h_{ij}$ and this unit uses the slot $R_{ij}$ among $0,\ldots,\rho-1$. All these slots are distinct since the cell is determined by the residue and $p$ is fixed there. Call these units paid. Let $P$ count them and $N$ count all remaining units, called excess. Now
$$
E=(\rho-P)+\sum_I A_{ij}+\sum_I\max(B_{ij},0)-N. \tag{3}
$$

Let $X$ consist of the different first labels in excess pairs and $n=|X|$. For each such label $0<s\le di$, so
$$
t=\lceil s/d\rceil\le i,\qquad (t,j)\in I,\qquad
ta+jb=(p+t)m+\delta,\quad \delta=dt-s.
$$
Here $1\le\delta\le d-1$, since $\delta=0$ would repeat the residue of $(0,0)$. Distinct labels in $X$ give distinct $\delta$ because equality would force the same cell, then the same $p$. Put $r=d-1$. We have $n\le r$.

Call a label $(k,p')$ late if $s'>\rho$ and the cell $(w,k)$ with $w=\lceil(s'-\rho)/d\rceil$ belongs to $I$. Every second label of an excess pair is late by (2), and $w\le i$. For all late labels,
$$
0\le\eta=\rho+dw-s'\le d-2,
$$
as $\eta=d-1$ would give shifted residue $-1$ at $(w-1,k)$. That cell would be congruent to $c-1$, yet its value is below $c+m-a<c$ since $(w,k)$ is also present. Equality of two $\eta$ would force the same shifted residue and hence the same cell $(w,k)$, then the same $p'$. Thus there are at most $r$ late labels. Each late label contributes one floor crossing at $w$ in row $k$. In every column $u<w$ it contributes one to $h_{n_k-1,k}-h_{uk}$. Distinct thresholds $p'$ count separately even if several crossings occur at one step. Consequently
$$
N\le nr,\qquad \Omega:=\sum_{\rm late}w\le\sum_I A_{ij}. \tag{4}
$$
With $l$ late labels, $N\le nl$ by uniqueness of the ordered pairs, while $\Omega\ge l$. Thus (3) gives the general estimate $E\ge l-rl\ge-r(r-1)$ for $r\ge1$. For $r=0$ there is no excess. This already settles $d=1,2$.

## 3. Negativity forces two almost equal values

Assume now $E<0$. By (3) and (4), $N>\Omega$. Assign each excess pair to its second label and the integer $\ell=i-t$. By (2),
$$
0\le d\ell+\delta=di-s<s'-\rho\le dw.
$$
There are only $w$ choices $0\le\ell<w$ per second label. Two pairs therefore coincide in this assignment. Their different first labels in $X$ have the same integer
$$
p+t=q+1-p'-\ell .
$$
The two values at their cells differ by a nonzero $\epsilon$ with $|\epsilon|\le d-2$. The rows must be distinct since $a>d$. Write the cells in order of increasing row as $(t,j)$ and $(t-T,j+H)$, with residues represented by $\delta$ and $\delta+\epsilon$. This gives
$$
Hb=Ta+\epsilon,\qquad 1\le H\le T<t,\qquad 1\le|\epsilon|\le d-2. \tag{5}
$$
Indeed if $T<H$ then $Hb-Ta\ge a+H>d-2$. Both first coordinates are positive.

## 4. Bounding the first coordinates

For $x=(j,p)\in X$ use $t_x=t$ and let $f_x$ count **all** negative units with this first label, paid or excess. We claim
$$
\sum_{x\in X}(f_x-t_x)>0,\qquad f_x-t_x\le r,\qquad
\frac{f_x(f_x+1)}{2}\le s+nr-1. \tag{6}
$$

First consider the $t$ columns $0\le i<t$ of row $j$. A pair having this first label there would be paid since $s>di$. Charge each absence as follows.

* If $U_i<s$, then $h_{ij}<p\le h_{n_j-1,j}$ since the row reaches $t$. Use the unit of $A_{ij}$ corresponding to threshold $p$.
* Otherwise $0\le U_i-s<\rho$ and this slot has gone unused. A paid pair using it would have to arise at $(i,j)$ with this same $p=h_{ij}$.

Over all $x\in X$, the charges of the first kind use distinct cell-threshold combinations. The second kind use distinct slots, again by uniqueness of the cell and $p$. Thus the total number $M_0$ missing is at most $\sum A_{ij}+\rho-P<N$ by (3). There are $\sum_x t_x-M_0$ paid units with first label in $X$, plus exactly $N$ excess units. Therefore $\sum_x(f_x-t_x)=N-M_0>0$. At most $r$ excess units occur per first label by the late-label bound, giving the second inequality.

For the last inequality, fix $x$ and take each of its $f_x$ pairs. Use the partner's $w$ if late, and set $w=0$ if $s'\le\rho$. These cases exhaust the partners since $s'\le U_i$ and $(i,k)\in I$. Consider the integers
$$
\rho+du-s'\qquad (w\le u\le i).
$$
They all lie in $[0,s)$ by (2). Across the $f_x$ pairs and their indicated indices these integers are distinct. Indeed, modulo $m$ they are shifted residues of the cells $(u,k)$, so equality forces the same cell and then the same $p'$. With $x$ fixed this also forces the same pair. Thus $\sum(i+1-w)\le s$. The late partners are distinct, hence $\sum w\le \Omega<N\le nr$. As the $i$ are distinct,
$$
f_x(f_x+1)/2\le\sum(i+1)\le s+nr-1.
$$

Since $X$ contains the tied pair of labels, it has at least two elements. For $d\le6$, the first two bounds of (6) give $f_x\ge t+1-(n-1)r\ge t-19$. If $t\ge43$, then
$$
(t-19)(t-18)/2>6t+24\ge s+nr-1,
$$
since the strict inequality holds at 43 and the left side grows faster. Thus every such $t$ is at most $42$. More generally (6) bounds $t$ for every fixed $d$ by a quadratic inequality.

## 5. Explicit bounds on the input

For the collision (5), put $K=dT+\epsilon>0$. Then $Hb=Tm+K$ and
$$
dHb=Ka-\epsilon m.
$$
Write
$$
Q=dT+d^2+r^2,\qquad J=dH+d+r^2.
$$
We have $q\le Q$ and $J_0\le J$, as follows.

* For $\epsilon>0$, the cell $(K,0)$ is excluded from $I$ because $dHb$ is smaller in that residue. Thus $n_0\le K$, and $q+1-n_0=A_{00}<r^2$ by (3), so $q<K+r^2\le Q$. Also $J_0<(q+1)m/b\le(K+r^2)H/T\le J$.
* For $\epsilon<0$, the reverse comparison excludes $(0,dH)$, so $J_0<dH$. Also $0\le B_{00}=q-h_{0,J_0}<r^2$ by the cutoff and (3). Here $h_{0,J_0}<1+dT+dK/m$. Since $m\ge t+1>T$ by the downset property, $dK/m<d^2$ in this case, giving $q\le Q$.

The first tied cell satisfies $dt-\delta=pm-jb$. Multiplication by $H$ gives
$$
S_*=(dt-\delta)H+jK=zm,\qquad z=pH-jT>0. \tag{7}
$$
The union of the two rectangles in $I$ forced by the tied cells gives
$$
m\ge M=(t+1)(j+1)+(t-T+1)H. \tag{8}
$$
These bounds in particular show that *for every fixed first gap only finitely many triples and conductors can give a negative value* under the three-left-primitive assumption. Indeed (6) bounds $t$, then (5) bounds $T,H$, the bounds on $Q,J$ bound $q,j$, and (7) bounds $m$, hence $c$.

## 6. Keeping the finite check small

Here is a further necessary test based on (6). For any negative unit with first label $x\in X$, even if paid, (2) gives
$$
1\le c+m-(ia+J_i b)=s+s'-U_i\le s.
$$
Therefore for fixed $x$ the corresponding column ends all lie in an integer interval of length $s$ (containing $s$ integers). Let $i_0$ be the least column among these pairs. The offsets $h=i-i_0$ are distinct and satisfy
$$
0\le h\le t+nr-2,\qquad \operatorname{dist}(ha,b\mathbb Z)<s. \tag{9}
$$
Indeed $i<t$ for paid units, and for excess units $i-t<w\le \Omega\le nr-1$. The distance is to the nearest multiple of $b$. Subtract the end value in column $i_0$ to obtain this inequality. Moreover $\sum(h+1)\le\sum(i+1)\le s+nr-1$ from the proof of (6). For any upper bound $n'\ge n$ we can therefore bound $f_x$ by taking offsets in (9) with $n'$ in place of $n$, cheapest first by cost $h+1$, up to budget $s+n'r-1$. Call the resulting count $F$. Then $g=\min(r,F-t)$ bounds $f_x-t$ above. This is only an upper bound, so it needs no assumption that all the selected offsets can occur together.

The following specifies the full calculation in `evidence/search.cpp`.

1. For $d=3,4,5,6$, enumerate $1\le H\le T<t\le42$, $\delta,\delta+\epsilon$ distinct in $[1,r]$, and $0\le j\le J-H$. Skip $H=T$, $\epsilon<0$ since that would give $b<a$. There is an inexpensive preliminary filter. For each of the two forced first coordinates $x=t,t-T$ use the upper bound $\min(r,v-x)$ where $v$ is largest with $v(v+1)/2\le dx+r^2-1$. By (6), the sum of these bounds plus $(r-2)r$ for all optional labels must be positive.
2. For each remaining choice enumerate $z>0$ congruent to $-jT$ modulo $H$, starting at $H-(jT\bmod H)$ and advancing by $H$ while $zM\le S_*$. Keep integral $m=S_*/z$ and $b=(T(m+d)+\epsilon)/H$. This covers the collision by (7) and (8).
3. Find potential cells for all the labels of $X$. For each $1\le u\le r$, choose the least value $xa+yb$ with
$$
1\le x\le42,\quad 0\le y\le J,\quad xa+yb<(Q+1)m,\quad dx+yb\equiv u\pmod m.
$$
   Break ties by least $y$ and omit missing entries. Every actual label of $X$ has its cell inside these bounds. The restricted minimum must keep that cell, since it was already chosen by the global minimum rule. For implementation, loop over $y$ and the positive $s\equiv-yb\pmod m$ up to $42d$, taking $x=\lceil s/d\rceil$, $u=dx-s$, skipping zero $u$. This is exhaustive since for every desired cell $s=dx-u$ is positive and in that range.
4. Require the two tied cells to be retained at their respective $u$. The number of entries present gives $n'\ge n$. Compute $g$ as above for each present entry, using $s=dx-u$ and $t=x$. Require the sum for the two tied entries plus the positive parts for all the others to be strictly positive, by (6). Each actual label is included, the two forced ones are counted even with negative contributions, and the optional entries cannot reduce this upper bound.
5. Record $(m,b)$ for this $d$, taking the maximum $Q$ in case of repetition. The filters are only necessary. Check **every** admissible $c\le Qm$ for each recorded triple, even when the collision conditions might hold only at some of these conductors.

## 7. Exact evaluation

Reject a triple if $m$ divides $a$ or $b\in\langle m,a\rangle$. Compute membership of $G$ through $(Q+1)m-1$ by starting with zero present and testing, at each positive integer in increasing order, if subtraction of one of the three generators leaves a member. For $b<c\le Qm$ retain exactly $c$ with $c-1\notin G$. These checks are sufficient since adjoining every integer at least $c$ leaves the set below $c$ unchanged and makes $c$ the exact conductor. In the sweep, running counts in $[0,c)$ and $[c,c+m)$ of members of $G$ start at $0,1$ for $c=0$. Advancing to $c$ adds the indicator at $c-1$ to the first and the indicator at $c+m-1$ minus that at $c-1$ to the second. On every retained input these are $L,D$ by Section 1. Test $3L-qD+qm-c$ directly.

The table shows the actual finite part of the proof. The first column after $d$ counts choices of $t,T,H,\delta,\epsilon,j$ entering step 2. The next three count integral solutions there with multiplicity, those retaining the tied cells, and those passing the final filter. Every distinct recorded triple passed the primitive checks and had admissible conductors.

| $d$ | Parameters | Integral | Tied cells | Passed | Distinct triples | Admissible tuples | Minimum $E$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 800 | 373 | 173 | 25 | 25 | 1,980 | 0 |
| 4 | 73,818 | 24,865 | 9,091 | 419 | 306 | 224,089 | 0 |
| 5 | 1,455,024 | 393,529 | 155,251 | 3,164 | 1,983 | 4,254,918 | 0 |
| 6 | 13,948,380 | 2,678,973 | 1,091,252 | 11,416 | 5,745 | 47,435,841 | 0 |

| $d$ | Max $m$ | Max admissible $q$ | Max admissible $c$ | Tuples with $m\nmid c$ | Tuples with $\gcd(m,a,b)>1$ | Zeros |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 44 | 14 | 578 | 1,869 | 0 | 39 |
| 4 | 277 | 41 | 10,153 | 220,640 | 0 | 275 |
| 5 | 744 | 71 | 45,230 | 4,219,401 | 0 | 2,731 |
| 6 | 1,721 | 109 | 156,354 | 47,259,807 | 3,384,118 | 3,783 |

These are extrema on the reduced catalogue. Its 51,916,828 tuples need not contain every semigroup up to the largest conductor shown. The implication proved in Sections 1–6 guarantees that every hypothetical negative tuple lies in it, regardless of the original conductor. The absence of a negative value therefore proves the theorem. $\square$

## 8. Reproduction and a second computation

Use a fresh directory with the supplied `evidence/` folder. The two core programs use C++17. The comparison and extra checks use Python 3.10 or later with its standard library.

```sh
c++ -std=c++17 -O3 evidence/search.cpp -o search
./search first.txt
c++ -std=c++17 -O3 evidence/replay.cpp -o replay
./replay second.txt
python3 -B -S -c "from pathlib import Path; assert Path('first.txt').read_bytes()==Path('second.txt').read_bytes()"
```

The first two commands suffice to perform the proof calculation. The outputs from rerunning all checks with fresh source copies and the SHA-256 of either table appear in `evidence/results.txt`. The second implementation in `evidence/replay.cpp` independently reconstructs the finite domain. For each $T,H,\epsilon$ it loops over $m$ directly from $2$ through $(42d-1)H+(J-H)K$ by (7), checking integrality and order of $b$. For each $x,u$ it solves $by\equiv u-dx\pmod m$ by dividing out the gcd and using the extended Euclidean algorithm. Only the least nonnegative $y$ is needed since larger solutions increase the value and the row index. It finds the tied cells among the minima, tests (8), and marks possible offsets by taking intervals around multiples of $b$. The preliminary filter is omitted because the final offset test already implies it.

For evaluation the replay enumerates $ia+jb<(Q+1)m$, storing the least quotient $p$ in each residue or $Q+1$ if absent. At $c=qm$ a residue contributes $\max(0,q-p)$ to $L$ and $[p\le q]$ to $D$. When descending from $c=(q-1)m+u$ to $c-1$ for $1\le u\le m$, use the quotient of residue $u-1$. Subtract one from $L$ if $p<q$, and one from $D$ if $p=q$. The condition $p\ge q$ tests that $c-1$ is missing. The two independently generated tables agreed byte for byte on all 8,059 rows, containing $d,m,b,Q$, the admissible count, sums of $L,D,E$ and minimum $E$ per triple. Both programs separately check the sign at every admissible conductor.

All arithmetic is integral. For the specified loops $T,H\le41$, $J\le277$, $Q\le307$, $K\le250$, and (7) gives $m<80,000$. Thus $b<3,300,000$, the conductor loop stays below $25,000,000$, and the sums per triple are below $10^{16}$ in absolute value. Both programs use signed integers of at least 64 bits for the arithmetic.


## 9. Check with the offset test removed

An optional wider check removes (9) altogether. It retains the choice of potential cells but bounds $f_x$ solely by the largest $v$ with $v(v+1)/2\le s+n'r-1$ in (6), still using $g=\min(r,v-t)$. It shares the parameter generation of the first program. The independent reconstruction of that generation is the separate replay in Section 8.

```sh
c++ -std=c++17 -O3 evidence/relaxed.cpp -o relaxed
./relaxed
```

This code uses a compiler with `__builtin_popcountll` and 64-bit unsigned long long, such as the tested C++17 configuration. It scans blocks of up to 64 consecutive residues within a fixed depth. With $p$ as in Section 8, moving the conductor forward one step to $(q-1)m+u+1$ increases $L$ by $[p<q]$ and $D$ by $[p=q]$ using the quotient in residue $u$. Two bit masks store these tests. Write $L_0,D_0$ for the counts just before a block, $v$ for the number of increases of $D$ in the block, and $h$ for the last conductor there minus $(q-1)m$. Throughout the block
$$
E\ge3L_0-q(D_0+v)+m-h.
$$
When this bound is negative and the block contains eligible conductors, test each eligible conductor exactly by counting set bits in the relevant prefixes. Membership and conductor eligibility use the same residue test as in Section 8.

| $d$ | Distinct triples | Admissible tuples | Blocks needing exact tests |
|---:|---:|---:|---:|
| 3 | 97 | 28,667 | 647 |
| 4 | 2,921 | 18,721,337 | 8,255 |
| 5 | 32,301 | 1,196,170,944 | 28,823 |
| 6 | 119,185 | 14,735,309,343 | 29,370 |

All these checks also gave $E\ge0$. The wider check overlaps the main catalogue, so the counts should not be added together.

## 10. Boundary checks and limits

Run the extra checks from the same directory.

```sh
python3 -B -S evidence/checks.py
python3 -B -S evidence/audit.py
```

The first script compares two traversals of all inputs through $c=80$. One starts from $c,m,d,b$ and forms the left set by binary doubling of the allowed multiplicities. It explicitly unions all shifts by a positive left member to find distinct positive pair sums, tests the primitive set itself, and counts right decomposables from that sumset. The other starts from the generators, tests their primitivity directly, and uses residue minima for every candidate conductor. They agreed on admissibility and every $L,D,q,E$ for the 199,647 admissible tuples. The ranges of attained conductors in this **small check** are exact. The two depth columns give extrema.

| $d$ | Tuples | Conductors | Least $q$ | Greatest $q$ |
|---:|---:|:---|---:|---:|
| 1 | 35,061 | 8–80 | 2 | 8 |
| 2 | 34,713 | 10–80 | 2 | 20 |
| 3 | 33,909 | 11–80 | 2 | 14 |
| 4 | 33,296 | 13–80 | 2 | 14 |
| 5 | 31,753 | 12 and 15–80 | 2 | 10 |
| 6 | 30,915 | 14–80 | 2 | 20 |

Specific rejection tests include $(4,8,9,15)$ with $a=2m$, $(7,10,17,20)$ with $b=m+a$, $(8,11,13,23)$ with $c-1=2a$, and $b=c$ in $(8,11,13,13)$. An example outside the supplied prior inequalities is $(91,97,136,454)$, with $(L,D,q,E)=(29,17,5,3)$. Here $3L<c$, $3a<c+m$, $b<c+m-a$ and $(q-1)b\ge c$.

For an explicit infinite check outside the prior inequalities, take $(m,a,b,c)=(100v,100v+d,150v,426v)$ with $v\ge1$ integral and $1\le d\le6$. The three generators are primitive since $b<2m$. As $2b=3m$, generated values below $526v$ have the form
$$
100v k+150v j+id,\quad j\in\{0,1\},\quad 0\le i\le k\le5 .
$$
The base values $100vk+150vj$ are distinct multiples of $50v$ for distinct $(k,j)$ and $id\le30<50v$. For $j=0$ the left values have $0\le k\le4$, and for $j=1$ they have $0\le k\le2$. None reaches $426v-1$, since the last left value is $400v+4d\le400v+24<426v-1$. Thus $c$ is genuine and $L=15+6=21$. In the right interval there are four values from $(k,j)=(3,1)$ and six from $(5,0)$, except that the last of these six drops out when $(v,d)=(1,6)$. Consequently $q=5$ and $E=13+74v$, or $92$ in the exception. These inputs have $3L<c$, $3a<c+m$, $b<c+m-a$ and $(q-1)b\ge c$. The first script checks $v=1$ for every gap.

The second script checks the counting identities and injections on all the small admissible tuples and on selected controls. For the supplied sharpness example $(19,26,27,90)$ it gives $L=23,D=15,q=5,\rho=5,E=-1$. Equation (3) there has $P=3$, $N=6$, $\sum A=3$ and no positive $B$ terms. Here $\Omega=3$, and the three cells $(3,0),(2,1),(1,2)$ have values $78,79,80$, all with $p+t=4$. The collision mechanism really occurs.

An initial attempt incorrectly excluded the residue of $c-1$ from the entire representative array. In the sharpness example, $4b=108=c+m-1$ is a representative in that residue. The argument now excludes it only at a predecessor of a late crossing, where there is a larger cell in the same row. Bound (8) allows equality. Both finite computations were rerun with this correction. The simpler triangular estimate alone gave a much larger search, so (9) was retained for the direct sweeps and checked separately as in Section 9.

The conclusion uses the stated integer computations and their coverage proof. It has not been formalized in a proof assistant. No assertion of priority or of the conjecture with more than three left primitives is intended.
