# 217 necklaces

Burnside’s lemma counts rotation classes by averaging the number of placements fixed by each of the 14 rotations.

- The identity fixes all C(14, 6) = 3,003 placements.
- A half-turn pairs opposite beads. Exactly three of the seven pairs must be blue, giving C(7, 3) = 35 fixed placements.
- Every other rotation has cycles of length 7 or 14. A fixed placement colors each cycle uniformly, so it cannot have exactly six blue beads.

The average is **(3,003 + 35) / 14 = 217**. Only rotations enter the average, so mirror images are counted separately whenever rotations cannot match them.

To reproduce by exhaustive enumeration, run `python3 check_necklaces.py` from this directory. [Enumeration script](check_necklaces.py) · [Checked certificate](receipt.json)

A fresh native agent received the original question in a newly registered project with saved preferences for autonomous research, isolated knowledge and results only. It created the checker, obtained a verified result in one committed round, and delivered this explanation. The project registration and workspace boundary were supplied as host context. Three controls cover the correct count, counting mirror pairs together and omitting the half-turn. From the repository root, run the following command.

```sh
python3 integrations/check_controls.py --config evaluation/journeys/necklaces/checker.json --goal-file evaluation/journeys/necklaces/objective.txt --controls evaluation/journeys/necklaces/controls.json
```

The [portable reproduction package](reproduction.zip) was exported from the verified native run. After extraction, its checksums and registered checker reproduce the count without an X Factor installation.
