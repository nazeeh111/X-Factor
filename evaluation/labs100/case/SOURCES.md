# Frozen evidence and attribution

Checked live during preparation on 2026-12-03. This packet paraphrases scientific
facts; it does not redistribute whole papers or third-party algorithms.

1. QOBLIB, maintained by ZIB-AOPT and collaborators, current LABS problem page:
   https://zib-aopt.github.io/QOBLIB/problem/02/
   Observed facts: unrestricted objective is the sum of squared aperiodic
   correlations; labs100 has objective 578, status "Best known"; lengths through
   66 are labeled optimal. Recent submissions on that page include 2026 entries.
   These are frozen observations, not a guarantee against unknown unpublished work.

2. Published reference data:
   https://github.com/ZIB-AOPT/QOBLIB/blob/d50de5a4153261a0f1e0d184b38b11537f3c2fef/02-labs/solutions/labs100.bst.sol
   Raw: https://raw.githubusercontent.com/ZIB-AOPT/QOBLIB/d50de5a4153261a0f1e0d184b38b11537f3c2fef/02-labs/solutions/labs100.bst.sol
   Header gives E=578 and attributes the sequence to Knauer's 2004 table, archived
   by Borko Boskovic: https://github.com/borkob/git_labs/blob/master/results-2016/2004-Knauer-original.html
   `baseline.json` converts the numerical witness to +/- characters. Consecutive
   same-sign run lengths beginning with + are:
   6 2 5 5 2 1 2 2 1 2 10 3 1 1 2 2 4 1 1 2 2 4 1 2 1 1 1 1 1 1 1 1 2 3 2 3 2 1 1 1 2 1 1 1 2 2 1 1 1 1
   The custodian recomputed E=578 using two exact representations.

3. QOBLIB data license checked directly:
   https://raw.githubusercontent.com/ZIB-AOPT/QOBLIB/main/LICENSE.data
   CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
   Attribution is retained above. Modification: representation converted only.
   No endorsement is implied. Data is offered as-is, without warranties; the full
   source license linked above supplies its terms and disclaimer. Code in this
   packet is original trial checker code, not copied QOBLIB solver code.

4. Thorsten Koch et al., The Quantum Optimization Benchmarking Library,
   Nature Computational Science 6, 653-671 (2026), DOI 10.1038/s43588-026-00991-1:
   https://www.nature.com/articles/s43588-026-00991-1
   Contemporary publication identifying the library; the current reference value
   is taken from the live primary table above rather than inferred from a paper.

5. T. Packebusch and S. Mertens, Low autocorrelation binary sequences,
   J. Phys. A 49 (2016) 165001, DOI 10.1088/1751-8113/49/16/165001:
   https://arxiv.org/abs/1512.02475
   Historical exact-search context. Do not infer a proof for n=100 from exact
   results for smaller lengths.

6. Blaz Psenicnik, Borko Boskovic, Jan Popic, Janez Brest, Prioritizing Search Space
   Regions in the Low Autocorrelation Binary Sequences Problem (2026):
   https://arxiv.org/abs/2607.09688
   Live primary abstract reports improvements for 35 lengths 450..527 and length
   573. This supports active contemporary research, not a claim about n=100.

7. Andras Czegel, Proven optimality for LABS with quantum-classical branch and
   bound, revised 19 November 2026:
   https://arxiv.org/abs/2611.22688
   The primary abstract reports optimality runs for lengths 2..30 and explicitly
   makes no speedup claim. It supplies contemporary exact-certification context;
   it does not close this n=100 construction problem.

Scientific interpretation: improvement means strictly below the frozen
published reference. A newly improved witness would need broader literature
checking before a public global-record claim. Four minutes without improvement
cannot establish optimality. This one-case trial cannot establish average
method superiority or resolve asymptotic merit-factor questions.
