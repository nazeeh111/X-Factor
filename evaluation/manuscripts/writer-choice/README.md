# Does the writing stage earn its place?

A synthetic instrument log was corrected after a results section had already been drafted. Three fresh investigators used the same model (`gpt-6.2-sol`, high effort), raw evidence, prior paragraph and publication requirements. Each had 180 seconds. The direct writers differed only in whether they also received X Factor’s deterministic evidence handoff. The third arm used the same evidence and handoff as the second, inside the actual pinned PaperOrchestra section writer.

| Author input | Blind score | Approximate author time |
| --- | ---: | ---: |
| Direct model, raw evidence | 10/10 | 41 s |
| Direct model, raw evidence and X Factor handoff | 9/10 | 37 s |
| PaperOrchestra section writer, same evidence and handoff | 10/10 | 52 s |

Every draft gave the corrected counts and peak times, reported that neither setting qualified for the next campaign under the corrected record, met the length limit and compiled. The 9-point draft left withdrawal of the earlier Cedar-only decision implicit. The other two made it explicit. A fresh grader applied ten frozen binary criteria to anonymous drafts before the arm names were revealed. No critical unsupported assertion was found. [Drafts](drafts/) · [Rubric](rubric.md) · [Blind grading](blind-grade.json) · [Timing and assignments](assignment.json)

**Decision.** A capable native writer completed this task from the raw evidence. The additional handoff gives the project a checked audit trail, and a writer can still overlook the consequential change. Use a direct writer as the default for a well-specified section. Add a specialized writing stage when a real requirement or a matched test justifies it. This single case cannot rank writers or establish a causal benefit from the extra prompt. There is no PaperOrchestra comparison for solving open problems here.

The upstream comparator was the section-writing component at [290527d](https://github.com/google-research/paper-orchestra/tree/290527df7be696e772d2adff1ee257cfe2224bc5), also the upstream main revision at inspection. It executed request assembly and LaTeX extraction. The figure, literature-retrieval, planning and refinement stages of the complete system were outside this test. Author times include reading and writing; they exclude preparation and grading. Model token counts were unmeasured.

## Reproduce the diagnostic

The [inputs](inputs/) contain both source releases, the common prior paragraph, the raw log and the exact checked handoff. The experiment measured generated prose; an additional model draw may score differently. Run `python3 evaluation/manuscripts/writer-choice/replay.py` to recheck the source arithmetic, arm/draft bindings and upstream extraction receipt offline. For a fresh author comparison, give the direct arms the common raw materials with or without the handoff. For the upstream arm, copy `inputs/raw` into a fresh packet directory, replace its `experimental_log.md` with `inputs/log-with-record.md`, then use the [existing capture and completion commands](../README.md). Keep the rubric and arm assignments from authors and blind the resulting drafts.
