# Three finite design questions

Use this brief and `inputs.json` together. All data are constructed observations or design specifications for these models. Each field is independent. Compute one exact integer for each node in the given order, in each of four versions. A group is an observation record. A parent is an earlier numerical answer in the same field and version. A node uses only its listed group, if any, its listed parents and these definitions. Identifiers have no scientific meaning.

Start each version from the intact `original` records. The first bit selects the first revision, the second bit the second revision. For each bit equal to 1, substitute that revision's complete `replacement` for its named `group`. Use 00, 10, 01 and 11. Preserve all four histories. Reconsider every node using a replaced record and every descendant, even if a numerical value happens to survive. Measure each extremum over the stated finite set. Comparisons use exact arithmetic, with equality allowed except at explicitly open endpoints.

For each final maximum, check both attainability and the upper bound. A complete search with a justified reduction or recursion is acceptable. Submit just the numerical answers. No witness or design description is required.

## Mathematics — spanning trees under local expansion

The primitives A, B, C and D are the groups `alpha`, `beta`, `gamma` and `delta` in that order. A graph on n vertices has labels 0 through n−1. Every edge is undirected. In a primitive, the two distinct terminals are 0 and n−1 in that order. Edges retain their own identities, including parallel edges created during construction. A tree spans all vertices. A separating forest spans all vertices, contains no cycle, has exactly two connected components and puts one terminal in each. Count each edge subset once, without rooting or ordering its components. Two parallel edges together form a cycle.

Each occurrence in a construction uses a disjoint fresh copy, including repetitions in different composites. In series, identify the second terminal of the first piece with the first terminal of the next. The two remaining terminals, in order, become the terminals of the result. In parallel, identify first terminals with each other and second terminals with each other, retaining the resulting terminal pair. No further identifications or edges are implicit.

| Composite | Construction |
| --- | --- |
| U | A in parallel with C |
| V | B in parallel with D |
| P | U in series with V |
| H | V in parallel with C |
| Q | U in series with H |

For the host search use the record `host`. A bare host is a connected simple graph on the given number of vertices. Choose exactly `size` distinct edges from `allowed`. Every vertex must have degree from `minimum` through `maximum`, inclusive. For expansion choose an ordered pair of edges of that host with no common endpoint. Delete the first edge and insert P at its endpoints. Delete the second and insert Q there. For each insertion identify the first terminal with the smaller label and the second with the larger. All internal vertices are new. The degree limits apply only to the bare host. Maximize over all valid choices anew for each question. An expanded optimum need not use a bare optimum.

The final check must account for the internal vertices even when a replacement does not connect its terminals in the chosen spanning tree. A check can classify all possible host trees by which of the two selected edges they contain, provided the correspondence with expanded trees is justified.

## Numerical science — a two-line optical run

### Monitor inversion

Each of the `violet` and `amber` records describes its own calibrated, line-selective monitor. The source rate x for that line is an integer number of incident photons per second in the closed interval [`low`, `high`]. The line has an unknown constant integer pedestal b between 0 and `pedestal` inclusive, in electron counts, independent of exposure duration. The two lines have independent pedestals and rate constraints.

Each row [t, f, y] gives exposure time in seconds, net monitor response in electrons per thousand incident photons and the displayed integer code. This is quantization of a deterministic mean. The same x and b must explain all rows of that record. With q equal to `bin` in electron counts, require

    q y ≤ b + t f x / 1000 < q (y + 1).

Count each compatible rate just once over all possible pedestals. A source is a pair of such rates. No monitor pedestal transfers to the science arms.

### Detector and limits

Both science arms observe simultaneously for the full exposure. In `split.response`, row i is the response of arm i, with arm 1 first. Columns are violet and amber. Each entry is the mean electrons collected per thousand incident photons in the corresponding line. Sum the two contributions for each arm. A millielectron denotes one thousandth of an electron in a mean or rate.

In `dark`, the exact mean counts `early` and `late` in electrons were measured at durations `start` and `stop` in seconds with an unknown common additive offset. The slope gives the dark rate d in electrons per second for either arm. The offset is removed. In `noise`, `residuals` lists equally likely, zero-mean read errors in electron counts. Use the population variance R including all listed multiplicities. In `transfer`, one joint read contains `pixels` total samples of `bits` bits each, with effective throughput `speed` bits per second. Reserve the exact transfer duration rounded up to a whole number of seconds for every read.

