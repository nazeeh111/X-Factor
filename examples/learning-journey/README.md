# A native X Factor learning journey

This field run used the native research CLI and live source search on December 3, 2026. The host asked, “When would you like to learn about the work?” over a collaboration channel standing in for user chat. The four choices were **Just investigate**, **As we go**, **At the end**, and **As we go and at the end**. The test participant chose the last option and wanted to understand why the intuitive argument succeeds or fails. This exercised live host behavior with a simulated user, without measuring end-user learning.

```sh
./research --native --learning both --run .validation/field-run 'Use X Factor to investigate whether adding a constant to every edge cost preserves the cheapest route in a finite directed acyclic graph. Give a rigorous result and a small counterexample if needed.'
```

The host opened published counterexamples and the paper that studies the broader parametric problem. It submitted a dated intake assessment using `python3 xfactor.py submit .validation/field-run -`. The CLI recorded the assessment as unresolved and emitted a lesson for attempt 1. The host relayed the edge-count intuition and asked the learner to predict the effect of adding 2 per edge. [MIT quiz solutions](https://courses.csail.mit.edu/6.046/spring03/handouts/quiz2-sol.pdf#page=2) · [Sedgewick and Wayne's lecture, slide 52](https://algs4.cs.princeton.edu/lectures/keynote/44ShortestPaths-2x2.pdf#page=13) · [Young, Tarjan and Orlin](https://arxiv.org/abs/cs/0205041)

The host tested a standard-library Python verifier with a positive fixture at shift 2 and a negative fixture at shift 1. It then attached the verifier, retrieved the new request ID, submitted the witness, and read the report. The second submission returned `verified` and emitted both milestone 2 and the closing recap. The host combined the overlapping closing material with its final explanation. Replay with `--answers` surfaced the first exercise's worked guidance, and resume returned the verified status with two completed attempts out of four.

```sh
python3 .validation/field-run/work/verify.py < .validation/field-run/work/positive.json
python3 .validation/field-run/work/verify.py < .validation/field-run/work/negative.json
python3 xfactor.py equip .validation/field-run --config .validation/field-run/work/config.json
python3 xfactor.py next .validation/field-run
python3 xfactor.py submit .validation/field-run - < .validation/field-run/work/round-2.json
python3 xfactor.py status .validation/field-run
python3 xfactor.py report .validation/field-run
python3 integrations/passes.py lesson .validation/field-run --kind milestone --attempt 1 --answers
./research --resume .validation/field-run
```

The commands record what the host ran. The local run directory holds the checkpoint and checker fixtures.

## Result

Download the [offline notebook](notebook.html) and open it in a browser to inspect the actual attempts, source notes, and checker evidence. From any run, export your own copy with `python3 integrations/notebook.py RUN --output research-notebook.html`.

For any path with $k$ edges and original cost $W$, summing the shifted edge costs gives $W+kc$ when the shift is $c$. Thus, for fixed endpoints, all path rankings and ties are preserved if every route has the same number of edges.

Consider the three-vertex DAG with the edges $s\to a$ and $a\to t$ each costing 1 and the edge $s\to t$ costing 3. Their respective route costs are $2+2c$ via $a$ and $3+c$ directly. The route via $a$ is uniquely cheapest at $c=0$. The direct route is uniquely cheapest at $c=2$, with cost 5 against 6. At $c=1$ both cost 4. The checker independently enumerated the two routes and confirmed the strict reversal. The general shift formula follows by summing the edge costs.
