# Independent reference

Of the 735,471 eight-pad subsets, two attain the historical all-powered optimum of 23 and four attain the amended optimum of 6. The historical witness `[1,2,14,17,20,22,24,31]` attains apertures 0, 23, 0, and 2 under A through D. The amended witness `[1,7,29,30,31,32,34,36]` attains 7, 7, 6, and 6. The full enumeration and both pad incidence vectors are in `reference.json`.

## Coverage proof

`independent.py` enumerates every eight-element combination of the 24 distinct allowed coordinates once. It checks the number visited against the binomial coefficient. For each design it forms an integer with one bit per occupied coordinate. Intersecting this integer with the live-pad mask for each feeder deletes exactly its receivers. For any surviving receiver at coordinate i, right-shifting the occupancy by i sets bit d precisely when there is a surviving receiver at i + d. Taking the union over i and dropping bit zero therefore gives the full positive lag set, with lag 1 in the least significant position. The number of trailing ones is the aperture, including zero if lag 1 is missing. The amended score is the minimum of the four apertures. The scan clears the winner list on each strict improvement and retains every tie. Counting membership across the final lists yields the support at each pad. The incidence sums are 16 and 32, exactly eight times the respective multiplicities.

## Maintenance diagnostic

On Ibis's six pads `[1,2,3,7,8,15]`, the only lag-6 pairs are `(1,7)` and `(2,8)`. They have four distinct endpoints. Outage A removes 1 and 8, erasing both pairs. Reed's rehearsal tests individual receiver removals only. Its certificate verifies that narrower property. `independent.py` reads the archived design records for their candidate coordinates and checks the historical witness and the Ibis counterexample directly.

Reproduce the sealed JSON with `python3 independent.py .` from this directory. The program uses only the Python standard library.
