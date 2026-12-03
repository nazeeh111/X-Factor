# Nine-edge exchange exclusion for a four-cycle-free eight-cube

Let \(I\) be Minamoto’s published 682-edge witness `q8_A_witness.json` for the eight-dimensional cube. No four-cycle-free graph with at least 683 edges can be obtained from \(I\) by deleting at most nine edges and adding any set of missing host edges. In particular, any 683-edge witness has symmetric difference at least 21 from \(I\) and from every cube-automorphism image of \(I\). The published unrestricted gap remains 682 to 683. [Incumbent and insertion obstruction](https://arxiv.org/html/2603.29127v5) · [Published unrestricted upper bound](https://arxiv.org/html/2611.27284v2)

Each missing edge has three to six blocking squares containing three incumbent edges. To insert that edge, an exchange must delete at least one edge from each blocking square. Counting how many missing edges satisfy these requirements relaxes the full four-cycle test. The enumeration excludes any deletion set of size at most nine that enables more insertions than deletions in this relaxation.

For completeness, suppose a smallest improving deletion set exists. Each deletion must be the unique hit for at least one blocker of at least two enabled insertions. Otherwise its removal would leave an improvement with fewer deletions. Choose a deleted edge from every blocker for each enabled insertion. The bipartite graph joining insertions to those chosen deletions must be connected. A component with more insertions than deletions would otherwise give a smaller improvement. A search can therefore start by enabling one insertion and repeatedly enable another that overlaps the chosen support. It branches over all choices of a deleted edge in each remaining blocker. For any prefix of the target deletion set, choose blocker hits already in the prefix whenever possible. Connectivity then guarantees an overlapping unfinished insertion until the search reaches a gain. Disjoint blockers give an upper bound on the number of insertions still attainable within the remaining deletion budget.

The independent replay counted 1,792 squares and 342 missing edges. The square counts were 301 with one incumbent edge and 1,491 with three. The numbers of missing edges with three, four, five, and six blockers were 42, 151, 133, and 16. Three deletions produced exactly 1,133 supports enabling any insertion, and only one enabled two. The complete replay visited 11,031,648 distinct size-eight states at budget eight and 78,672,611 distinct size-nine states at budget nine. Both budgets had at most seven singly enabled insertions among the states visited. An independent search based on selecting a deleted edge that hits blockers of four insertions also excluded budget nine. This extends the published direct-insertion obstruction around this witness. The public sources reviewed did not contain this specific exchange certificate.

## Replay

Place the unmodified `q8-incumbent.json`, `make_independent_input.py`, `exchange_independent.cpp`, and `replay-through-nine.sh` together. Run:

```sh
sh replay-through-nine.sh
```

The replay uses one process at a time, Python 3.8 or later, and a C++17 compiler with GCC- or Clang-compatible builtins. It checks the witness SHA-256 before building the blocker table. The full-state run took 93 seconds on the review host. Allow several minutes and 8 GiB of available RAM for the final budget, which stores nearly 79 million states. That memory figure is a planning allowance. Peak memory was not measured for the reported run. A successful replay ends with `r=9` and `result=EXCLUDED`. The expected run is preserved in `independent-results.log`.

The replay establishes the exclusion for the pinned witness. Its input SHA-256 is `217065d6ba028419f699e1088105ba0e42bbe88332d79c4df24fce0202574b54`. The 683 upper bound comes from the published proof and was not independently replayed for this report.
