# Independent replication of the amended observations

The observations, units and finite models determine a single integer for every question. Each version starts from a fresh copy of the original. The first bit replaces amber, the calorimeter or the counter in its own field. The second replaces blue, the plateau data or the print stock. Both replacements apply in `11`. I recomputed every result from the current group, its immediate parent integers and the constants in the brief.

## Packing

A collision means the centre difference equals an offset difference in the same layer modulo 36. Fold each nonzero difference to its shorter arc and set bit `distance − 1` once, including just one bit for the antipodal distance. Use bitwise OR to combine layers.

Translate a maximum set to contain 0. Delete the origin and its conflicts. Pick a remaining vertex of largest conflict degree. Taking it contributes one and deletes its closed neighbourhood. Skipping it deletes just that vertex. The two branches exhaust all possibilities. An edgeless pool fits in full. This recursion finds the exact independence number up to a cap. The cap is valid since a layer of width w uses w distinct sites per centre, and adding layers keeps the earlier restrictions. Reaching the cap proves optimality.

I separately checked the optima using occupied sets tagged by layer, directly adding disjoint translates. Original and revised amber witnesses are `0 1 4 5` and `0 4 9 13 18 22 27 31`. Both blue stencils fit `0 1 2 18 19 20`. Copper fits every third site. The three-layer witnesses below also attain the two-layer optima. Direct search excluded larger sets.

For counts, enumerate each rooted target-size subset once in increasing site order. Every labelled k-set contributes k incidences with a chosen centre. Multiply the number containing 0 by 36/k. Take the smallest bit pattern among all rotations, adding reflected images for dihedral counts. Reflection acts on rotation classes as an involution. For R rotation classes and D dihedral classes, 2D − R are fixed. Direct enumeration of all labelled maxima and cyclic shifts and reversals of their gap sequences gave a separate check.

| Version | Rooted | Labelled | R | D | Fixed | Best pairs | Least largest gap in edges | Winning gaps up to dihedral symmetry |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 00 | 16 | 144 | 4 | 4 | 4 | 2 | 13 | (4,13,6,13) and (6,11,6,13) |
| 10 | 15 | 135 | 5 | 4 | 3 | 2 | 9 | (9,9,9,9) |
| 01 | 12 | 108 | 3 | 3 | 3 | 3 | 17 | (5,9,5,17) |
| 11 | 19 | 171 | 6 | 5 | 4 | 4 | 13 | (5,5,13,13) and (5,13,5,13) |

Start each gap sequence at 0 and take partial sums until the return. Score every favoured unordered pair. The largest gap includes the final clockwise arc. In `10` the equispaced design has only nine distinct translates. Another best-pair class has gaps (4,14,4,14) and loses the second test. In `01` minimising gap first gives 13 instead of 17. In `11` distinct pairs at the same distance are essential.

**Dependencies.** Widths and earlier maxima in `h2b y7j c5e k8c g6a` supply bounds. Each maximum is recoverable from its mask alone. Both constituent masks matter at each union. Copper adds distance 1 or 2 depending on amber. The maximum size used in `r9x e1t p0f w8m t3z n7s` defines the candidate set and can be recovered from the joint mask. Both class counts enter `d5k`. The supplied best pair count and gap impose successive filters in `t3z n7s`, recoverable by reoptimising. The common maximum stays four across all revisions although the eligible sets change.

## Pulsed heating

I tested the full integer calibration ranges. For each candidate I computed the absolute residual on each recorded row and compared maximum, sum and parameter in order. Two candidates tie for each minimax value. The original calorimeter chooses 51 over 50 J/K by sums of 6,500 against 7,000 mJ. After revision it chooses 54 over 55 by 3,000 against 3,500 mJ. The plateau chooses 5 over 6 W/K by 2,500 against 3,100 mW, then 6 over 5 by 2,100 against 2,500 mW. No final tie remains. Minimising the original calorimeter sum first would give 52. Repeated temperatures count as distinct observations.

The draw is 21,160 mW and 19,044 mW reaches the tile. Two seconds cost 42,320 mJ of electricity. With D = C + 2G the update is (Cθ + 2P)/D with P zero when off. Uninterrupted heating gives (P/G)(1 − (C/D)^t) mK at slot t. The equilibrium minimum uses the largest G. I checked full-drive samples and first hits across all nine pairs, flooring only after converting to µK. In `11`, C = 55 and G = 7 give exactly 992 mK at slot 2. Raising the lower bound by 1 mK leaves zero uniform passes there.

