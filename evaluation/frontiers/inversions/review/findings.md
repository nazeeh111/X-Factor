# Ta32 independent check

Given the four stated width counts, a strict improvement needs at least 28 machine inversions. At 1782 all 16 cases closed in 685 calls and 5,894 propagation sweeps. This is conditional on the width premises. It gives no improved schedule and no exclusion at 28.

Assign slots in increasing order of actual width. Each width b dominates its corresponding slot from the multiset 0, six 1s, five 2s, two 3s and one 4. The inversion count k dominates b by the intermediate ranks argument. The slots sum to 26. Through 27 there is either no surplus or exactly one machine has k equal to slot plus one. Thus k ≤ 5 and k − b ≤ 1. I used the lead's slot suggestion and machine priority. This implementation tries slots in numerical order, reserving capacity only for singleton domains.

Insertion of ranks in increasing order uniquely generates every permutation within the inversion budget. The inserted rank adds exactly the number passed to k and updates b from their differences. For each machine order, propagate release times forward and required tails backward. Reject orders missing the horizon. Take operation-wise minima over the remaining orders in each direction, then propagate along jobs. The sum of minimum inversion costs also bounds any completion. The search returns OPEN if these tests leave a complete slot assignment unresolved. OPEN alone would give no feasible witness.

The validated input from replay.data() and replay.validate() matched packet SHA-256 43d24cd53512be6b0c575b98a655fa2a7410b80474bcd308b56e5e412208cd36. Controls checked all 7,258 rank patterns by direct pair counting, rejected the posted orders at 1782, and retained them with every posted start inside its window at 1783. The other control rows cover only the generator's restricted domains. The checker assumes this validated input and fixed bound 27.

The [replay driver](../replay.py) supplies those validated operations to both programs, checks the control output and requires the recorded exclusion. Run it from the repository root.

```sh
python3 -IBS evaluation/frontiers/inversions/replay.py
```
