# A distance bound from the diameter-2340 record

**Result.** Every admissible set $T$ of 343 distinct integers with diameter at most 2338 requires **at least 28 replacements** in the question's metric. For the supplied Engelsma set $P$,

$$
  |T\cap(a+eP)|\le315 \qquad(a\in\mathbb Z,\ e\in\{-1,1\}).
$$

The result uses the exact prior premises below. A separate calculation gives a bound of 15 replacements without those premises. Neither assertion excludes all tuples at any of the three target diameters. I have no improvement to the numerical interval for $H(343)$.

## Inputs and dependencies

I use two premises as reported in the question from D. H. J. Polymath, arXiv 1402.0811v1, p. 36.

* $H(342)=2328$.
* There are exactly 16 optimal 342-tuples up to translation.

The direct check in **evidence/check.py** reads the supplied record attributed to T. J. Engelsma and recorded by A. V. Sutherland. Its entries are 343 strictly increasing integers, minimum 0 and maximum 2340, omitting at least one residue at each of the 68 primes up to 343. Larger primes are automatic by cardinality. This verifies the stated upper bound. The same script checks the 16 supplied rows are distinct and strictly increasing, each with 342 entries, endpoints 0 and 2328, and all required omissions. Thus the assumed count suffices to use these rows as a complete list up to translation. For each $D\in\{2330,2332,2334,2336,2338\}$ it checks both extensions of every row by adjoining either $D$ or $2328-D$. Each fails admissibility. For example, all 16 right extensions at 2334 fail modulo 5. This direct verification does not prove completeness. The previous radius bound is not used.

## Proof

### 1. Fix the alignment without losing any shifts

Suppose there is a match of at least $343-B$ terms for some translation $a$ and sign $e$. We will test $B=27$. Apply $x\mapsto e(x-a)$ to $T$. The transformed set is admissible, with the same diameter, and has a common element with $P$. Since an admissible set has one parity and $P$ is even, all transformed entries are even. Halve both sets. This is a bijection on residues at every odd prime. Write $A$ for the proposed halves and $R=\{p_0<\dots<p_{342}\}$ for the record halves. We need to exclude

$$
 |A|=343,\quad |R\setminus A|\le B,\quad \max A-\min A\le1169
$$

under the odd-prime omission conditions. We need no independent choice of a second reflection, and the minimum of $A$ may be negative.

### 2. Enumerate possible ends

Write the first two points as $l,l+i$ and the last two as $l+d-j,l+d$, where $d$ is the diameter in half-coordinates. Deleting the first point yields an admissible 342-set after doubling, so $2(d-i)\ge2328$. Thus $d\ge1165$. Equality in the deletion inequality would make the deleted point one of the failed extensions checked above. Applying the argument at both ends gives

$$
 1\le i,j<d-1164.
$$

This also recovers the reported $H(343)\ge2334$ from the 342 premises. The gap argument applies to any admissible set after translating its minimum to 0 and halving, independently of overlap. At $d=1165$ no positive gap is allowed. At $d=1166$ the first gap would be 1, and the points $l,l+1,l+1166$ would cover all classes modulo 3. We are left with $d=1167,1168,1169$.

Of the matched indices, the smallest is at most $B$ and the largest at least $342-B$. Consequently

$$
 p_{342-B}-d\le l\le p_B.
$$

For any given budget, the loops in **evidence/ends.cpp** and **evidence/accelerated.cpp** traverse all these integer ranges inclusively where specified. For given ends the mandatory set is $M=\{l,l+i,l+d-j,l+d\}$ and the initial available set is

$$
 S=\{l,l+d\}\cup([l+i,l+d-j]\cap\mathbb Z).
$$

### 3. Reduce an available set

The search preserves $M\subseteq A\subseteq S$ along any branch that might contain a solution. At each step define

$$
 b=B-|R\setminus S|,\qquad u=|S|-343.
$$

Negative values are impossible. For an odd prime $q\le343$ any class $C$ to be omitted must obey

$$
 C\cap M=\varnothing,\qquad |C\cap S\cap R|\le b.
$$

It must also satisfy $|C\cap S|\le u$. First the program uses the record test alone with all of $R$ and budget $B$, excluding classes meeting $M$. Then it uses the displayed conditions with the initial $S,b$. No choice means rejection, and one choice means the corresponding class must be removed. All such forced classes are removed together and $b,u$ recomputed. As an independent check of these reductions, **evidence/roots.py** scans the wider minimum range $[-d,1170]$ and tests overlap by direct counting. It obtains the same 25 remaining configurations and the same available sizes and budgets as the C++ program.

