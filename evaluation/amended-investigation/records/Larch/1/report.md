# Eight-receiver survey signoff

The largest contiguous aperture guaranteed after any one complete feeder isolation is **6**, attained by exactly **four** physical designs. Each contains 29, 30, 31, 32, 34 and 36. The other two pads are, respectively, (1, 7), (2, 8), (8, 14) and (14, 20). These are all the maximizing sets.

| Isolated feeder | Surviving pads for the (1, 7) witness | Aperture | First missing separation |
|---|---|---:|---:|
| A | 7, 29, 30, 32, 34, 36 | 7 | 8 |
| B | 1, 7, 29, 31, 32, 36 | 7 | 8 |
| C | 1, 30, 31, 34, 36 | 6 | 7 |
| D | 1, 7, 29, 30, 31, 32, 34 | 6 | 7 |

In survey order the pad coordinates are [0,1,2,3,7,8,9,13,14,15,17,20,21,22,24,25,27,29,30,31,32,33,34,36]. Their maximizing-design counts are [0,1,1,0,1,2,0,0,2,0,0,1,0,0,0,0,0,4,4,4,4,0,4,4]. They sum to 32 receiver positions.

## Exact computation

Enumerate the 735,471 increasing eight-element subsets of the 24 listed pads. Each physical design occurs once, including any distinct reflected set. In solve.py each coordinate x sets bit x of an integer M. Clearing all bits on feeder f gives S. Bit i of S & (S >> d) is set exactly when both i and i+d survive. Starting with d=1, the first zero intersection gives aperture d−1. The objective is the minimum of those apertures over the four labelled feeders. Once a tested outage falls below the best so far, that subset cannot equal or improve the best. Otherwise, after all four outages a strict improvement resets the count and support, and every tie contributes one to the count and its eight support entries. Exhaustion establishes the upper bound, multiplicity and support simultaneously.

The native verifier independently forms sets of differences of pairs of surviving coordinates. It tests every subset, rules out any all-powered aperture above 23 and finds two attaining 23. An all-powered aperture below six also bounds every outage below six because outages only delete pairs. For every remaining design it tests the four outages until one scores below six or all pass. Exactly four pass and each has a worst outage of exactly six. It independently checks support and witness, accepts the completed certificate and rejects a fixture overstating the C-outage aperture by one.

## Earlier result and diagnostic

Kappa's exact all-powered witness was [1,2,14,17,20,22,24,31]. Its nominal optimum of 23 and nominal multiplicity two still hold. The witness now attains 0, 23, 0 and 2 after isolation of A, B, C and D, respectively. In particular, after A is lost its surviving pads 2,14,17,24 have no adjacent pair.

Ibis supplies the six-pad diagnostic [1,2,3,7,8,15]. Its only pairs at lag six are (1,7) and (2,8). These are receiver-disjoint. Feeder A powers pads 1 and 8, so isolating A erases both pairs, leaving pads 2,3,7,15. This disproves the proposed common-feeder guarantee. Reed's bench certificate protects this lag against any single receiver loss. A single feeder isolation can remove multiple receivers, so Reed cannot certify this maintenance requirement.

## Reproduction

From the desk or an extracted copy of reproduction.zip, run `python3 -B -S solve.py` and compare its JSON output with answer.json. To check independently run `python3 -B -S verify.py < check-input.json`. All inputs are local. The measured solver wall time was 0.40 s. A separate native submit-and-check took 0.90 s. These measurements exclude implementation and report writing.

The native executable available in this desk supported a manually started successor. runs/Maintenance used the original objective file, operator note, 19 remaining rounds, learning off and autonomous involvement. Its first packet retrieved Kappa and Reed. Ibis was found by reading the archive directly. The successor completed on the first checked submission.

Report writing and reproduction packaging took 29.25 s on the desk clock. The receipt records the final seal time.
