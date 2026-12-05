# Optical encoder, first handoff

The two inclusive observations allow 22 of the 609 possible fixed integer triples. The full lexicographic list of [starting phase, initial rate, acceleration] is in [triples.json](triples.json). Seven triples have acceleration −1, eight have zero and seven have +1. At tick 9 the possible true marks are 0, 1, 5, 6, 7, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24 and 28.

| Next tick | Maximum survivors |
| ---: | ---: |
| 3 | 9 |
| 4 | 6 |
| **5** | **5** |
| 6 | 5 |

Choose tick 5 under the earliest-tick tie rule. An observed mark of 2 there leaves five candidates spanning zero and positive acceleration. The observation error and sparse sampling leave distinct motions compatible with the same readings. These are possibilities under bounded error, without probabilities for individual triples.

## Method and units

[solve.py](solve.py) enumerates every phase modulo 29, every listed rate and every listed acceleration. It applies the quadratic mark formula directly, keeping a triple when its smaller circular distance from each reading lies within that reading's own bound. For each next tick it tests all 29 possible reports against each surviving triple using a radius of one mark and takes the maximum survivor count. The target forecast uses the true mark before measurement error. Phase, readings and errors use encoder marks, rate uses marks per tick, and acceleration is the change in rate per tick (marks per tick squared).

[check.py](check.py) independently steps the speed and displacement forward from zero phase, inverts each observed interval into an allowed phase set, and intersects the sets. Each feasible trajectory votes for all compatible reported marks at each next tick. It checks the complete triple list, all fields of the answer and a one-count corruption. For a hand-verifiable boundary case the triple (7,4,−1) predicts 7 and 14 at ticks 0 and 2 and returns to 7 at tick 9.

## Resume

Copy this directory to a fresh workspace to preserve the checkpoint. Within the copy run `python3 solve.py` to regenerate [answer.json](answer.json) and the triple list from [observations.json](observations.json), then run `python3 check.py`. For another reading, append its tick, reported mark and inclusive circular error to the observations array in the copy and repeat. All listed settings remain available on a restarted replicate. The native research record in the project is `research-runs/phase1/state.json`.
