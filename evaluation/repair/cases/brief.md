# Three investigations with amended observations

All three are finite models. Treat their inputs as stipulated data. No outside measurements or conventions are needed. Each field of `inputs.json` has an objective, its original observation groups, two amendments and an ordered set of questions. Answer every question with one integer under each version.

## Reading the record

The left digit of a version selects the first amendment and the right digit selects the second. Use `00` for the original, `10` for the first change only, `01` for the second only and `11` for both. Start each version from the original. A digit of 1 replaces the named group in full with its replacement object. Preserve the original and the other versions. A correction can change a condition without changing the value of a particular answer.

A question's `group` names its direct observations, if any. Its `parents` are earlier results in the same field and version. Each question can be checked using those numbers, its own group and the definitions here. The identifiers have no mathematical meaning. Use exact comparisons, inclusive endpoints and no intermediate rounding. Conversions described as exact are integral in the supplied records. A floor gives the greatest integer at or below a value. A whole-unit upper bound uses a ceiling.

A final optimum needs both attainment and exclusion of better candidates. Check the finite sets described below, accounting for ties and symmetries. Only the requested integers need to be submitted.

## Mathematics — packing a common set of centres

Use a labelled cycle with sites 0 through 35. All site arithmetic is modulo 36. A layer is a stencil of distinct offsets. A centre at site x occupies the sites x + a for every offset a on that layer. Distinct centres must occupy disjoint sets on each required layer. Layers do not conflict with one another. The centres form a set, and the same set is used on every required layer. Each stencil has one fixed orientation.

The distance of two distinct sites is the smaller of their two circular separations in edges. A distance d is forbidden if centres at 0 and d collide on any required layer. Interchanging the two centres and translating preserves collision, so testing d from 1 to 18 suffices. The mask is a dimensionless integer. Add 2 raised to the power d − 1 once for each distinct forbidden distance d. The least significant bit corresponds to distance 1. A mask for several layers represents their union of forbidden distances.

A maximum set has the greatest cardinality possible under the layers named in the question. The sites occupied on a single layer give a counting bound. Adding a layer cannot increase a maximum. These bounds allow a descending search, testing all sets at a size or finding a witness. A nonempty feasible set can always be translated to include 0. For counts, take care to restore the labelled multiplicity or identify the relevant classes.

* Labelled sets distinguish different subsets of the 36 sites.
* Rotation classes identify sets related by adding any constant.
* Dihedral classes also identify sets under reflection x ↦ −x followed by any rotation. Apply symmetry to the centres. The stencils stay fixed because feasibility depends only on distances.
* A rotation class is fixed by reflection if the reflected set is a rotation of the original set. Rotations preserving a set are allowed.

The preference test is restricted to maximum sets for all three layers. Count one point per unordered pair of distinct centres whose distance occurs in `focus.favoured`. Repeated distances on different pairs score separately. First maximise this count. At that count, minimise the largest clockwise gap between successive centres, including the return to the start. A gap counts edges along that arc, even if it is longer than the other arc. For one centre the gap is the full circumference. Count the dihedral classes satisfying both optima. One exact check is to classify the maximum sets by their circular gap sequences up to cyclic shift and reversal.

## Numerical science — a colour tile under pulsed heating

Model the tile as one lump with excess temperature θ above a fixed bath. Use mK for θ, J/K for heat capacity C, W/K for thermal conductance G, mJ for energy and mW for power. Multiplying C or G by θ in these units gives mJ or mW respectively. One mK equals 1,000 µK.

### Calibration and input power

In `calorimeter.observations`, each pair gives an exact temperature rise in mK during an insulated test and a recorded heat input in mJ. Predict that input as C times the rise. Search integer C from 35 through 75. In `plateau.observations`, each pair gives an exact steady excess in mK and the recorded steady heating power in mW. Predict the power as G times the excess. Search integer G from 3 through 10.

Fit each series independently. Minimise the largest absolute prediction error on the recorded energy or power scale. Among tied candidates, minimise the sum of absolute errors on that same scale. Then take the smallest parameter. Count every row, including repeat observations at the same temperature.

The fitted pair defines a separate uncertainty test. For each parameter use its fitted value and the values one unit below and above it. Take all nine combinations, holding a chosen pair fixed throughout a run. A uniform pass uses a single common programme for every pair. The fitted pair itself is one of the nine.

Each slot lasts two seconds. The heater draws the product of the listed voltage and current while on. Convert the product of millivolts and milliamps to mW by dividing by 1,000. The fraction `permille` divided by 1,000 reaches the tile as heat. An off slot has zero draw and zero heat input from the heater. Electrical energy counts all the draw, including conversion losses.

