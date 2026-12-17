# What would a 48-vertex network have to look like?

Suppose links are undirected, every vertex has at most four neighbors, and every pair is at most three hops apart. **At order 48, the shortest cycles have length six, every vertex is on one, and no pair has four different three-hop paths.** These constraints can reject proposed networks. The [earlier trials and prior-work check](../limits/prior/engineering/REVIEW.md) give the range **41–48**. Existence at 48 is still open.

This work followed the 32 timed investigations. No score changed. The [published reference](https://leapsinbounds.org/constants/degree-diameter-4-3/) lists 41–50. The [closest earlier exclusion](https://arxiv.org/pdf/1010.5658#page=18) uses defect two. Here the deficit from the 53-vertex Moore bound is five. See both reviews for coverage and limitations. Priority remains unverified.

## Argument

1. From each starting vertex $p$ there are 53 non-backtracking walks of at most three edges, including the empty walk. Write $w_p(x)$ for the number ending at $x$. The budget is $\sum_x(w_p(x)-1)=5$, so a triply reached endpoint costs two. The [square proof](square.md) excludes triangles and squares. In the equality case of a square, the two induced matchings cannot connect the last twelve vertices within three hops.
2. The [pentagon proof](pent.md) bounds how often the two sides of a layer can meet. A single with two neighbors in the last layer requires its own edge to a double. These edges consume at most $t$ ends at doubles, including when double–double edges are present. In the four surviving cases some attachment would have to carry three full doubles or violate the distance restrictions. [Adversarial review and independent enumeration](adversary/REVIEW.md)
3. Every vertex starts two walks to a repeated endpoint. Their union must contain a cycle. Girth at least six forces both paths to have length three, sharing only their endpoints. The root thus lies on a six-cycle.
4. A separate specialist [excludes four such paths](four-paths.md). A second reader [caught a gap](paths/REVIEW.md) in the one-arrow case. A path endpoint can supply two colors at once. The corrected consequence 2 checks the endpoint's own distance requirements. This is the change to line 36 of the reviewed text. The [independent checker](paths/check.py) also rules out all 91 multisets of arrows without relying on that consequence.

For each root the 36 length-three paths now reach 31 vertices with multiplicity at most three. If $t$ endpoints have multiplicity three then $5-2t$ have multiplicity two. Hence $t\in\{0,1,2\}$ and the number of six-cycles through that vertex is $5+t$. Counting their six vertices shows the network must contain 40 to 56 such cycles.

## Replay and withdrawal

Run from the repository root with Python 3.11 or later.

```sh
python3 -IBS evaluation/frontiers/network48/adversary/check.py
python3 -IBS evaluation/frontiers/network48/paths/check.py
python3 -IBS evaluation/frontiers/network48/replay.py
```

The first program considers all 720 matchings on one square axis and 225,079 pentagon incidence patterns. Of those patterns, 525 pass the counts and triangle screen. None admits the necessary attachments. Both relaxed controls have solutions. The second program checks projected walks and tracks the sizes and label parities of the paths and cycles that could remain after taking out four three-hop paths. The finite programs rely on the written reductions.

The original [six-round question](objective.txt) was open during a host interruption and the rename. Before using a verifier we recovered the identical opening packet, request ID, file digest and six remaining rounds. Two submissions then registered the square and pentagon arguments. The later four-path exclusion has its own review and receives no credit in that run.

The last command replays the two [submissions](responses.json) in a temporary project. The [verifier](check.py) binds the reviewed text, invokes the independent computation and carries assumptions into the dependent claim. It returns conditional findings. It cannot formally check the written arguments. Changing 48 to 47 in the second document withdraws only its result. Editing the first blocks both. Restoration needs one checker call in each case. Full retesting must agree with the two restored claims and leave all earlier submissions intact.

## Work that did not establish the result

A sampled spectral relaxation admitted possibilities at order 48. One exploratory search stopped after five million nodes. A revised search finished but is unnecessary for the arguments above. We exclude these from proof credit. The two numerical explorations took about 30.1 and 18.4 process CPU seconds. The two enumeration attempts used about 7.8 and 13.2 child CPU seconds. These figures omit authoring, installation, compilation, model computation and review. The first withdrawal test expected stale entries in the current-claims view and failed after 5.09 CPU seconds. Reading the full trace for stale entries fixed the test. A complete repeat used 11.59 CPU seconds and 307.51 elapsed seconds on the shared Mac.
