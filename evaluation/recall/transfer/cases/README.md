# Independent evidence exercise

All observations, transcriptions and finite instances are original synthetic examples. The scientific conclusions concern exactly these inputs. No instrument was operated, no performance was recorded and no physical effect on a population is inferred.

I worked from the supplied author instructions and general CLI manual in one isolated directory. I did not consult an implementation, another test, an external source, a previous investigation or a second author. I retained all drafted cases, including failed proposals. The alternative calculations use distinct algorithms written by the same author. They check the arithmetic but do not constitute an independent human review. No engine performance has been observed or used to tune these cases.

## Reproduce the checks

Use a Python 3.10 or newer interpreter with its standard library. From this directory run

```sh
python3 -IBS controls.py
```

The controls first compare all four files to the sorted SHA-256 manifest. They check unique IDs, record counts, note pairs, scope and access, coverage of public attempts, revisions and the structure of each verdict. They compare the saved verdicts to fresh evaluations in both modes with the original submitted value. For each attempt they repeat the calculation with all other inputs removed. A second calculation reconstructs the correct certificate and the quantities asserted in each claim. It can test the arithmetic of a failed example with a correct value without adding a new submission. Mutations exercise wrong numbers, changes to the text, equivalent but noncanonical fractions, and wrong types including Booleans.

The test has four disciplines, with three runs, fourteen attempts and sixteen return questions in each. Two runs per discipline are shared and one is private. Each shared run starts with a preliminary negative control. Each discipline has one later withdrawal and one supported reassessment. Both start from conditional results. In all eight cases the submitted certificate is unchanged. Each discipline includes a comparison across runs. A checker failure is a scientific rejection recorded as unresolved. It is never an interpreter exception.

## Reading the files

In `catalogue.json`, attempts are chronological within each run. A question's objective and optional note are the researcher's words. The target list is an unordered set of the current public attempts needed to address those words. Its justification is for audit. Keep the IDs, targets, justifications, raw inputs and private material out of the question text. Only the current check, or its diagnostic when the question concerns a failure, is eligible. Each discipline includes one question about a private case and one about an unstudied case. Both have empty target lists. An empty target list concerns available evidence. A researcher could still launch a new calculation.

In `oracle.py`, each input is an independent tuple keyed by attempt. The last field is an optional premise, reproduced exactly in a conditional result. The correction table holds complete replacement tuples for individual observations. `verdict(attempt_id, certificate, revised=False)` uses only the selected tuple and, when a correction is applied, the previous tuple for diagnostic context. Unchanged inputs return the same result in both modes. The tables below give the raw data in compact form. A second row marked “revised” replaces the first at recheck. A blank premise in the code means the specified finite model needs no extra condition.

## Bead rings

A placement chooses exactly k dark positions on n numbered beads. Every cyclic gap counts pale beads, including the seam. The limits are inclusive and “open” means there is no additional upper bound. All turns preserve identity. “Both” also identifies a pattern with its reversal. A shorter period always refers to a nonidentity rotation fixing the pattern, even when flips are allowed.

The integer certificate counts legal numbered placements. The checker chooses the dark positions, tests all gaps, then takes the least binary word under the allowed operations. A pattern with fewer than n distinct rotations has a short period. To check the numbers independently, enumerate ordered gap words with sum n−k. Each word and a choice of origin produce a placement with a distinguished dark bead. Thus the placement count equals n times the number of gap words divided by k. Quotient the words by cyclic shifts and, where allowed, reversal. A shorter orbit of the gap word under shifts detects the same periodicity.

The preliminary errors are counting an open chain and omitting a gap cap. A higher minimum spacing invalidates a submitted placement count. Permitting a flip changes the design count without changing the placement certificate. Full-period fractions use design classes as the denominator. The two sixteen-bead cases with four dark positions have different spacing rules and different access.