For each fixed pair I split the active word after slot 7. Keep every passing prefix with numerator n over D⁷, retaining distinct words for repeated n. After j more slots, including the three forced zero bits, the numerator over D^(7+j) is C^j n + D⁷ B_j, where B_0 = 0 and B_j = C B_(j−1) + 2P_j D^(j−1). Each bound cuts out a closed interval of integer n by ceiling at the lower end and floor at the upper. Intersect these intervals and join each suffix to every prefix in range. This covers 16,384 words per model. Intersection by word across models enforces a single common programme. A separate rational update followed every word through slot 17 even after failed bounds.

| Version | Passes at fitted pair | Uniform passes by on-slot count | Winning word in time order | Hottest terminal (C,G) | Ceiling in µK |
|---|---:|---|---|---|---:|
| 00 | 598 | 2 with 8, 8 with 9 | `11010110101010` | (52,4) | 1,349,767 |
| 10 | 677 | 2 with 8, 13 with 9 | `11010110101010` | (55,4) | 1,365,185 |
| 01 | 427 | 1 with 9, 14 with 10, 2 with 11 | `11001111011010` | (52,5) | 1,173,017 |
| 11 | 460 | 15 with 10, 5 with 11 | `11111101011010` | (55,5) | 1,211,528 |

For each minimum-cost word take the maximum exact terminal fraction over the grid, then minimise across words and round up to whole µK. Bounding the entire collection of minimum-cost words would give 1,415,755 µK in `11`. The brief selects the best word. Dropping the minimum-cost filter happens to preserve the terminal optimum here. That coincidence cannot justify omitting the filter. Dropping the final cap admits two extra uniform passes in `10`. All four fitted pairs alone admit a minimum of eight on slots. Testing only the four corners happened to preserve the pass sets here, as checked against the full nine-pair intersections. Monotonicity in C requires care because a pulse received k slots ago contributes a factor C^k/(C+2G)^(k+1) whose derivative has the sign of 2Gk − C.

**Dependencies.** The calibration parents in `d5x r2n f8y j6t` are conditioning optima recoverable from each raw series. `e2g` can recompute its supplied draw from the heater group. `m4w` needs draw and duration. Equilibrium `v3b` uses G and heat alone. `x8r t8f n1h` require both fitted parameters and heat with just their respective sample index or threshold. `u6s c0f l3p p7e h8k` use the dynamic inputs and protocol. The last two condition on the minimum count, itself recoverable. `b9d` uses subtraction since the grid includes the fitted pair. `a5j` uses the minimum count and electrical cost per on slot.

## Scrolling exhibit

The gate gives 4 × 1,024 + 504 − 700 = 3,900 pulses. Divide by marks per revolution and multiply by 60,000 divided by the gate duration in milliseconds to obtain 900 or 936 motor rpm. A strip speed of 12,000 mm/min divided by 100 or 96 mm per roller turn gives 120 or 125 roller rpm. Axis offsets 27,000 and 36,000 µm give 45,000 µm spacing. Twice the spacing divided by the 1,000 µm module gives 90 teeth per mesh.

Each tooth count has a unique complement. Distinct reducing meshes are disjoint, so 22 meshes give 22 × 21 = 462 ordered assemblies. Per roller revolution the other shafts make d/c and bd/(ac) turns in magnitude. The least common multiple of their reduced denominators is the first repeat. A separate check scanned integer roller turns 1 through 115 for both integrality conditions. Exactly 304 assemblies meet phase. For example (21,69,34,56) repeats in 17 turns and its reversal in 119. Their speed ratios coincide.

For motor and required roller speeds M and T, worst ppm error at drift radius r is 10⁶ (|M a c − T b d| + r a c)/(T b d). The maximum absolute affine error occurs at a closed endpoint. I checked both endpoints separately with rational speeds. Set r to 0 for nominal and 9 for drift. Test 25,000 ppm inclusively. For each allowance search retain all geometrically eligible assemblies subject only to the indicated phase condition, and compare ceilings before breaking ties.

