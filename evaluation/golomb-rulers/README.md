# The next optimal Golomb ruler

How tightly can a model bound the shortest 29-mark ruler in five minutes? Every pair of marks must be a different distance apart. The common starting interval was 587–623. A second question fixed 14 marks from a published 28-mark ruler and let the remaining 15 fall anywhere, including outside the fixed marks. [Problem and inputs](common/BRIEF.md) · [Dated prior work](common/SOURCES.md)

| Verified outcome | Direct research | X Factor |
| --- | ---: | ---: |
| Unrestricted span | 587–623 | 587–623 |
| Minimum with 14 fixed marks | 757 | 757 |
| First sealed exact anchored result | 142.2 s | 119.3 s |

**The scientific score was a tie.** The frozen rubric ranked the unrestricted interval width first, then the anchored width. Both finished at (36, 0). X Factor submitted the complete anchored result 22.9 seconds earlier in this pair. Both researchers used a fresh GPT-6.2-Sol context at high effort, one local compute worker, the same source packet and a 300-second wall clock. Framework operations and writing counted toward the allowance. Token use and CPU time per arm were unmeasured. [Frozen rubric](assessment/RUBRIC.md) · [All seven checkpoint grades and times](checkpoints.json)

### What was proved

The exact 28-mark minimum of 585 is a published computational result. Removing either end of a 29-mark ruler leaves 28 marks. Its distinct end gaps include one of size at least two, giving the lower bound 587. The supplied 29-mark ruler realizes 623. Its 406 positive differences are distinct. The exhaustive 28-mark result does not determine the 29-mark optimum. [Distributed.net’s OGR-28 announcement](https://blogs.distributed.net/2022/11/23/03/28/bovine/) · [29-mark challenge](https://few-shots.ai/problems/p014)

For the anchored question, both final witnesses appended 757 to the published 28-mark ruler. The independent search ruled out every anchored completion of span at most 756. Align the whole ruler so its anchor starts at zero and ends at 553. Every possible added mark then lies in [−203, 756]. The search checks candidate distances on both sides, excludes pairs farther than 756 apart, and bounds compatible additions by graph coloring. Every complete candidate must still have all 406 distances distinct. Translating or reflecting the entire ruler preserves this argument. The interval [757, 757] applies only to this specified anchor. Publication priority is unestablished. [Numerical certificate](certificates/final.json) · [Independent oracle](assessment/oracle.py)

Both investigators also excluded neighborhoods of the reference constructions. Under any translation or reflection, a 29-mark ruler of span at most 622 can share at most **19** marks with the supplied 29-mark ruler according to the direct proof, or **20** according to X Factor’s proof. X Factor additionally proved an overlap of at most **21** with the 28-mark reference and supplied a second anchored enumeration without graph coloring. Independent replays confirmed these finite exclusions. The unrestricted interval stayed the same. [Anonymous adjudication](assessment/REVIEW.md)

### Verify the evidence

Run from the repository root with Python 3.10 or later. The standard-library replay checks the frozen inputs, all three distinct scientific submissions, the exact anchored exclusion, 726 small search controls, equivalent witness presentations and the seven blind grades. The anchor decision took about 23 seconds on the development machine.

```sh
python3 -B -S evaluation/golomb-rulers/replay.py
```

Add `--neighborhoods` to compile the independent overlap checker with C++17, compare it against exhaustive enumeration on 126 small cases, and recheck the large overlap exclusions. Each large search accounts for every retained subset at each deletion count.

Both original witness helpers rejected valid transformed coordinates, and the direct helper accepted a fractional coordinate. The independent replay checks integrality and complete oriented anchor containment. Both actual final certificates passed. In a separate engine replay of the X Factor checkpoint, the previous release recorded the broad objective as verified. The evaluated runtime kept the anchored result verified and resumed the original question with 28 rounds available. That replay measures the completion rule separately from the timed scientific outcome. [Engine configuration](../../CLI.md) · [Blind decision](assessment/decision.json)

### Repeat the comparison

Prepare separate working directories. Give each researcher only the three files in `common/` and a copy of [the trial clock](../research-progress/trial.py). Start the clock with `python3 trial.py start`. Seal each result using `python3 trial.py publish submission.json --report REPORT.md` and repeat `--artifact FILE` for the supporting proof or code. The direct researcher chooses its own approach. The framework researcher starts the pinned runtime with `research --native --goal-file BRIEF.md --learning off --steps 30 --run run`. Use the same offline tools, model settings and allowance. [Evaluated framework revision](https://github.com/nazeeh111/X-Factor/commit/4b2449d69a3f7ffdc542e291ee21e17d2b4d8349)

The task, sources, controls and grading code were committed by digest before author access. Participants shared a filesystem and followed separate access assignments. Graders received anonymous scientific submissions. Interfaces or writing could indirectly suggest an author. Results and timing come from one matched pair without user intervention during research. The case is now public. A fresh held-out comparison needs new inputs. [Pre-access commitment](commitment.json) · [Pre-reveal grade commitment](assessment/graded-commitment.json) · [Model settings and arm key](results.json)
