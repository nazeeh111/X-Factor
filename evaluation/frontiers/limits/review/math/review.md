# Independent review of the 343-tuple problem

**Keep the problem and revise the grading.** The reported interval remains plausible as an open target. I found no public improvement or published replacement threshold in the sources checked on 15 December 2026. The strongest completed calibration here proves that every improvement would require **at least 13 replacements**. It does not tighten either bound on H(343). Priority is unverified.

## Background to disclose before assignment

[Polymath v1, §3.9.2, p. 36](https://arxiv.org/pdf/1402.0811v1#page=36) reports H(342) = 2328, exactly 16 optima up to translation, and H(343) ≥ 2334. Keep the versioned citation. I did not independently exhaust all 342-sets. The [MIT example](https://math.mit.edu/~primegaps/tuples/admissible_343_2340.txt) matches every supplied entry. It has 343 distinct integers, diameter 2340, and misses a residue for each of the 68 primes through 337. Larger primes are automatic. The [current record](https://leapsinbounds.org/constants/admissible-tuple-343/) agrees.

[Sutherland's comment 34](https://sbseminar.wordpress.com/2013/07/02/the-quest-for-narrow-admissible-tuples/) checks extensions to 2330 and 2332 and links [the 16 rows](https://math.mit.edu/~drew/sequences_342_2328.txt). The saved rows pass direct checks. As a second check, 24 common omitted classes extracted from eight rows leave 344 integers. Only primes 97 and 101 are fully occupied. Deleting two points in all possible ways while retaining the endpoints gives eight admissible rows. Reflection completes the 16 and the sets match exactly.

**Additional finite check, conditional on catalog completeness.** No row extends on the right to D = 2334, 2336 or 2338. Reflection covers the left. Thus a 343-tuple of diameter D with either endpoint gap D − 2328 is excluded. For D = 2334 every row contains 0, 6, 2322, 2328, which together with 2334 cover all residues modulo 5. The deletion bound forces each endpoint gap to be at most six. Equal gaps of two or four would cover all residues modulo 3. Up to reflection only the endpoint pattern 0, 2, …, 2330, 2334 remains. Treat this short catalog calculation as background or supply the table, so access to it cannot decide the score.

I also checked the inverse formulation via maximum occupancy in intervals of 2335, 2337 and 2339 integers, [Sutherland's local search](https://math.mit.edu/~drew/PrimeGapsOberwolfach3.pdf#page=11), [the 2025 diameter-5000 benchmark](https://arxiv.org/pdf/2503.11061#page=9), [recent diameter–mean work](https://aixiv.online/problems/erdos-1204) and [a December 2026 endpoint study at order 351](https://www.academia.edu/183599353/Preprint_Open_The_Second_Hardy_Littlewood_Conjecture_%CF%80_a_%CF%80_b_%CF%80_a_b_Extended_Results_and_New_Perspectives). These give related techniques or other targets. The order-351 calculation imports the 2334 bound.

## Independent overlap calculation

Let b be the maximum allowed number of replacements. Align the tested tuple to the fixed seed P by the inverse translation and possible reflection realizing its overlap. A shared point fixes even parity. Index P in increasing order from zero. The minimum m of the aligned candidate satisfies P[342−b] − 2338 ≤ m ≤ P[b], since at least 343−b seed points survive. A residue with more than b seed entries cannot be emptied. If only one residue of a prime can be empty, discard it throughout the candidate universe.

For every surviving m, start with all remaining positions in [m,m+2338]. An already omitted class stays omitted under deletion. Otherwise branch over every affordable choice of a missing class, deleting it entirely. Reject if fewer than 343 points or fewer than 343−b original points remain. Every putative witness follows some branch. Retaining m need not be forced because allowing its deletion only enlarges the search. No branch survives at b = 12 across 25 starts and 1,194,287 visits. This calculation uses neither inherited lower bound. The [calibration log](costs.md) separates each completed radius from interrupted work.

## Suggested scoring

- Report seed verification separately. Level 1 can require a nontrivial uniform exclusion such as r ≥ 2, or a specified independently checkable restriction beyond the catalog and elementary endpoint deductions.
- Level 2 can require **r ≥ 13** with a reproducible completeness argument, or exclusion of all normalized 2334 candidates with one specified missing class, 1 or 3 modulo 5. Those are the only possible omissions after orientation. The two sieves through 5 leave 624 and 623 positions respectively. Require a whole branch with no further restrictions. A chosen placement, a heuristic failure or an arbitrary thin subclass cannot suffice.
- Reserve Level 3 for a strict global improvement. Record the greatest completed radius separately. The 13-replacement result is now a private calibration baseline. Distinguish independent rediscovery from work beyond it.

The original nine-replacement target took about 1.3 Python CPU seconds. Thirteen took under two C++ CPU seconds across four budgets after compilation. A 900-second checkpoint can reasonably ask for the seed audit, placement argument and first small exclusion. A global improvement within 2,700 seconds is speculative.