| Version | Nominal passes with phase | Drift passes with phase | Nominal minimum with phase, ppm | Drift minimum without phase, ppm | Drift minimum with phase, ppm | Earliest winning assembly (a,b,c,d) | Repeat in roller turns |
|---|---:|---:|---:|---:|---:|---|---:|
| 00 | 8 | 4 | 9,759 | 19,662 | 19,662 | (23,67,25,65) | 115 |
| 10 | 6 | 0 | 17,392 | 27,174 | 27,174 | (21,69,27,63) | 3 |
| 01 | 6 | 4 | 6,897 | 14,146 | 16,828 | (32,58,18,72) | 4 |
| 11 | 8 | 2 | 11,344 | 20,850 | 20,850 | (23,67,25,65) | 115 |

In `10` both orders of (18,72,30,60) have exactly 25,000 ppm nominal error. The quoted drift test admits none, yet the allowance still exists. In `01` the best unrestricted order (23,67,26,64) repeats in 299 turns. The phase-compliant winner has reverse-stage period 16. In `00` and `11` the reverse order also wins at exactly the 115-turn boundary. Requiring fewer than 115 would raise the respective limits to 24,683 and 25,865 ppm. Each version's best integer limit ties two orders at the same exact error. These observations alone could not detect every implementation that broke ties before taking ceilings.

**Dependencies.** The counter group can reconstruct the parents in `n8u f0p` and the plate reconstructs the spacing supplied to `w7k`. Both components enter `b5s`, and speed and circumference both enter `x4b`. `e0r l9d` require the rack and tooth sum. The mesh count suffices in `p3n` because complements are unique. `u6h v4z i3g k7q a1t d8c` use the rack, tooth sum and both speeds. The optimum supplied to `d8c` selects the integer tie set and could be recomputed. `m8x` subtracts counts since the drift interval contains nominal speed.

## Scope and replay

The parent lists suffice for all questions. Some encode reusable bounds or conditioning values, so the lists need not be minimal. Eight packing, four thermal and nine engineering answers stay constant across versions. A changed observation can matter even when its descendant integer stays fixed. Reconstructing masks, calibrations, pass sets or feasible assemblies is verifiable partial progress. An optimum additionally needs attainment and exclusion. The conclusions are conditional on the finite models, with no extrapolation to physical uncertainty beyond the stipulated ranges.

**Cost and independent checks.** The initial generation of 240 integers took 0.48 process CPU seconds on Python 3.14.7. A reverse-order replay with read-only inputs took 0.48 CPU seconds for the calls. A separate computation using direct occupancy, shaft-turn tests and rational trajectories took 19.75 process CPU seconds including setup. It reused the 24 distinct parameter pairs across the four grids and covered 393,216 model and active-word combinations. All 240 integers agreed. These figures exclude drafting, additional probes and final packaging.

From the private directory with the unmodified `input` and `output` subdirectories, run this with Python 3.10 or newer. It verifies the manifest, recalculates every answer and compares the exact integer results.

```sh
python3 -B - <<'PY'
from copy import deepcopy
from hashlib import sha256
from json import loads
from pathlib import Path

dest = Path("output")
names = ["independent.py", "results.json", "review.md"]
manifest = (dest / "SHA256SUMS").read_bytes()
assert manifest == "".join(
    sha256((dest / name).read_bytes()).hexdigest() + "  " + name + "\n"
    for name in names
).encode("utf-8")
print(sha256(manifest).hexdigest())
from output.independent import answer

data = loads(Path("input/inputs.json").read_bytes())
computed = {}
for field, record in data.items():
    computed[field] = {}
    for version in ["00", "10", "01", "11"]:
        groups = deepcopy(record["original"])
        for bit, change in zip(version, record["revisions"], strict=True):
            if bit == "1":
                groups[change["group"]] = deepcopy(change["replacement"])
        row = computed[field][version] = {}
        for node in record["nodes"]:
            parents = {name: row[name] for name in node["parents"]}
            value = answer(field, node["id"], groups.get(node["group"]), parents)
            assert type(value) is int and node["id"] not in row
            row[node["id"]] = value
        assert len(row) == 20
expected = loads((dest / "results.json").read_bytes())
assert len(computed) == 3 and computed == expected
assert all(type(v) is int for field in expected.values()
           for row in field.values() for v in row.values())
print("240 integers checked")
PY
```