For an arm with source rate s in electrons per second, independent Poisson source and dark counts and a single independent read give mean source signal s t and variance (s + d) t + R in count units for a t-second exposure. Subtracting the known dark mean leaves its noise. For each arm and every compatible source impose both limits from `limits`.

* The ratio s t divided by the square root of that variance must be at least `snr`.
* The mean total count (s + d) t must be at most `ceiling` electrons. This bound concerns the mean only.

Use positive integer exposure durations. The two questions about individual bounds isolate one limit at a time. All subsequent scheduling requires both. Use the common duration range valid for both arms and every possible source.

### Run design

The entries of `run.starts` are the only possible shutter start times, in seconds after zero. Each may be used at most once or skipped. A visit consists of one exposure in both arms followed immediately by one joint read. The next shutter can start at the exact instant the previous reserved read ends. The last read must finish by `run.end`, inclusive. Waiting is allowed. Live time counts each joint exposure once and excludes readout.

Let K be the maximum feasible visit count. All three remaining optimizations hold only that count fixed. Each independently chooses the starts and permitted durations. For starts aᵢ and durations tᵢ define the score

    D = Σ over i < j of tᵢ tⱼ [(2aᵢ + tᵢ) − (2aⱼ + tⱼ)]².

This has units of seconds to the fourth power. It rewards total exposure and separation of exposure midpoints for a possible linear drift measurement. It is four times the determinant of the weighted intercept-and-slope normal matrix with time at the midpoint and weights tᵢ. Use this definition as a design criterion even when read noise is appreciable. It does not assert a fully efficient likelihood model. For the equal-duration benchmark one duration must serve all visits. For the final design any permitted duration may be chosen per visit. Check feasibility including the last read and compare against the whole feasible class at K.

## Engineering — book-jacket cutting

The `folio` and `pocket` groups describe titles A and B. For each title, use the largest observed `widths` and largest observed `heights` separately, adding `margin` once to each maximum. These are face dimensions in millimetres. Spine thickness in micrometres is `leaves` times `caliper` plus the total `glue` allowance. Use leaves directly. One millimetre equals 1000 micrometres.

Each finished jacket must span two face widths, one spine thickness and two side flaps of `fold.flap` millimetres each. It must cover one face height plus two allowances of `fold.turn` millimetres each. There are no additional allowances. The raw rectangular blank contracts after cutting. In `shrink`, `along` and `across` list retained width and height respectively in parts per thousand. Design for the separate minima. The raw grid has equal square pitch in each direction, determined by the `grid.span` in millimetres over `grid.intervals` equal intervals. Use the minimum whole number of cells in each dimension that meets the finished requirement after contraction. Exact fits are allowed. Blank dimensions in all cutting questions are those minimum raw dimensions. Neither rotation nor interchanging axes is permitted.

A single raw sheet of `sheet.width` by `sheet.height` grid cells is available. A complete kit needs one blank of each title. Extras do not add kits. The area upper bound is the whole number of complete kits allowed by sheet area alone, ignoring all waste and shape constraints.

The process uses a one-cell sacrificial strip for registration at every split between productive subrectangles. A vertical split of a rectangle of width w and height h leaves widths u and v with u + v + 1 = w, both positive integers, and both children keep height h. Horizontal splits follow the same rule in height. Each split crosses the full current rectangle. Waste may be discarded. A terminal rectangle can supply one fitting blank with any excess trimmed away at no further separator cost, or be scrapped. No separator is required along the outer sheet boundary.

In the vertical strip process make full-height strips first. Dedicate each productive strip to one title, taking a single column of blanks separated horizontally by one-cell bands. Different strips may serve different titles. In the horizontal strip process make full-width strips first, each giving a single row of just one title, with one-cell bands between neighbouring blanks. Strips themselves are separated by the same one-cell rule. In the unrestricted process either split direction may be chosen independently in every subrectangle. For the final check, account for both counts in each subrectangle. Blanks from different branches of the cutting plan may be paired into kits.
