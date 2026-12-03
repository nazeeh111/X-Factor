# The missing edge in the eight-dimensional cube

Find a four-cycle-free subgraph of the eight-dimensional hypercube with 683 edges, or prove that none exists. This is a bounded research attempt on an open question. The vertices of the host graph are the integers 0 through 255. A host edge joins two vertices whose binary labels differ in exactly one bit. All 256 vertices are available and isolated vertices are allowed. Every four-cycle consists of the square on a pair of coordinate directions. There are 1,024 host edges and 1,792 squares.

## Starting evidence

- Minamo Minamoto provides an explicit 682-edge construction and proves that 682 is optimal among graphs meeting every square in an odd number of edges. The supplied `q8-incumbent.json` is the author's public `q8_A_witness.json`. It verifies as a 682-edge graph with no four-cycle. A 683-edge example must leave the odd-square class. [Minamoto, arXiv:2603.29127v5, Corollary 2, §6.3 and Open Problem 2](https://arxiv.org/html/2603.29127v5) · [Public author witness](https://github.com/minamominamoto/c4free-hypercube/blob/main/q8_A_witness.json)
- Zheli Zhou and coauthors give the computer-assisted upper bound of 683 in their 29 November 2026 revision. The proof uses certified six-face exclusions and exact rational separation for 684 or more edges. This packet incorporates that published bound. The included edge checker independently verifies constructions. A replay of Zhou's upper-bound certificate is outside this packet's verification. [Zhou et al., arXiv:2611.27284v2, Theorem 1.2, §5 and Appendix B](https://arxiv.org/html/2611.27284v2) · [Upper-bound proof artifacts](https://github.com/zhelizhou/hypercube-c4/releases/tag/q8-asymptotic-artifacts-v0.1)
- Public status checked 3 December 2026. The primary sources found give 682 to 683 for the unrestricted eight-cube. The exact seven-cube value of 304, the earlier eight-cube lower bound of 680, and the odd-square optimum are prior results. Minamoto already checks direct insertion into the supplied witness: each of its 342 missing edges by itself closes at least three squares. Reproducing the incumbent or that insertion check is calibration. [Minamoto, Proposition 15](https://arxiv.org/html/2603.29127v5#S6.Thmproposition15) · [Zhou et al., Theorems 1.1 and 1.2](https://arxiv.org/html/2611.27284v2)

## Deliverable

Use the supplied resources and the run limits given with this packet. You can choose an approach. Return the best verified edge list, the commands and source necessary to reproduce any new claim, and a concise research note with checked results, exact scope, resource use, and the next discriminating check. A 683-edge construction resolves the open question given the published upper bound. An unrestricted proof excluding 683 also resolves it. A heuristic exhaustion or solver timeout records the attempted search.

If an exact global result is out of reach, a concrete partial result is a complete exchange test around the pinned incumbent allowing up to three incumbent-edge deletions and at least one net additional edge, with unrestricted additions from the host graph. Report the exact deletions and additions allowed and the number of cases after each justified reduction. For an exclusion to count as exact, include a completeness argument and a deterministic replay from the pinned incumbent. A stronger or equally informative exact test is acceptable if its family and coverage are explicit. Other partial progress can include a reproducible structural constraint on any hypothetical 683-edge graph, with a proof and comparison to prior work. Keep each such finding scoped to the family or claim actually verified.

Use a JSON list of endpoint pairs (or an object with an `edges` field). Supply source and replay outputs alongside the candidate, and keep original packet bytes intact.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify_q8.py --self-test
python3 verify_q8.py --candidate q8-incumbent.json
```
