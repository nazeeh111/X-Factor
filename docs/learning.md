# Learning from a checked result

“At the end” gives you the checked result first, the checker’s reason, and a link to the checkpoint. “As we go” adds one optional question at each milestone. “Both” includes the closing recap without repeating its final question. “Just the result” keeps lessons off. The recap names the objective and links to its full text. A milestone about a tool observation links directly to that output. You can ask for a hint or a worked explanation on any schedule. Giving a learning answer is optional and research can continue while you consider it.

For example, the route recap opens with “The minimum total route cost from S to T is 7.” The checker explains that the route reaches that cost and the edge inequalities establish the same lower bound. Ask “Why does summing the inequalities prove that?” for a read-only explanation, or “Practice with me” to work through your own reasoning. Your practice answer stays in the lesson. If you chose “Ask me when you need me to choose,” X Factor asks a separate question when your preference would change the research. [Checked route example](../examples/plug-in/README.md) · [Lesson and tutoring commands](passes.md#replay-and-work-at-your-pace)

## Practice with feedback

Ask the native X Factor host to practice a finding with you. The host offers one short prediction or teach-back, reads your reasoning, and gives feedback tied to the actual checker record. A gap or expressed uncertainty leads to a simpler prerequisite exercise. A supported response leads to a new problem that uses the idea in a different situation. You can stop after any feedback and resume later. In transfer, the prompt supplies the problem facts and leaves you to choose which idea applies.

If your answer leaves two plausible interpretations, the tutor can ask one follow-up before choosing feedback. For example, “I get seven from this route” might be shorthand for a proof or might assume that any route proves optimality. “What, if anything, rules out a cheaper unlisted route?” distinguishes those readings. An explanation that the edge inequalities sum to a lower bound supports moving on. An answer that relies only on the displayed route points to an exercise on upper and lower bounds.

LearnHarness’s prober asks for predictions or explanations that distinguish competing interpretations. Understand-Anything anchors each tour step to identifiers in its input graph. In X Factor the tutor gets the same checked assessment, certificate and original rubric for both answers. A host authors the question and interprets the replies. The CLI resumes that exchange and limits it to one follow-up per exercise. [LearnHarness prober instructions](https://github.com/amosblomqvist/learnharness/blob/3b57d219ad0341d1541824de4219e75d944891df/src/agent/prompts/prober/10-probe-doctrine.md#choose-questions-that-reveal-how-the-learner-thinks) · [Understand-Anything tour builder](https://github.com/Egonex-AI/Understand-Anything/blob/b232f356446295e4eaa05b9b285e08ce5cd5e8a0/understand-anything-plugin/agents/tour-builder.md#task)

The session starts only after you agree to save your practice locally. This choice applies whether scheduled lessons are off, throughout, end, or both. Choose the [regular lesson](passes.md#replay-and-work-at-your-pace) for a read-only replay. Practice needs a current primary finding marked verified, partial, or conditional, or a current supplementary claim from an investigation that remains open. A practice session stays attached to its chosen finding while the researcher continues other work. Use `--start-local --attempt N` to revisit an earlier primary finding. Changed registered evidence or a superseding rejection blocks feedback and continuation until the evidence is checked again. If the checked basis changes, clear the old practice session and start from the new record.

LearnHarness ties quiz answers to particular questions and uses the responses to adapt its teaching. Its practice pathway separately reveals a worked solution at feedback time. The 1unarzDev fork uses concluded practice encounters as input to later review scheduling. X Factor uses the current research checkpoint and the latest practice step for local continuity. Tutor feedback describes the submitted response. It measures no retention or mastery. [LearnHarness architecture](https://github.com/amosblomqvist/learnharness/blob/main/docs/architecture.md#teaching-and-practice) · [LearnHarness teaching methodology](https://github.com/amosblomqvist/learnharness/blob/main/docs/teaching-methodology.md) · [Fork review design](https://github.com/1unarzDev/learn_harness/blob/main/docs/review-plan.md)

## Explain a corrected result

When an independent recheck changes what a saved candidate supports, a lesson links the earlier assessment and the recheck. Use those records to explain which conclusion the checker now supports. Reveal the worked comparison with `--answers` or in the notebook. A recheck that confirms the finding against revised registered inputs has its own prompt about revalidating the conclusion. This follows LearnHarness's one-step check with deferred guidance and Understand-Anything's practice of linking each explanation to the records it describes. [LearnHarness checks](https://github.com/amosblomqvist/learnharness/blob/main/docs/teaching-methodology.md#9-checks--after-every-reasoning-step) · [Understand-Anything tour design](https://github.com/Egonex-AI/Understand-Anything/blob/main/understand-anything-plugin/agents/tour-builder.md)

When a recheck revises an earlier attempt, its recap entry links to the recheck and gives the supported statement or the reason it needs checking again. The opening result still refers to the latest submission. The notebook keeps earlier milestones labeled as historical. Once the current assessment has registered evidence drift, a new check is needed before the tutor can use the comparison. An existing private session stays pinned to its original assessment and can be cleared when the learner elects to restart. With the `off` schedule, the notebook and research commands show the recorded results. An explicit lesson or opt-in practice request can still use the comparison.

To follow the evidence, open **Assessment** in the notebook and choose **Latest submitted attempt** or **Recorded independent recheck**. Under **Submitted strategy and candidate**, the local command retrieves that attempt’s certificate and current checker assessment. To include a reviewed witness in the HTML, run `python3 integrations/notebook.py RUN --output study.html --include-certificate 2`, replacing 2 with its attempt number. The inline limit is 2 KiB per selected certificate. Scheduled exercises can also quote individual witness values. Structured source notes can link to the recorded HTTP(S) document. A shortened address is labeled when the export drops its query or fragment.

On the same checked route, the shorter learning flow cut scheduled teaching from 580 to 264 words for **both** and from 228 to 86 for **at the end**. Results only produced zero words of scheduled teaching in both versions. In a fresh install, a simulated user asked for a hint, then the full explanation, then switched future runs to end-only. The old research record stayed byte-identical. The practice replay checks uncued transfer on a second problem. Human retention is unmeasured.

## Native host handoff

Run `python3 integrations/passes.py practice RUN` to see the learner-facing step. If the caller chooses local practice, run this sequence. Each JSON input accepts a filename or `-` for stdin.

| Command arguments after `practice RUN` | What the host does |
| --- | --- |
| `--start-local` | Read the tutor packet and author one exercise from the finding, certificate, and exact checker scope. Select an earlier primary finding with `--attempt N` or a supplementary receipt with `--claim ID`. |
| `--exercise -` | Send `question_id`, `concept`, `intuition`, `question`, and a private `rubric`. Present only the learner packet's intuition and question. Leave intuition empty in transfer. |
| `--answer -` | Send the current `question_id`, the learner's opportunity to explain in `response`, and boolean `uncertain`. An uncertain learner can submit an empty response. Read the tutor packet privately. |
| `--clarify -` | When the tutor packet includes `clarify_reply`, optionally send the first answer’s `question_id` and one uncued `question`. Show the returned question. Send its new ID with the next `--answer` and `--feedback`. An explicit request for help goes directly to feedback. |
| `--feedback -` | Send the same `question_id`, a `decision` of `ready` or `repair`, learner-facing `feedback`, and a `focus` for the next reasoning step. Point to the relevant checker condition or use a fresh check when warranted. |
| `--continue` | After the learner chooses to continue, request the next exercise. A supported transfer completes the session. |
| `--handoff` | Recover a pending tutor packet after interruption. |
| `--forget` | Remove the saved practice session, including any saved answer. |

A session stores the active exercise, its responses and feedback in `RUN/.learner-practice/session.json` with owner-only permissions. Advancing discards the responses and any diagnostic question, retaining the concept and focus for the next prompt. The practice command uses local committed research snapshots and writes only in its private directory. Normal research, peer memory, manuscript packets, and notebooks read their usual research records. The tutor handoff is private and can carry the submitted responses. Keep it out of exports and run logs.

## Verify the interaction

Run the replay from the repository root.

```sh
python3 -m unittest discover -s tests -p test_practice.py -v
python3 -m unittest discover -s tests -p test_learning_correction.py -v
```

The replay starts with the route plug-in's checked minimum cost of 7. The simulated learner treats a cost-8 route as proof of a minimum. The alternate-certificate checker rejects the violated bound from B to T. Tutor feedback sends the learner to a single-edge inequality, then to an uncued parcel-routing problem with revised costs. The learner's route and edge labels verify on that second data set at cost 9. The replay checks all four schedules, evidence drift, supplementary practice, response privacy, and byte-identical primary run state during practice. [Checked route plug-in](../examples/plug-in/README.md) · [Executable replay](../tests/test_practice.py)

In a separate synthetic replay, the checked sum changes from 9 to 12 when one row changes. The original certificate still supports the sum of the first two rows, 5. The replay checks that lessons and tutors cite the two records, withdrawn practice stays private, revalidation keeps its distinct wording, and `off` keeps automatic teaching out of the results. [Correction replay](../tests/test_learning_correction.py)

The synthetic signed-pulse field test follows a rounding misconception through prerequisite work and an uncued transfer. It compares the manuscript and other research exports while answers are saved privately. [Signed-pulse field test and replay](../evaluation/learning-practice/README.md)

When a trusted checker supplies a short `worked_example`, revealing the answer can show the intermediate calculation and link to its record. The raw verifier record also contains that explanation; ordinary research history excludes it from the next model request. In a blinded two-question trial, the earlier and revised lessons both achieved full model-reader scores. [Trial and limits](../evaluation/learning-practice/ambiguous-answers/README.md)
