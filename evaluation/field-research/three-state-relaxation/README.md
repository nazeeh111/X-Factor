# Markovian Mpemba replication

[Research note PDF](mpemba-research-note.pdf) · [TeX source](mpemba-research-note.tex) · [Markdown note](NOTE.md) · [Exact inputs](work/exact_witness.json) · [Published parameters](work/lu_raz_fig2.json)

Run the standard-library computations from this directory with Python 3.10 or later.

    python3 replay.py

The replay repeats the exact Pearson chi-square calculation, exercises a valid weak crossing and a valid no-crossing case, rejects a nonreversible generator, and recomputes the Lu–Raz Figure 2 crossing bracket and turning-point comparison at 60 and 90 digits. It compares the generated evidence and scientific input hashes to the saved numeric checkpoints.

The original investigation began with “Mpemba effect in Markovian relaxation,” using the active Codex model with learning off. The public [scientific checkpoints](trace/README.md) retain the exact checker statement, rational modal quantities, registered input digests and numerical benchmark. They omit the host conversation, generated request packets, full responses, run status and exported session reports. The public files therefore support reproduction of the scientific computations rather than reconstruction of that conversation or independent verification of its live literature-search actions.

The optional engine check uses small, separately authored fixtures and an unused output path. It records an explicitly offline intake, executes the numerical capability, and checks the rational certificate. The rational result stays verified while the broader investigation resumes with two rounds left. It does not rerun a model or replay the original author responses.

    python3 replay.py --engine /path/to/X-Factor --run /path/to/new-run

See the note for the distinction between the exact Pearson chi-square result, the numerical relative-entropy benchmark and the source-backed limits. The [curated evidence summary](manuscript-handoff.json) records scientific role, scope, statement, hashes, source attributions and limitations. Its primary result supports the exact checker statement; the Lu–Raz numerical reproduction has separate supporting files and replay.

Build the self-contained TeX note with a cached Tectonic bundle.

    tectonic --only-cached mpemba-research-note.tex

A second researcher derived the exact dynamics and recomputed the published numerical comparison from the original inputs. [Independent check](review/check.py) · [Findings and limits](review/REPORT.md)