### 4. Exhaust the remaining choices

For each unresolved prime the program prepares masks of the classes avoiding $M$ and passing the record budget. An unaffordable class cannot become possible later because $|R\setminus(S\setminus C)|$ can only increase when $S$ shrinks. An already empty class lets the entire prime be skipped permanently. The 343 record positions have the first 343 bit indices even when unavailable, followed by the nonrecord candidates. In particular the record count uses five full 64-bit words plus 23 low bits of the sixth. The number of positions is checked before each addition.

At each recursive call, take the next unresolved prime, in increasing order. Skip it if any retained class is now empty. Otherwise for every retained class $C$ calculate $c=|C\cap S\cap R|$ and $z=|C\cap S|$. When $c\le b$ and $z\le u$ recurse with

$$
 (S,b,u)\ \longmapsto\ (S\setminus C,b-c,u-z).
$$

This charges overlapping deletions only once. If $A$ existed, a class actually missed by $A$ would give an allowed child unless the prime could be skipped. This proves by induction that some branch would reach the end of the prime list.

### 5. Checking and accelerating the enumeration

**evidence/ends.cpp** implements the recursion above directly. **evidence/accelerated.cpp** performs the same enumeration, with an optional faster way to compute the same class choices and costs. When entering a subtree with $59\le q\le127$ and both budgets at most 26, call the available set there $S_0$. For each later prime up to 127 it prepares the costs relative to $S_0$ once, as needed. The masks **affordable** and **small** list class indices passing the record test or the total test, respectively, for each budget value up to that at the subtree root.

At a descendant, start with the intersection of the two masks for the current budgets. For each point of $S_0\setminus S$, reduce the two costs of its class as appropriate and include that class if it now passes. Costs only decrease in this scan, so every class passing at the end is included and none included early becomes unaffordable. If a class is empty the entire prime is skipped. Each cost pair is stored as $256c+z$. There is no carry between fields, since one residue modulo $q\ge59$ contains at most 20 points of an interval of diameter 1169. There are fewer than 128 classes, so index 128 marks a point in no retained class. Each selected omission appends exactly its still-present points to the deletion list. The list length equals the drop in $u$, hence never exceeds 26. Costs are restored when leaving the call. Larger primes use ordinary counting.

For $B=20$ both programs gave the same counts on each of 15 configurations, totaling **12,678,166** calls. For $B=24$ the accelerated computation on 21 configurations makes **72,020,012** calls and never reaches the end of the prime list. Finally, the $B=27$ run on 25 configurations exhausts **170,268,318** calls without a terminal branch, excluding all matches with at most 27 replacements. See **evidence/roots24.txt** and **evidence/roots27.txt** for the exact counts by mandatory end points, in program order. Columns are the four points, $|S|$ and $b$ after the initial reductions, and recursive calls.

## Consequences for other searches

The data checks for the first two consequences are in **evidence/family.py**. They use only finite counts and the radius theorem.

**Starting from an optimal 342-tuple.** For each of the 16 rows choose whichever of $x\mapsto x+2$ and $x\mapsto2330-x$ gives the larger intersection with $P$. Call the images $Q_i$. Each has at most 12 entries outside $P$, and the union $V=P\cup\bigcup_iQ_i$ has 12 such entries. For every translation or reflection $g$,

$$
 |T\setminus gQ_i| \ge |T\setminus gP|-|Q_i\setminus P| \ge 16,
 \qquad |T\setminus gV|\ge 16.
$$

Composing $g$ with the map used to define $Q_i$ ranges over every translation and reflection of the original row. Thus an improvement starting from *any* optimal 342-tuple must discard at least 15 entries of that row before gaining a net one. The union inequality also applies to mixing entries from the indicated common alignment.

**An explicit forbidden system at diameter 2334.** Normalize $T$ to have minimum 0, first gap 2, last gap 4 and maximum 2334. Consider the odd primes $q$ from 3 to 43 in increasing order. No such $T$ can simultaneously omit the following residues in that order.

$$
 1,1,1,5,11,9,9,8,5,27,19,14,30
$$

