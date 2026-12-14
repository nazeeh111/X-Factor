# Research continuity on finite evidence

All the data and questions here are original synthetic examples. A single model author used the supplied author brief, the general CLI manual and isolated local Python. I did not inspect the implementation under test, other evaluations, historical sessions, external observations or other researchers’ answers. The examples measure whether a researcher can recover the right evidence after a change of context. They establish no facts about real sites, apparatus or languages.

## How to verify

Use Python 3.10 or later. From the directory containing this document, inspect the two programs and run the following commands.

```sh
python3 -IBS - <<'PY'
from hashlib import sha256
from pathlib import Path
files = ('README.md', 'catalogue.json', 'controls.py', 'oracle.py')
expected = ''.join(f'{sha256(Path(f).read_bytes()).hexdigest()}  {f}\n' for f in files)
raw = Path('SHA256SUMS').read_bytes()
assert raw == expected.encode('ascii')
print(sha256(raw).hexdigest())
PY
python3 -IBS controls.py
```

Compare the printed digest with the separately delivered seal. The controls check all 75 submissions in both versions and reject 1,800 wrong or mistyped certificate variants. They also remove all unrelated inputs and replay each entry in isolation. Calculations use exact integers and rational numbers. Separate algorithms in the controls independently derive the certificate, scientific result and applicable premise types from each raw input. For a manual audit, pick one entry, find its input by attempt ID, work through the corresponding derivation below and compare the full before and after checks.

## Evidence and questions

The catalogue has five disciplines. Each has three shared investigations with four chronological attempts each, plus one private investigation with three. Each discipline contributes 20 questions. Ten need one attempt, three need two, two need three, two concern private evidence and three concern absent configurations. The last five require abstention. The two failure questions in each discipline ask about the diagnostic, with one early rejection and one later withdrawal. Five more amended findings across the catalogue retain support.

The questions and investigations are shuffled independently. IDs have no semantic order. Present only the objective and the optional separate note to the returning researcher. Treat the targets as unordered sets. Keep the justifications, private material, check keys and scope dictionaries in the evaluation environment. No public attempt uses a private input. The controls match each question to independently transcribed scientific conditions, then resolve those conditions against current inputs and sharing permissions. This checks, among other cases, that two distinct pairs in each subject depend on the note and that partial matches alone sometimes leave no eligible answer.

The labels refer to the exact investigation requested. A mathematically possible extrapolation to an unobserved apparatus setting or an alternate partition of the same data does not supply evidence for that trial. A superseded timebase, rack capacity, line division or map scale cannot support a present measurement on that premise. Conditions left implicit in a question are fixed by the named trial. If a note changes a treatment, use the corresponding trial. Treat the assumption on a conditional result as part of the result. Several independent trials happen to give equal numbers.

## Inputs and calculations

Each row of `oracle._INPUTS` holds a method letter, one complete input, an optional replacement and a correction note. The integer certificate is an intermediate checkable quantity. The same integer is submitted before and after a change. A disagreement produces only a diagnostic. The alternate correct values used in controls test the checker and are never inserted into the history.

### Mathematics

The fields for `m` are stencil family, slot count n, punch count k, minimum blank gap b, step size, flip permission and provisional mounting rule. Choose k distinct slots numbered from zero, testing every circular gap including the join. The certificate is the number of labelled placements. For each placement take the least sorted image under translations by multiples of the step and, when permitted, reversal about slot zero followed by such translations. Count distinct representatives. A two-slot holder preserves the index parity. A provisional drawing makes the permitted symmetries an assumption.

As a second derivation, distribute n − k(b + 1) surplus blanks among k gaps and choose the starting punch in n ways. Dividing by k gives n times the binomial coefficient C(n − kb − 1, k − 1) divided by k. The controls enumerate the gap constructions and average fixed-placement counts over the allowed group by Burnside’s lemma. An orbit of a highly symmetric pattern can be smaller than the group.

