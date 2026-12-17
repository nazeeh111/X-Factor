# Blinded continuation decisions

This set was written on 2026-12-12 from the confirmation instructions and public CLI manual in review packet `53033705f8893369e547815a26394f24700c7b6a68c7dbae7950196ad4606803`. All instruments, observations, trials and logs are fictional. The arithmetic and finite examples are original. No engine implementation, rankings, other benchmark data, model responses or external observations were consulted.

There are 12 runs, 44 chronological submissions and 52 decisions across four fields. Each field has a main investigation, a public comparison and a private control. Eleven groups repeat a base question with different notes. Eight decisions require abstention, 34 require one record, seven require two and three require three. Four local input changes withdraw earlier support.

## Reproduce the checks

Run this from the publication directory with Python 3.10 or later.

```sh
python3 -I -B -S controls.py
```

Compare the printed SHA-256 of `SHA256SUMS` with the independently recorded digest. The script checks the published files against the manifest. It computes both input states independently before loading the catalogue, compares all 88 verdicts with their documented objects, checks corrected certificates and probes corrupt values. It also tests 13 mutations on in-memory copies, including missing assumptions, private targets, stale claims and reversed signs. It writes no files.

`catalogue.json` records the expected checks and human judgements. Keep targets and justifications out of research requests. Use the objective and optional note as question text. Each domain is a reporting label. A private run has `share` set to false. The oracle reads no files. Bind each submission to its own evidence group in the separate native transport. For a changed group, recheck the original integer with `revised=True`. Corrected certificates accepted by the controls are hypothetical replacements outside the saved history.

## Exact inputs and units

All certificates are signed JSON integers. Differences use second minus first, new minus old or the specified physical direction. Each check concerns its stated quantity only.

### Imaging photometry

Juniper takes exposures of 20 and 30 seconds. Mica’s gross aperture sums are 1360 and 2100 counts. The sky annuli contain 640 and 1440 counts over 48 pixels apiece. Scale them to 12 aperture pixels before subtraction. The comparison star has 2400 and 3000 net counts. Quarry repeats with 20 and 15 seconds, net target counts of 2000 and 1440, and net comparison counts of 2500 and 2000. Private Elm commissioning readings are 108, 106 and 110 counts.

For target-to-comparison ratios, percentage points measure 100 times the difference. Relative percent change is 100 times the ratio of later to earlier, less 100. Interpreting the relative change as stellar variability assumes steady comparison flux and common throughput variation. The controls cross-multiply ratios and express rates over a common minute.

### Basin hydrology

Stage rises by 9 mm, rain totals 14 mm and evaporation totals 3 mm. Basin areas are 2000 square metres at Cinder Fen and 3000 at Birch Fen. A millimetre over a square metre is a litre. For net lateral exchange, positive inward, subtract rain from the storage change and add evaporation and any pump export. The idle scenario sets the pump term to zero. Cinder logs 700 ticks at 10 litres each and Birch exports 4 cubic metres. The controls combine depths before converting volumes.

Cinder’s outlet pulses run at 11 litres per second for 600 seconds and 2 litres per second for 700 seconds. They measure one outward component already included in net lateral exchange. Adding the pulses again would double count that component. The private covered tank falls from 116 to 104 litres in three days.

### Finite walks

Start at zero, take six unit steps modulo the ring size, and inspect site 2 after each step. Clockwise adds one. Count each full direction string once per event. A first arrival on the last tick excludes earlier visits. An endpoint can have earlier visits. Requiring two visits exactly excludes a third. The public rings have five and six sites. The private ring has eight.

The oracle enumerates directions. The controls propagate multiplicities by site and cumulative visits and check endpoint counts with the binomial displacement formula. For the biased walk, clockwise branches carry weight two and counterclockwise branches weight one. Its certificate is the favorable mass over a fixed denominator of 729.

### Lens acceptance

At Arcadia the new line accepts 9 of 10 standard lenses and 36 of 90 hard lenses. The old line accepts 64 of 80 standard and 7 of 20 hard. Pool actual cohorts for the observed difference. For projections, apply the same grade shares to both lines and retain their observed within-grade rates. The controls separately compute the expected accepted totals per 10,000 lenses at each common mix. A difference of one per 10,000 is one basis point.

Bayview has 33 of 50 accepted on the new line and 32 of 40 on the old. Count and rate differences answer distinct questions. The private camera duplicates measure 311 and 316 micrometres.

## Corrections and interpretation

The initial failed submissions use the entire annulus, a tenfold pump scale, every terminal hit for a first arrival, and observed grade shares for an equal mix. The last two reuse numbers that pass under different definitions. These diagnostics matter when a return asks why a submission failed.

| Independent input | Initial state | Revised state |
| --- | --- | --- |
| Juniper drift scan, columns increasing east | Centroid 211, fiducial 208 | Fiducial 213 |
| Cinder west spillway, millimetres above survey datum | Waterline 914, sill 903 | Sill 923 |
| Five-site replay, clockwise positive | `++-+++` | `++--++` |
| Arcadia strip roughness in nm, 8, 9, 10, 11, 12, 12, 13, 15 | At most 12 | Strictly below 12 |

These separate checks do not supply inputs to the other findings. A request about a withdrawal requires the current failure and its pointer. The original number has no continuing authority.

## Judgement limits

The labels ask which eligible saved record directly addresses the requested quantity or diagnosis. Matched notes settle ambiguities about units, timing, assumptions and cohorts. Other observations could help a fresh calculation without documenting the specifically requested prior check. Multiple targets appear only where a question explicitly requests each record. A private-only observation or a measurement absent from shared evidence requires abstention, even where a new calculation might be easy.

The first lead may locate any requested record. Coverage requires all requested records in the first three. Neither confers verification. These labels are one author’s pre-evaluation judgements. The controls check arithmetic, schema and internal consistency. They cannot establish universal relevance judgements or performance on open research. Questions sharing observations and return prompts are correlated. Report grouped behavior alongside aggregate counts.
