# Scope and negative checks

This is a finite neighborhood calculation for one incumbent. The event
being excluded is a schedule at horizon 1782 within the stated total
inversion budget. The calculation gives no upper bound on the cost of
moving to a strict improvement, no proof of global optimality and no
priority claim. Its cardinality premises are credited to the supplied
question. Neither their analogues at 1783 nor older searches at 26 and 27
enter the argument.

The witness itself has earliest fixed-order makespan 1783. A separate
topological check of all 435 order choices at distance one finds
51 with the same makespan, 383 worse and one cyclic. Swapping zero-based
ranks 3 and 4 on machine 0 is an example with unchanged makespan. The
movement premises must be disabled in these positive controls.

### What the checks cover

* The input digest, every route, the durations, machine and job precedence
  inequalities, and the witness makespan are checked before replay.
* The machine routine is compared with exhaustive permutations on 600
  randomized blocks of 2 to 8 ranks. Operations outside the block occupy
  fixed unit slots, so they cannot hide a change of order. Both feasibility
  and every reported extremum are compared. The number of feasible
  samples may vary with the standard library implementation of shuffle.
* The cost-bound routine is challenged with 10,000 boxes containing known
  admissible count vectors. The fixed order must be accepted at 1783 and
  rejected at 1782 without the cardinality premises. A cost-one box with
  a known feasible order must be accepted at 1783. Local time reversal
  must give the corresponding reversed extrema.
* The replay script checks that the second implementation rejects a false
  one-leaf contradiction, an unresolved marker and an out-of-range time
  split. It then checks the saved tree. Optional regeneration compares the
  entire regenerated string.

### Explorations that did not establish an exclusion

* Allowing at most three inversions on every machine left overlapping
  local supports under job-bound propagation alone. These supports did
  not provide a schedule.
* I tried rederiving cardinality information by capping a subset of
  machines and applying interval workload tests to all others. The
  relaxation left 93 open pairs of fixed machines, 195 open subsets of
  eight machines capped at one, three open subsets of thirteen capped at
  two, and the single case of fifteen capped at three. For example,
  fixing machines 5 and 6 left the other machines too unconstrained.
  These four trials used 1.782 CPU seconds together. Their outcomes
  neither prove nor contradict the supplied premises.
* An exploratory search with the aggregate premises disabled and exact
  machine calculations only up to four inversions was stopped at its
  30,000-node limit at budget 28 after 15.633 CPU seconds. It yields no
  bound. Five other relaxed trials together used 36.380 CPU seconds.
  Dropping expensive machine checks left unresolved profiles, including
  `1 1 5 2 1 1 1 5 2 0 2 1 3 2 2` in a budget-29 trial. The exact
  budget-29 tree covers that profile. No such relaxation is used to
  label a leaf closed in the exact certificate.
* An initial replay completed the second numerical check and then failed
  while removing an empty temporary directory. The script was changed
  to use individual temporary files. The accounting retains the cost of
  the first attempt.