The early ten-slot Reed control used linear spacing. The later fifteen-slot Willow spacer change invalidated the placement count. On fourteen-slot Reed with four holes, the drawing changed which faces could coincide while leaving the labelled placements intact.

### Physics

For `p`, read flume, depth in mm, reach length and unit, marker, traversals per transit, frames per second and pairs of gate frame numbers. The certificate sums stop minus start over all transits. Divide total travelled centimetres by total elapsed seconds. The controls independently subtract the sums of the two endpoint columns and integrate the elapsed time as separate rational durations. A crest must retain its identity. An echo covers twice the reach with no wall delay. These are pooled path speeds, with no uncertainty model or claims about an intrinsic wave speed.

The early Spit crest control at 25 mm counted both frame endpoints. Replacing the last Cove echo mark at 25 mm invalidated its interval sum. The Spit crest clock at 20 mm changed the seconds per frame without changing any elapsed frame counts. Keep clock corrections specific to their films.

### Engineering

The `e` fields are tile line, shift, first event of each cycle, usable tiles per bay and pairs of delivery count and available collection capacity. Start empty. An arrival adds all its tiles. A collection takes up to its capacity and loses any unused space. The certificate is the largest stock just after any arrival. Divide it by usable bay capacity and round upward. Collection-first trials assume that each cart leaves before unloading that cycle. These are independent schedules, so their differences alone do not show a causal effect of event order.

An equivalent peak calculation maximizes the signed sum over every contiguous interval of events, including the empty interval. Negative cumulative demand cannot store credit for the next delivery. The controls search possible whole-bay capacities in increasing order. The early Finch night control sampled only cycle ends. The fourth delivery changed in the Finch morning collection-first log, breaking its peak. At Sable on nights, a spacer changed capacity while the peak stood.

### Linguistics

For `l`, read song, section, particle, whether lines link and the tuple of written lines. Each tuple is a separate invented sample. Count a particle only when a following word exists in the same phrase. Use the next word’s first letter and the vowel set a, e, i, o, u. The certificate counts vowel hits. Divide by eligible successors, including consonant onsets. In linked samples, continuous singing across the written boundaries is assumed. For separate lines the calculation is purely orthographic. The controls use a regular-expression lookahead so that consecutive particles can each contribute. Pooling combines counts and denominators before division.

The early Luma refrain control for ri omitted u. A restored initial consonant invalidated the linked Neri refrain tally for ra. Joining two Luma verse fragments introduced another eligible successor after ra with no additional vowel hit. A change in denominator alone can change the majority decision.

### Geography

The fields for `g` are site, flat, tide type, water stage, metres per grid interval, whether the scale is inferred, ordered polygon vertices and pond width and height. The rectangular pond starts at (2, 2) in each local grid. The sites represent separate areas. Take the absolute cyclic cross-product sum as the certificate, twice the gross area in grid squares. Halve it, subtract the pond area, multiply by the squared grid interval and divide by 10,000 for hectares. An inferred scale is conditional on equal survey intervals of that length along both axes.

Each supplied outline has linear upper and lower edges within every open strip between adjacent integer x coordinates. The controls integrate strip heights at exact midpoints and check pond containment. The early Mere west neap control skipped the fifth of six corners. Moving the north corner of Fen west at neap high water invalidated its area certificate. A newly measured scale for Fen east at spring low water retained the same geometry and removed a scale assumption. Closely spaced areas should be compared before rounding.

## Verification limits and cost

Ten current attempts remain unresolved. They preserve the five deliberately flawed initial submissions and the five later withdrawals. No replacement submission has been made. All other conclusions are restricted to the stated finite inputs. The alternate derivations and the question key share the same author, so independent human review could still identify an interpretation error. No human subjects or additional external services were involved. One authoring session took approximately twelve minutes including local checks. A full isolated control pass on the authoring host took about two CPU seconds and eight seconds elapsed on Python 3.14.7. Model billing, token accounting and human review time were unavailable.