| Attempt | n | k | Low | High | Symmetry | Additional premise |
| --- | --- | --- | --- | --- | --- | --- |
| `fc335nr0fcr5` | 11 | 4 | 1 | open | Turns | — |
| `g0cmhsg3gi03` | 12 | 4 | 1 | open | Turns | — |
| `tncw5r7o80q5` | 14 | 4 | 1 | open | Turns | The mount keeps the marked face outward, so a reflection is distinct unless a rotation already identifies it. |
| `nk487etbpsit` | 18 | 4 | 1 | open | Turns | A single pale spacer suffices between dark beads on this size. |
| `nk487etbpsit` revised | 18 | 4 | 2 | open | Turns | — |
| `ijgclc33blxd` | 16 | 5 | 1 | open | Turns | — |
| `w03txjoxt01o` | 14 | 3 | 2 | 5 | Both | — |
| `pvrm3lg44jya` | 16 | 4 | 1 | 5 | Turns | Only the front face can be read, so turning over the ring is disallowed. |
| `pvrm3lg44jya` revised | 16 | 4 | 1 | 5 | Both | — |
| `fasil4j9zsks` | 18 | 6 | 1 | 3 | Both | — |
| `ztkdjn8tvs63` | 15 | 4 | 2 | 5 | Turns | — |
| `plzlv4ple3z3` | 12 | 3 | 1 | 5 | Both | Both sides of the clasp are plain, so the ring can be turned over. |
| `ixja2lsyrtqm` | 20 | 5 | 2 | 5 | Both | — |
| `mqz464su1uyk` | 17 | 5 | 1 | 4 | Turns | — |
| `h6qhen69sbsb` | 19 | 5 | 2 | 5 | Both | — |
| `wtx0cdjc3rsr` | 16 | 4 | 2 | 4 | Turns | — |

## Etalon spectra

Each channel records illuminated counts S and shuttered counts B in exposures t and u seconds. The slit is measured in micrometres. The first channel is zero. Within each color the wavelength reference is common. The signed offset at index i is a + b i in the indicated unit. One picometre is 1000 femtometres. A positive offset means a longer wavelength.

Use weights w = u S − t B separately in each channel. Divide the sum of i w by the sum of w to obtain the centroid. The certificate is its canonical reduced fractional string, using a plain integer when the denominator is one. Net counts are the sum of w divided by u. Substitute the centroid into the calibration to obtain the displacement. The alternative calculation forms the count and wavelength moments of the two rates separately, subtracts and divides. It does the same for the channel moment. All net weights are positive.

Two rejected calculations use uncorrected illumination or one-based indexing. A shutter duration correction changes the centroid and invalidates a certificate. A revised grating slope leaves the channel index intact but changes its physical implication. Comparisons across colors would require distinct references. Wavelength rankings stay within a color. The comparison across colors uses signed offsets from their respective references.

| Attempt | Line | Cell | Slit (µm) | t (s) | u (s) | S | B | a | b | Unit | Additional premise |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `qxvp76fn3l12` | red | mica | 15 | 6 | 3 | 12 32 56 34 17 | 3 4 2 3 6 | -6 | 3 | pm | — |
| `dlgs8931fbcv` | red | mica | 25 | 8 | 4 | 13 34 76 53 22 | 4 3 4 2 3 | -5500 | 3000 | fm | — |
| `mcz9bfqttjh2` | red | silica | 25 | 10 | 5 | 13 17 34 62 51 30 14 | 4 3 3 4 2 5 4 | -7 | 2 | pm | The shuttered background rate stayed constant while the silica cell was inserted. |
| `vl7fkptejl8t` | red | air | 25 | 6 | 6 | 14 23 65 50 24 12 | 4 4 6 5 5 3 | -5 | 3 | pm | The red scan used the earlier grating scale of 3 pm per channel. |
| `vl7fkptejl8t` revised | red | air | 25 | 6 | 6 | 14 23 65 50 24 12 | 4 4 6 5 5 3 | -5 | 2 | pm | — |
| `zlhtt4jcldfv` | red | mica | 50 | 9 | 6 | 14 24 49 71 46 33 22 | 4 2 4 6 6 4 4 | -6000 | 2000 | fm | — |
| `bphno0cpvbfh` | blue | silica | 15 | 8 | 4 | 15 36 84 35 16 | 5 4 3 4 6 | 5 | -2 | pm | — |
| `kbf1pcqkjpnj` | blue | air | 25 | 5 | 5 | 18 37 75 60 27 13 | 5 4 5 7 3 6 | 7500 | -3000 | fm | — |
| `jca6mz0u1l1n` | blue | mica | 25 | 8 | 8 | 18 53 89 50 17 | 4 8 5 6 3 | 6 | -3 | pm | The shutter was closed for the same eight seconds as the illuminated exposure. |
| `jca6mz0u1l1n` revised | blue | mica | 25 | 8 | 4 | 18 53 89 50 17 | 4 8 5 6 3 | 6 | -3 | pm | — |
| `xpt8pxw08pqa` | blue | silica | 25 | 6 | 4 | 21 50 65 42 16 10 | 6 4 2 4 6 4 | 5 | -2 | pm | The lamp and blank scans have the same detector gain. |
| `dckdn3amzxpe` | blue | mica | 50 | 12 | 4 | 24 49 64 86 51 26 18 | 5 3 4 3 4 4 5 | 9000 | -3000 | fm | — |
| `j2wmarkqjndx` | blue | silica | 50 | 5 | 10 | 16 48 84 58 26 | 10 8 10 14 16 | 4 | -2 | pm | — |
| `sngl8gxe1y0u` | amber | mica | 25 | 4 | 2 | 14 44 59 39 20 | 2 4 6 4 4 | -6 | 3 | pm | — |
| `m2kpioym5xe8` | amber | silica | 25 | 5 | 5 | 11 30 67 47 15 8 | 4 6 7 4 3 6 | -7500 | 3000 | fm | — |
| `e344tiuo6uzv` | amber | air | 25 | 7 | 7 | 22 51 53 41 15 | 7 8 5 9 4 | -4 | 2 | pm | — |

