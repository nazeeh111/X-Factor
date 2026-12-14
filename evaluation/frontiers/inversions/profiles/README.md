# The first Ta32 search at higher inversion budgets

Even after all fifteen inversion counts are known, checking each machine in isolation can leave a spurious profile. At budget 32 the first such failure was

```text
3 3 1 3 2 1 4 2 2 3 1 4 1 0 2
```

The counts sum to 32. Eliminating them took one additional split on the order of two overlapping operations. Continuing that way excluded every total through 33. A [separate implementation](../splits/README.md) went further using splits on integer start times and produced a certificate checkable without running either search.

## Reproduce a success and a failure

Run from this directory on a POSIX system with Python 3.10 or later and a GCC or Clang C++17 compiler. First [recheck the four premises](../README.md#evidence-and-limits) on the archived instance. [The driver](replay.py) also checks the derived input against every operation in the other implementation.

```sh
python3 -IBS replay.py 26
python3 -IBS replay.py 32 --stop-at-profile
python3 -IBS replay.py 32
python3 -IBS replay.py 33
```

The second command expects failure at the specified counts. It rejects an exclusion, a timeout, a different profile or the wrong number of branches. A successful driver exit here means the failure has been reproduced. The other three commands must actually exclude their budgets. Budget 33 can take more than an hour on a shared host.

## Calculation

On one machine, vertices of the [first program](first.cpp) record a subset of operations already placed and their accumulated cost. Choosing the next rank charges the number of still available smaller ranks. A mask at a vertex records which final costs can be reached. Forward earliest completions and backward latest starts check whether any of those costs can meet the current time windows. A small cache reuses answers only after matching the machine, cost mask and all thirty release and deadline pairs. Job propagation and the [level-count inequalities](../splits/argument.md) narrow the windows and costs until contradiction or stability.

Try thresholds 1, 4, 3, 2 and then larger values in increasing order. For a machine still spanning the threshold, one branch restricts its count below the threshold and the other to at least that value. Once a single cost remains on each machine, look at two operations on the same machine overlapping at their earliest starts. If operation A precedes B, then B must start no earlier than the current earliest completion of A and A must complete no later than the current latest start of B. Tightening these two bounds preserves every schedule in this order. Repeat with the opposite order in the other branch. If neither a split nor a contradiction can be found the program reports an unresolved leaf. It never credits the earliest starts as a feasible solution without checking their orders.

## Costs and limits

| Through | Nodes visited | Closed leaves | Order splits | Process CPU, s |
| ---: | ---: | ---: | ---: | ---: |
| 26 | 247 | 124 | 0 | 0.235 |
| 27 | 1,817 | 909 | 0 | 1.565 |
| 28 | 7,275 | 3,638 | 0 | 5.825 |
| 29 | 19,623 | 9,812 | 0 | 17.780 |
| 30 | 60,013 | 30,007 | 0 | 53.980 |
| 31 | 167,111 | 83,556 | 0 | 158.963 |
| 32, stopped at profile | 119,168 | 59,572 | 0 | 154.555 |
| 32 | 471,909 | 235,955 | 16 | 454.205 |
| 33 | 1,193,941 | 596,971 | 426 | 1,193.460 |

These are individual search times before adding argument checks and combining the two stopping modes. They omit compilation, small prototypes, alternative branch orders and a stopped budget-28 search with 5,473 visited nodes. Fresh runs with the packaged source reproduced all node and cache counts through 33 and the budget-32 stop. The stopped search used 153.075 CPU seconds and took 577.428 seconds elapsed including the build and controls. The complete reruns at 30, 31, 32 and 33 used 53.987, 158.660, 445.430 and 1,201.650 search CPU seconds. At 33 there were 110,851,716 lookups and 20,239,671 cache hits.

The prefix recurrence and width premises are shared with the later proof. Agreement is evidence against an implementation-specific error. These are post-trial searches and supply no credit toward a timed solution.