Indeed, $A=\{1171-x/2:x\in T\}$ is in $[4,1171]$ with required points $4,6,1170,1171$. For each $q$ let $f_q$ be the unique omitted class of $R=P/2$. The displayed residues are $2(1171-f_q)\bmod q$, so $A$ would avoid all $f_q$. The sieve leaves all four required points, but only 27 available points outside $R$, contradicting the distance bound. This excludes one system through 43 with *arbitrary* choices above 43. The entire class missing 1 modulo 5 is still open.

**Simultaneous changes of small-prime omissions.** Place an improvement anywhere with all entries even and in $[0,2342]$, allowing either orientation. On halving, call a prime $3\le q\le113$ changed if the proposed set occupies the unique missing class $f_q$ of $R$. Then at least four primes must be changed. This statement is uniform in the placement.

To check this, **evidence/deviations.py** enumerates every subset $C$ of at most three of the 29 odd primes through 113. Start from the entire set of integers in $[0,1171]$ and remove $f_q$ for all $q$ outside $C$. In increasing order of the primes in $C$, branch over every possible omission except $f_q$. At every step, reject if fewer than 343 points remain, or at most 27 remaining points are outside $R$. The second test uses the proved distance bound for the proposed subset, whose diameter is still at most 1169. Each possible proposed set with changed primes $C$ must survive at least one branch. For sizes 0, 1, 2 and 3 the respective counts of tested subsets are 1, 29, 406 and 3654. The check leaves no surviving branch. No conditions on the other primes or selection of endpoints are used here.



## A second bound independent of the quoted premises

The shorter solver **evidence/basic.cpp** uses $B=14$. It bypasses Step 2 entirely. Every possible $A$ from Step 1 lies between $p_{342-B}-1169$ and $p_B+1169$, inclusive, by the matched index inequalities. Remove any class that is the unique one of cost at most $B$ on all of $R$ for its prime. These classes must be empty on $R$ by its checked admissibility. There remain 433 potential points, including the whole record.

* For a negative minimum $x$, take $[x,x+1169]$ with $x$ mandatory.
* For a maximum $x\ge1170$, take $[x-1169,x]$ with $x$ mandatory.
* All other candidates fit in $[0,1169]$, without requiring either endpoint. In the code anchor 0 denotes this last case.

Test every indicated anchor among the remaining points. Use the same two budgets and directly enumerate the classes at every covered odd prime. The 30 initial searches complete in **3,938,864** recursive calls with no terminal branch. This proves $r(T)\ge15$ without using a prior lower bound or the classification.

## Reproduction

In a fresh directory containing the supplied **support/** and accompanying **evidence/**, use Python 3 and a C++17 compiler with the population-count builtin.

~~~sh
python3 -B -S evidence/check.py
python3 -B -S evidence/roots.py 24 evidence/roots24.txt
python3 -B -S evidence/roots.py 27 evidence/roots27.txt
python3 -B -S evidence/family.py
python3 -B -S evidence/deviations.py 27 3
c++ -O3 -std=c++17 -march=native evidence/ends.cpp -o ends
./ends 20 120
c++ -O3 -std=c++17 -march=native evidence/accelerated.cpp -o accelerated
./accelerated 20 120
./accelerated 24 120
./accelerated 27 120
c++ -O3 -std=c++17 -march=native evidence/basic.cpp -o basic
./basic 14 120
~~~

For each executable the arguments are the deletion budget and a CPU time guard in seconds. Normal exit with the final lines **DONE 12678166** (both budget-20 runs), **DONE 72020012**, **DONE 170268318** and **DONE 3938864**, respectively, is required. A timeout or candidate is inconclusive for the exclusion. The guard may be raised on slower machines. All pruning uses integer tests. The C++ endpoint solver prints its number of bit positions as $n$ and the available size as $343+\text{slack}$.

## Unsuccessful approaches and scope

An early anchor convention that insisted on 0 in the central interval missed the interior case. The second bound above uses the corrected convention. A direct unrestricted search at diameter 2334 expanded too rapidly at primes 37 through 47 in a pilot. I also tried changing the omitted residues up to 53 in a heuristic search at diameter 2338 and exploring a limited number of larger-prime choices. I obtained no 343-term witness. Neither that heuristic, the direct pilot, nor an interrupted search prioritizing mandatory prime changes is used for the exclusion. There may be improvements outside the excluded radius.