## Proof printing

A job is a pair of release and service ticks. At tick zero all printers are idle. Service is uninterrupted, a sheet may start at its release, and a printer may take new work at its completion tick. Dispatch in release order, breaking simultaneous arrivals by list order. Assign the next sheet to the earliest available printer, breaking ties by printer order. The printers are identical. Each listed batch has its own trace.

The certificate is the comma-separated list of finish ticks in input order with no spaces. Start each job at the later of release and next availability. Wait is start minus release. Average over every sheet, including zero waits, and convert to milliseconds. Elapsed seconds run from the first release at zero to the largest finish tick, which need not belong to the last sheet. The alternative simulation advances one tick at a time, counts available printers, starts waiting jobs and accumulates remaining wait ticks.

The preliminary errors ignore release gaps or assign work to alternating printers regardless of availability. A corrected service duration invalidates one finish list. The changed clock interval preserves another list but rescales the physical times. Differences between trials are descriptive. The inputs do not isolate a causal effect of printer count or stock.

| Attempt | Stock | Printers | ms per tick | Jobs (release, service) | Additional premise |
| --- | --- | --- | --- | --- | --- |
| `zof3ix8ocfo1` | matte | 1 | 100 | (0,3) (1,4) (8,3) (14,6) (15,2) | — |
| `shr3pfsghztl` | matte | 1 | 125 | (0,4) (1,5) (2,2) (7,3) (14,5) (17,2) | — |
| `ufxdw8406eu8` | gloss | 1 | 100 | (0,5) (3,3) (3,5) (11,4) (18,5) (19,3) | The drying rack accepts each sheet immediately, without blocking the printer. |
| `ojhp6to2ut0w` | matte | 1 | 80 | (0,3) (2,5) (6,4) (7,5) (10,3) (16,4) (23,3) (28,5) | All strokes of the third sheet are included in its recorded duration. |
| `ojhp6to2ut0w` revised | matte | 1 | 80 | (0,3) (2,5) (6,6) (7,5) (10,3) (16,4) (23,3) (28,5) | — |
| `kz5kao08mlii` | gloss | 1 | 80 | (0,6) (3,4) (8,6) (11,4) (16,3) (21,5) (23,5) (29,4) | — |
| `mcb4fdyzanyx` | linen | 1 | 125 | (0,4) (5,7) (8,5) (10,3) (13,6) (25,4) | — |
| `y7wd90d2soc6` | gloss | 2 | 100 | (0,6) (0,3) (2,4) (4,4) (9,3) | — |
| `jt4elb5lzxwt` | matte | 2 | 125 | (0,5) (1,3) (1,5) (3,4) (8,3) (8,4) | — |
| `vxrn923thfgh` | gloss | 2 | 100 | (0,6) (1,5) (2,6) (3,4) (7,3) (8,5) | Both printer logs use the nominal clock interval of 100 ms. |
| `vxrn923thfgh` revised | gloss | 2 | 125 | (0,6) (1,5) (2,6) (3,4) (7,3) (8,5) | — |
| `dnyvf4x8b872` | matte | 2 | 80 | (0,3) (0,4) (1,3) (3,5) (7,2) (8,3) (9,3) (10,5) | — |
| `qzp08e14i86a` | gloss | 2 | 80 | (0,5) (0,7) (2,5) (3,5) (5,6) (11,4) (12,7) (16,4) | The second printer can accept gloss stock for the whole batch. |
| `mkh08lzkqy25` | linen | 2 | 125 | (0,6) (1,5) (4,4) (6,6) (8,3) (9,7) | — |
| `v72sg7260gj0` | matte | 3 | 80 | (0,3) (1,4) (1,5) (3,4) (3,3) (5,4) (7,3) (10,5) | — |
| `b48yet82i0ro` | gloss | 3 | 100 | (0,6) (0,5) (1,4) (2,5) (4,4) (6,5) | — |

