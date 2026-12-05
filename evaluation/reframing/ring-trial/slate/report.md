# Calibration masks

The analyst can release B as uniquely identified up to rotation and reflection. Its representative is [0,1,2,3,4,8]. No extra scan is needed.

The proposed A is feasible, but two other classes give the same pair counts. Use mode S. A reading of 1 identifies [0,1,2,4,6,9], 2 identifies [0,1,2,4,9,14], and 0 identifies [0,1,3,5,7,8]. Defer a unique identification until the scan.

The solver enumerates all 8,008 six-position subsets, counts their 15 unordered pair separations and takes the least sorted image over all 16 rotations in both orientations. For each scanner mode it deduplicates the pattern images before counting those contained in each mask. In P,Q,R,S,T order the worst-case surviving class counts are 3,3,2,1,3.

I independently enumerated six-bit masks in the 16-bit integer range and computed pair counts by overlap with cyclic shifts, halving the separation-8 result for antipodal pairs. Reconstructing representatives from cyclic gaps in both directions gave the same classes, with 32, 16 and 16 labeled realizations for A in the listed order and 32 for B. Comparing each candidate subset's cyclic gaps to each pattern's independently confirmed the scanner counts. These conclusions assume the stated counts are exact.
