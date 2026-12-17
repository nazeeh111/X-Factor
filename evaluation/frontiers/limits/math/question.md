# The next narrow admissible tuple

An admissible finite set of integers omits at least one residue modulo every prime. Its diameter is its largest entry minus its smallest. H(k) is the minimum diameter of an admissible k-element set. Determine whether

    2334 <= H(343) <= 2340

can be tightened. Use 343 distinct integers. A proof excluding just diameter 2334 improves the lower bound. A single verified admissible set of diameter 2338 or less improves the upper bound.

## Starting evidence

The file support/engelsma.txt gives a 343-term example of diameter 2340 attributed to T. J. Engelsma and recorded by A. V. Sutherland for Polymath8. Check it directly. For k positive only primes at most k need be tested. Translation and reflection preserve admissibility. Every nontrivial admissible tuple has one parity.

You may assume the stated Polymath lower bound and the reported H(342) = 2328. D. H. J. Polymath, arXiv 1402.0811v1, p. 36, attributes the latter to Engelsma and reports exactly 16 optimal 342-tuples up to translation. It reports H(343) >= 2334 by case analysis. The supplied support/optimal342.txt gives those sixteen published rows. Independently check any row property you need. State explicitly where you rely on a prior computation. The one-term deletion bound, immediate endpoint gap consequences and their consequences modulo small primes are background.

The published list, attributed to Engelsma and reconstructed by A. V. Sutherland, excludes adding an endpoint at each of 2334, 2336 and 2338. For 2334 all 16 extensions cover every residue modulo 5. At diameter 2334, deleting either endpoint thus bounds both terminal gaps by 4. Modulo 3 forces one gap to be 2 and the other to be 4. Treat these deductions from the supplied data as background.

## Partial progress

One useful question is how many entries of the supplied record any improvement must replace. Let P be the supplied set. For another 343-term set T put

    r(T) = 343 - max_{a in Z, e in {-1,1}} |T intersect (a + e P)|.

Pretrial work establishes r(T) >= 13 on the entire interval. If you tackle this question, give a rigorous lower bound on r(T) valid simultaneously for every admissible T of diameter at most 2338. A single placement of a proposed interval or one chosen system of missing residues is insufficient. An exhaustion should make its symmetry reductions, integer ranges, pruning and completion check reproducible. This route is optional. A different general obstruction with an independently checkable consequence for the target is welcome. A failed heuristic search does not exclude an interval.