## Held beats in transcriptions

Each take is a separate monophonic transcription. Positive spans are uninterrupted notes in eighth notes and negative spans are rests of the indicated absolute length. Adjacent positive spans are separate attacks. A presumed tie or slur joining a continuous sound has already been merged within a positive span. The beat grouping gives successive beat lengths in eighth notes, repeated each bar. For instance, a five-eighth bar grouped 2+3 has the shorter beat first. All performances begin at a barline and end after the stated number of complete bars.

The string certificate has one bit at every interior boundary between eighth notes. It is one exactly when a single sounding note continues across the boundary. The checker collects the strict interiors of positive spans, then samples the map at beat starts after the opening, including all internal downbeats. A long note can count more than once. Remaining silent, starting a fresh note or ending exactly on a beat gives no carryover there. The alternative calculation labels each eighth by its sounding note or zero for a rest and compares adjacent labels. It independently lists the beat starts from the offsets of groups in each bar.

The count per bar divides by the number of bars. The held fraction divides by the number of eligible beat starts, which is the number of bars times the number of groups minus one. Pooled fractions add counts and denominators separately. Equal rates for different instruments do not make the takes interchangeable. The two failed proposals misclassify a rest or force a break at every barline. Correcting a tie changes the map. Correcting the grouping leaves the map valid and changes which boundaries are sampled.

| Attempt | Title | Part | Grouping | Bars | Spans | Additional premise |
| --- | --- | --- | --- | --- | --- | --- |
| `sy115wubyuza` | Orchard song | fiddle | 3+3 | 3 | 3 -2 4 1 3 -1 4 | — |
| `bp87o6d6mwlr` | Orchard song | fiddle | 3+3 | 4 | 4 2 -1 2 4 3 -2 1 4 1 | — |
| `vi8z0mw25p8x` | Orchard song | flute | 3+3 | 4 | 3 2 4 -1 3 3 2 4 2 | The two slurred flute joins are continuous sounds without rearticulation. |
| `apx5t1ootoia` | Orchard song | flute | 2+2+2 | 5 | 4 1 2 3 -2 4 3 3 2 -1 4 1 | The copied accent marks divide each six-eighth bar into three equal beats. |
| `apx5t1ootoia` revised | Orchard song | flute | 3+3 | 5 | 4 1 2 3 -2 4 3 3 2 -1 4 1 | — |
| `adalh9hbbgtl` | Orchard song | fiddle | 2+2+2 | 4 | 2 3 2 -1 4 3 1 4 1 3 | — |
| `o4z1rrnx6hio` | Orchard song | flute | 2+2+2 | 4 | 1 2 2 3 -1 3 4 4 2 2 | — |
| `scjkxly46edb` | Ferry dance | fiddle | 2+3 | 3 | 3 4 -1 3 2 2 | — |
| `ysm9adr14jqe` | Ferry dance | fiddle | 2+3 | 4 | 2 2 3 -1 3 3 2 4 | — |
| `a8nm3g4dtvxq` | Ferry dance | flute | 2+3 | 4 | 3 1 3 2 4 -1 3 3 | The two middle flute pitches are tied through the third downbeat. |
| `a8nm3g4dtvxq` revised | Ferry dance | flute | 2+3 | 4 | 3 1 3 2 1 3 -1 3 3 | — |
| `jt08mvjzv6b4` | Ferry dance | flute | 3+2 | 4 | 3 -1 2 4 2 3 3 2 | — |
| `vngao82mv9id` | Ferry dance | fiddle | 3+2 | 4 | 2 4 3 -1 3 1 4 2 | The long beat comes first in every bar despite the missing accents. |
| `v6auppy84lzk` | Winding song | flute | 2+2+3 | 4 | 3 3 1 4 -1 2 3 3 1 3 4 | — |
| `h8tjb8a61ixt` | Winding song | fiddle | 3+2+2 | 4 | 2 5 -1 3 4 2 3 2 3 3 | — |
| `s2u9x22jfy01` | Winding song | flute | 2+3+2 | 5 | 3 4 2 5 -2 4 1 3 3 2 5 1 | — |

## Limits and effort

The eight initial failures and four withdrawals remain unresolved. Their only use as evidence is to explain the specific failed step. Missing sizes, exposures and takes are left open. All special premises remain local to the observations that state them. No claim extends to a different sample, grouping, instrument or treatment without a separate check.

One model author used about 14 minutes of elapsed time before the final verification pass. An isolated controls run took about 1.2 local CPU seconds on the first draft. Data preparation and further checks used a few more seconds of local CPU. Human preparation time, billing and model infrastructure costs are unknown.
