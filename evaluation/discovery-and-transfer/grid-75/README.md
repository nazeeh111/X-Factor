# No three in a line on a 75 × 75 grid

How many lattice points can you place without three on a straight line? The row bound is 150. Both researchers retained the given 148-point construction. Their best attempts at 149 placed the same extra point at (40, 74), creating exactly two collinear triples. The unrestricted interval remains **148–150**. [Source construction and related investigations](prior-art.md)

| Independently checked outcome | Direct | X Factor |
| --- | ---: | ---: |
| Largest valid set | 148 | 148 |
| Fewest triples in a submitted 149-point set | 2 | 2 |
| Registered local-exchange score (out of 2) | 2 | 2 |
| Exploratory deletion radius at which two triples were proved optimal | 10 | 11 |

Both runs used the same model and reasoning setting, source coordinates, tools and scoring rules. Each had eight wall-clock minutes and up to 180 seconds of sequential search. Each wrote its own exact search. Within the window, direct completed radius 10 and X Factor completed radius 11. After the cutoff, the referee ran the direct solver to completion at 11 and confirmed the result. One paired run and an exploratory endpoint cannot establish a general framework advantage.

**What radius 11 means.** Any 149-point set that omits at most 11 points of this particular seed contains at least two triples. A valid 149-point set must change more of the seed or come from a different construction. The preregistered endpoints tied. The exact prior-art scope and earlier public exchanges are documented separately. [Prior-art audit](prior-art.md)

## Replay

Download the [frozen study](study.zip) and extract it into an empty directory. From the extracted `no-three-grid-75` directory, run:

```sh
python3 audit/controls.py
python3 audit/grade.py
```

The archive includes the preregistration, shared inputs, timestamped witnesses and both search implementations. Its README gives the commands to recompute the deeper exclusion, gap constructions and native research receipts. The historical native replay uses revision `d2eac802f29c1787022478df6b4bd4107797acd7`. The frozen verifier would classify a 149-point valid set as partial progress; neither arm reached that case.

For the direct researcher’s original search commands, recreate its working filename first. From the extracted `arms/u` directory, run:

```sh
cp deposits/61e999ea65037ac46f8bf25b8776f94d9fef22e49ed4aa4778ffe5fc55a215c6.json single.json
```
