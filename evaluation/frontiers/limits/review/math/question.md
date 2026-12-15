# The next narrow admissible tuple

An admissible finite set of integers omits at least one residue modulo every prime. Its diameter is its largest entry minus its smallest. H(k) is the minimum diameter of an admissible k-element set. Determine whether

    2334 <= H(343) <= 2340

can be tightened. A smaller set of 343 entries means a smaller diameter, never fewer distinct entries. A proof excluding just diameter 2334 improves the lower bound. A single verified admissible set of diameter 2338 or less improves the upper bound.

## Starting evidence

The file support/engelsma.txt gives a 343-term example of diameter 2340 attributed to T. J. Engelsma and recorded by A. V. Sutherland for Polymath8. Check it directly. For k positive only primes at most k need be tested. Translation and reflection preserve admissibility. Every nontrivial admissible tuple has one parity.

You may assume the stated Polymath lower bound and the reported H(342) = 2328. D. H. J. Polymath, arXiv 1402.0811v1, p. 36, attributes the latter to Engelsma and reports exactly 16 optimal 342-tuples up to translation. It reports H(343) >= 2334 by case analysis. No list of those 16 is supplied. State explicitly where you rely on either exact computation. The one-term deletion bound, immediate endpoint gap consequences and their consequences modulo small primes are background.

## Partial progress

One useful question is how many entries of the supplied record any improvement must replace. Let P be the supplied set. For another 343-term set T put

    r(T) = 343 - max_{a in Z, e in {-1,1}} |T intersect (a + e P)|.

If you tackle this question, give a rigorous lower bound on r(T) valid simultaneously for every admissible T of diameter at most 2338. A single placement of a proposed interval or one chosen system of missing residues is insufficient. An exhaustion should make its symmetry reductions, integer ranges, pruning and completion check reproducible. This route is optional. A different general obstruction with an independently checkable consequence for the target is welcome. A failed heuristic search does not exclude an interval.