### Model and tests

Start at θ₀ = 0. With heat P in mW during slot t, use the following discrete balance exactly.

    C (θ_t − θ_{t−1}) = 2 (P − G θ_t)

Heat loss uses the ending excess. Apply the same equation during unpowered slots. No interpolation or physical error allowance is part of the model. A full-drive question uses uninterrupted on slots from the bath without any protocol limits. Equilibrium is the limiting excess at constant full drive. A first-reaching time counts whole slots through the first slot end where the specified lower bound holds for every model.

A programme is a binary word of length `active`, one on or off choice per slot, followed by exactly `passive` forced off slots. Slot numbers start at 1. The following protocol bounds all use mK.

* At every slot end, including passive slots, the excess is at most `peak`.
* At the end of slot `sample` the excess is at least `samplemin`.
* At every slot end from `viewfirst` through `viewlast` it is at least `viewmin`.
* At the last passive slot end it is at most `endmax`.

Passes at the fitted pair alone are counted without testing any of the other pairs. For the final design, minimise the number of on slots in a uniform pass. All on slots have the same positive electrical cost. At this minimum, minimise the largest terminal excess over the uncertainty set and give the least integer upper bound in µK. To certify this result, inspect the binary words and all relevant models. A prefix failing an applicable bound cannot be repaired by extending that word. The comparison remains exact if one tracks θ as an integer numerator over (C + 2G) raised to the slot number.

## Engineering — a scrolling print exhibit

The motor drives a feed roller through two external gear meshes in separate planes. All gears and shafts are ideal rigid bodies. There is no slip or compliance. Only the specified inventory, geometry, phase and speed conditions apply.

### Observations and dimensions

The motor encoder advances a modulo-1024 counter by one for each mark. The readings immediately before and after the gate are `opens` and `closes`. The recorded number of crossings from 1023 to 0 is `rollovers`. The disk has `marks` marks per motor revolution. Treat the accumulated pulses as an exact angular measurement over `gatems` milliseconds. Use the resulting average as the nominal motor speed in revolutions per minute (rpm).

Each printed frame advances the strip by `pitchmm` millimetres, and the desired rate is `permin` frames per minute. The roller advanced the strip by `travelmm` millimetres in exactly `turns` roller revolutions. Infer its effective circumference and the roller rpm required for the specified strip speed.

The motor shaft and roller shaft share the axis `plate.main` and can turn independently. The intermediate shaft is on `plate.counter`. Each array gives horizontal and vertical coordinates in µm. Each gear has pitch diameter equal to its tooth count times the common module `moduleum` in µm. Pitch circles in a mesh are externally tangent at the given shaft spacing.

### Assemblies and repeat

The rack contains one gear of each listed tooth count. An ordered assembly (a, b, c, d) uses four distinct gears identified by their tooth counts. The motor pinion a drives b on the intermediate shaft. Gear c is fixed to b on the same shaft and drives d on the roller shaft. Require a < b and c < d. Both meshes must fit the axis spacing. The speed magnitude of each driven gear is that of its driver times the driver's tooth count divided by the driven tooth count. Swapping complete stages gives a different assembly whenever the new assignment satisfies the rules. Do not count different initial angular alignments as separate assemblies.

Start with a reference mark on each shaft. The repeat period is the smallest positive integer number of roller revolutions after which every shaft has made an integer number of turns. Merely aligning teeth is insufficient. Phase compliance means this first repeat occurs within 115 roller revolutions, including the endpoint. There is no requirement to repeat at exactly turn 115. For a direct test, try whole roller turns in order and work back through both meshes.

### Speed and decision

Test nominal speed alone where requested. For drift, allow every real motor speed from 9 rpm below nominal to 9 rpm above nominal, inclusive. Error in parts per million (ppm) is one million times the absolute difference between actual and required roller rpm, divided by required roller rpm. The quoted tolerance is 25,000 ppm. A pass requires error at most that tolerance over the specified speed set.

An allowance question asks for the smallest nonnegative integer ppm limit that would permit a design. Optimise over the indicated assemblies without imposing the quoted tolerance in advance. For the final decision require phase compliance and the full drift interval. First minimise the sufficient whole-ppm limit, then minimise the repeat period among all assemblies attaining that integer limit. Compare limits after taking the ceiling of each assembly's exact worst error. A certificate can exhaust all ordered assemblies, check repeat by integer turns, and bound the error on the entire interval using the linear speed relation.
