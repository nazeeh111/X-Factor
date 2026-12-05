# Learning from a checked result

Study is a local browser app included with X Factor. Choose learning during project setup, then choose whether it should open automatically or only when you ask. You can change that choice from the project root. A standard project installation accepts the following command.

```sh
./.x-factor/engine/research --setup --project . --study-open auto
```

Use `manual` to turn automatic opening off. To enable learning in a research-only project at the same time, add `--learning both`. With **as we go** or **both**, a recorded investigation opens the first current verified finding that has evidence suitable for a lesson. **At the end** waits for the closing checkpoint. A research-only run opens no window. Study follows the saved investigation as new findings arrive. Your practice answers stay in Study unless you choose to share them.

“At the end” gives you the checked result first, the checker’s reason, and a link to the checkpoint. “As we go” adds one optional question at each milestone. “Both” includes the closing recap without repeating its final question. “Just the result” keeps lessons off. The recap names the objective and links to its full text. A milestone about a tool observation links directly to that output. You can ask for a hint or a worked explanation on any schedule. Giving a learning answer is optional and research can continue while you consider it.

For example, the route recap opens with “The minimum total route cost from S to T is 7.” The checker explains that the route reaches that cost and the edge inequalities establish the same lower bound. Ask “Why does summing the inequalities prove that?” for a read-only explanation, or “Practice with me” to work through your own reasoning. Your practice answer stays in the lesson. If you chose “Ask me when you need me to choose,” X Factor asks a separate question when your preference would change the research. [Checked route example](../examples/plug-in/README.md) · [Lesson and tutoring commands](passes.md#replay-and-work-at-your-pace)

## Open the study desk

From the X Factor checkout, run `./research --study RUN --open` to open the desk in your browser. To stop the background desk explicitly, use `./research --study RUN --stop`. An automatic session closes after 30 minutes without a Study request. Use the open command to return later. For a foreground session, run `./research --study RUN` and open the local URL it prints. Use the directory containing `state.json` in place of `RUN`. Python 3.10 or newer on a POSIX system is sufficient. The default app uses your browser and the committed investigation. It works offline with Python’s standard library. A separately configured tutor can use an external service when you consent to a question. Stop a foreground session with Ctrl+C. If the host blocks local listeners, the [offline research notebook](../examples/learning-journey/README.md) provides a read-only lesson.

In your research conversation, you can say “Open the study exercise for the route bound we just checked.” The host can launch `./research --study RUN --attempt N` or `--claim ID` for a supplementary receipt and give you its local link. The link opens that finding directly. If the evidence changes before you open it, return to the study desk to choose the revised finding.

For a first session with a reproducible checked finding, run these commands from the checkout.

```sh
./research --config examples/plug-in/config.json --goal-file examples/plug-in/objective.txt --run research-runs/study-route
./research --study research-runs/study-route
```

1. Open a checked finding. **Inspect checker record** shows its certificate, exact checkpoint, scope, registered input digests and lesson fingerprint. The route example explains how a route and a matching lower bound establish the minimum.
2. Write a teach-back. Compare your response with the worked explanation, then choose to move on or practice a prerequisite. The app records your own assessment of open-ended reasoning.
3. Return at least 24 hours after a successful self-assessment for a recall question without the original statement or worked answer. If you want to close the server between sessions, first choose **Privacy → Save history on this device**.
4. After recall, try a problem with different facts. The route lesson asks about fabrication times and checks the submitted time against the three possible plans. Entering 12 matches the cut-and-finish plan. You can inspect the terminal potential in the checked certificate, try a fresh loading-dock problem with its own answer, or retry the fabrication problem. You assess your written explanation separately. History records each response and its stage.

Each answer stays attached to its finding and evidence version. When the checker revises an assessment or its registered inputs change, the affected lesson restarts and its earlier answers appear as historical. Other findings retain their progress. A later researcher note may change the premises while the registered files stay identical. An unscoped note affects preceding submissions. A note added with `xfactor.py context RUN --attempt N -- TEXT` applies to that attempt. Unaffected lessons keep their progress. It also withholds unresolved, stale, unregistered and superseded findings.

### Return after transfer

After reviewing your response to the transfer problem, you can schedule repeat practice every 3, 7 or 14 days. The interval starts when you set it or finish a repeat exercise and mark your reasoning as matching. The Study desk shows the next date and opens an uncued recall-and-application exercise when it is due. A request to practice again keeps the exercise available immediately. You can change the interval from the finding or cancel the schedule in Privacy. A revised or withdrawn finding stops its old schedule from opening exercises. You can cancel that schedule in Privacy or finish the new lesson and schedule a new one.

Schedules stay in that launch's memory until you select **Save history on this device**. The Study desk displays dates when you open it. Scheduling sends no notifications.

### Your private history

Tabs using the URL from one launch share one local learner session. By default, closing the server discards its responses. **Save history on this device** opts into `RUN/.learner-practice/study/session.json` with owner-only file and directory permissions. Later launches resume it. Two launches already practicing in memory keep separate sessions until persistence is chosen. If another launch saved a different history first, the app offers export so neither history is overwritten. This app is intended for one learner on a private machine. Anyone with access to your account, the running app's URL or a downloaded copy can read that history.

**Download history** exports study responses and practice schedules. It includes dates, self-ratings, numeric checks and evidence versions. **Erase my study history** removes responses, practice schedules and unfinished drafts and turns persistence off. Downloads remain under your control. The native tutor's separate session and scientific record are independent of the study desk. Run a research export through its normal research command to keep private learning records out of it.

With JavaScript enabled, exercise forms autosave unfinished answer text and numeric input to the local server. Return to the same question to recover the most recent successful save. The browser does not use local storage. Drafts stay in memory even when history is saved unless you separately choose to save drafts on this device. You can switch back to session-only drafts in Privacy. That switch removes draft text from the study file and keeps the current launch's drafts in memory. Unfinished text never appears in an export. Closing a session-only server loses its drafts. If the browser or server stops mid-save, text since the last successful save may be lost.

Submitting a response removes its draft. You can also discard it in the exercise, or discard all drafts from Privacy. If the question, evidence, or another tab's draft changes, the app rejects a late save. Keep a personal copy of any unsaved text you want to recover before reopening a stale form. Each tutor follow-up keeps its own unfinished revision. Submitting a revision or leaving the comparison by choosing a reflection discards the remaining revision drafts for that response.


Spacing studies found that the delay that helps recall depends on how long learners need to retain the material. The 3-, 7- and 14-day options are editable scheduling choices. Their effect on learning in this app has not been measured. [Cepeda and colleagues](https://pubmed.ncbi.nlm.nih.gov/19076480/) · [Karpicke and Roediger](https://pubmed.ncbi.nlm.nih.gov/17576148/)

### Provide a subject-specific exercise

A trusted verifier may include `study_exercise` in a checked finding. The app uses these optional fields after a learner requests more practice or reaches transfer. The prompt and worked answer are separate. Put all the facts needed for an unfamiliar problem in `question`, and reserve its reasoning and numeric key for `worked_answer` and `numeric.answer`. For example, a checker that verifies a mean can include the following object in its verdict.

```json
{
  "study_exercise": {
    "prerequisite": {
      "question": "How do you find the center of two equally weighted readings?",
      "hint": "Start by finding the sum.",
      "figure": {"caption": "Volumes in the two samples", "unit": "mL", "values": [["First", 10], ["Second", 10]]},
      "worked_answer": "Divide their sum by the number of readings."
    },
    "transfer": {
      "question": "Two equal pours contain 1 and 1.5 grams of dye per liter. What is the concentration of their mixture? Explain your reasoning.",
      "worked_answer": "Equal volumes contribute equal weights. The concentration is (1 + 1.5) / 2 = 1.25 grams per liter.",
      "numeric": {"label": "Concentration in grams per liter", "answer": "1.25"}
    }
  }
}
```

An optional prerequisite figure compares two to twelve nonnegative quantities in a shared unit. During extra practice the learner can reveal the bars and their exact values. The built-in route lesson uses the submitted potential labels to show their change along the path. Delayed recall and transfer open without these cues.

Each supplied exercise needs a question and worked answer of up to 4,000 characters each. The prerequisite hint is optional. Numeric checking is optional and uses exact decimal equality. Supply a short label and an integer or decimal string without exponent notation. A missing or unusable exercise falls back to a built-in question about the recorded evidence or its scope. The app renders checker text as plain text. Only the feedback page for the submitted response presents the exercise's worked answer. The raw checker receipt contains the teaching material, so a trusted host with filesystem access can inspect it.

### Ask for a follow-up on written reasoning

Where a lesson offers **Ask a follow-up about my reasoning**, select it before submitting. The desk opens a follow-up question when your answer mentions one recognizable topic. If several topics match or your wording is unfamiliar, choose a focus from the available questions. The route lesson can ask what a feasible route establishes or how the potential labels give a lower bound. Each prompt links to the relevant part of the current certificate. Write a response to it and compare it with the focused worked explanation, or use the original worked comparison and continue. Follow-up submissions are stored in the same private history as other responses. Draft recovery covers the main exercise forms.

The desk selects a topic by matching a phrase across adjacent words. Matching ignores case and repeated spacing and preserves word boundaries and punctuation. A mention can be a quotation, a negation or a question, so it only determines which prompt opens. You assess the reasoning yourself. The follow-up uses the current certificate and runs locally with no model provider. A revision addresses the written reasoning. To change a numeric answer, use **Practice again** on the original exercise.

A trusted verifier can give a prerequisite or transfer exercise up to twelve `reasoning_prompts` inside that exercise object. Each needs a short `focus` label, one to eight `phrases` of two to twelve words each, a `question`, a `worked_answer` and a `certificate_pointer` that resolves within this finding's checked certificate. Use phrases that name a topic, then ask a question that helps a learner check a concrete inference. For the mixing lesson, if the certificate contains both concentrations under `readings`, use a prompt like this one.

```json
{
  "focus": "Account for both pours",
  "phrases": ["added the concentrations", "sum of the concentrations"],
  "question": "How many equal contributions are represented in this total?",
  "worked_answer": "Two equal volumes contribute, so divide the total by two.",
  "certificate_pointer": "/readings/1"
}
```

The comparison replay feeds ten fresh route answers to three selectors. Static comparison opened no prompt. Unordered word matching chose four relevant prompts and two irrelevant prompts. Adjacent phrase matching chose four relevant prompts and zero irrelevant prompts. Both matchers missed two valid paraphrases, which can be handled by choosing a focus. Another replay exercises a verifier-authored mixing exercise, revision and restart, and shows that changed evidence invalidates old forms and links. These are software checks of selection and evidence handling. [Study tutor replay](../tests/test_study_tutor.py)

The design draws on the Geometry Explanation Tutor's short written self-explanation cycle and LearnHarness's use of questions to distinguish competing interpretations. The study desk uses authored prompts, an evidence link, and the learner's own comparison with a worked example. [Geometry Explanation Tutor pilot](https://pact.cs.cmu.edu/koedinger/pubs/Aleven%2CPopescu%2C%20%26%20%20Koedinger%202002.pdf) · [LearnHarness prober](https://github.com/amosblomqvist/learnharness/blob/3b57d219ad0341d1541824de4219e75d944891df/src/agent/prompts/prober/10-probe-doctrine.md#choose-questions-that-reveal-how-the-learner-thinks)

### Ask a new question in the study desk

On a default launch, choose **Ask in your research chat** from the first exercise, prerequisite practice, or comparison. Write your question, choose a certificate field, and select **Review what to share**. For the route example, try “What happens if I subtract two from every label?” with `/labels`. **Copy message** copies the displayed question, checked claim, assessment, scope, recorded assumptions, checkpoint, evidence version and selected value. Paste it into your current conversation to ask your host. You control the paste and send. The app keeps your other responses and private study link out of the message.

Projects with a trusted tutor command can launch the desk using `./research --study RUN --tutor-command COMMAND [ARGS…]`. Place the command and its arguments last. The desk starts the command directly, without a shell. The study desk works offline by default. After a reply, **Answer this check** starts a follow-up on the same certificate field. You can edit the question, enter your reasoning and inspect exactly what will be sent. Each turn requires fresh consent.

After submitting an exercise, use **Ask the configured tutor**. Write a question, choose a certificate field and review the actual JSON that the command will receive. **Send these details once** authorizes that specific question and excerpt. The desk adds the exact checked claim, checker assessment, recorded assumptions and evidence version. Conditional findings need recorded assumptions for this option to appear. Your submitted reasoning, unfinished drafts, history and private Study URL stay in the desk. The configured program runs with your account’s permissions and may use a service with its own costs and data handling. Use a command you trust. If the command fails or times out, the worked comparison and the authored practice remain available.

The command reads one UTF-8 JSON object from stdin until EOF. It returns one object on stdout with `evidence_version` and `certificate_pointer` copied verbatim, plus an `explanation` and one `check_question` as plain text. The desk allows 12,000 input bytes, 6,000 output bytes and 20 seconds per call. Only one call runs at a time per Study launch. The rendered reply links to the selected certificate field at the checked version. That link establishes which evidence accompanied the question. Use the checker record to assess the explanation. A reply is visible on the response page and excluded from saved history and exports.

The question and selected certificate field recover together as a private draft at that turn and evidence version. They use the same Privacy settings and discard controls as other drafts. A successful reply clears the question draft. While a reply is pending, you can continue working in another tab. An edit made there stays available when the reply arrives.

Choose a suggested field or enter a nested JSON Pointer such as `/labels/T`. Use `~1` for a slash and `~0` for a tilde within a key. Use `$` for a scalar certificate. A smaller nested field can fit the preview when a larger parent field exceeds the size limit.

The route probe compared the authored prompts with three new questions about shifting the labels, ties, and rounding. The phrase selector opened no focus for any of the three. Its manual choices covered route witnesses and the sum of edge inequalities. The model replies addressed the specific questions with new worked steps. Shifting the zero from S to A gives the same endpoint difference, 5 − (−2) = 7. One witnessed path leaves uniqueness open. Rounding the labels requires rechecking the edge inequalities before using them as a bound. The lead Codex session supplied the zero-point reply to the implementer from the question, claim, scope and selected evidence excerpt. The implementing Codex session supplied the other two replies. These authors knew the project. The replay passes those fixed model-authored replies through the real command interface and renders them in the study comparison. It measures coverage on three cases and verifies transport. [Model-authored probe replay](../evaluation/learning-practice/host_tutor_probe.py) · [HTTP replay](../tests/test_study_host_tutor.py)

### Offer a related problem for a particular answer

A verifier can add up to twelve entries to `study_exercise.transfer.followups`. For example, if the checked certificate contains `{"readings":[3,7],"mean":5}`, the mixing exercise above could include this entry.

```json
{
  "when": "2.5",
  "observation": "2.5 is the sum of the two concentrations. The checked example also combines two readings.",
  "certificate_pointer": "/readings/1",
  "question": "Two equal vials contain 4 and 8 mg/L. What concentration does mixing them give?",
  "worked_answer": "The equal portions give (4 + 8) / 2 = 6 mg/L.",
  "numeric": {"label": "Concentration in mg/L", "answer": "6"}
}
```

An offer requires exactly one match for the entered decimal, a fresh question with a different numeric key, and a JSON Pointer that resolves inside this certificate. The evidence link displays that value, the full certificate and its checkpoint. You can return to the original problem at any point during a follow-up. Array positions start at zero. Escape `/` and `~` within field names as `~1` and `~0`. An evidence change expires the link. Write observations about the value entered. Different lines of reasoning can produce the same number.

The comparison replay submits identical answers to the route checker and an independent concentration checker. At revision `b8d010b`, all three mapped misses offered the original problem again. This version offered three independently keyed follow-ups and displayed the expected certificate field in each case. Both versions suppressed unsupported offers in all eight control submissions, including an ambiguous key, a missing field and a correct answer. After the first wrong route answer, a successful direct retry took three form submissions in either version. Choosing the related problem took five. The replay checks HTTP forms, linked values and subsequent submissions. [Executable comparison](../tests/test_study_followups.py)

LearnHarness 0.8.0 (AGPL-3.0-only) connects quizzes to a known concept and calls for failed practice to be revisited in a fresh setting. Understand Anything 2.9.8 (MIT) builds tours from graph relationships and requires each stop to name real nodes. The study desk adapts those ideas with original Python code and checker-authored questions. A certificate field provides the evidence target. A two-junction flow trial compared a declared prerequisite with a direct citation to the same checked premise. Both reached the correct conservation identity in one navigation from either the catalog or the optimum. The prerequisite also needed cycle checks and a separate purpose field. The study desk keeps the flat catalog. [Checked prerequisite comparison](../evaluation/learning-practice/checked-prerequisites/README.md) [LearnHarness question contract](https://github.com/amosblomqvist/learnharness/blob/3b57d219ad0341d1541824de4219e75d944891df/src/core/question-core.ts#L246-L265) · [Practice method](https://github.com/amosblomqvist/learnharness/blob/3b57d219ad0341d1541824de4219e75d944891df/src/agent/prompts/practice/10-doctrine.md#L110-L128) · [Understand Anything tour generator](https://github.com/Egonex-AI/Understand-Anything/blob/b232f356446295e4eaa05b9b285e08ce5cd5e8a0/understand-anything-plugin/packages/core/src/analyzer/tour-generator.ts#L135-L165) · [Tour reference contract](https://github.com/Egonex-AI/Understand-Anything/blob/b232f356446295e4eaa05b9b285e08ce5cd5e8a0/understand-anything-plugin/agents/tour-builder.md#L305-L318)

The study regression uses a real checked network and a second checker with an authored mixing problem. It advances a test clock through the 24-hour boundary, compares complete HTTP pages before and after each answer, revises a primary result while keeping another lesson active, and checks local persistence and deletion. It exercises the software's scheduling and privacy behavior. Human retention and transfer still need a delayed learner study. [Study regression](../tests/test_study.py)

## Practice with feedback

Ask the native X Factor host to practice a finding with you. The host offers one short prediction or teach-back, reads your reasoning, and gives feedback tied to the actual checker record. A gap or expressed uncertainty leads to a simpler prerequisite exercise. A supported response leads to a new problem that uses the idea in a different situation. You can stop after any feedback and resume later. In transfer, the prompt supplies the problem facts and leaves you to choose which idea applies.

If your answer leaves two plausible interpretations, the tutor can ask one follow-up before choosing feedback. For example, “I get seven from this route” might be shorthand for a proof or might assume that any route proves optimality. “What, if anything, rules out a cheaper unlisted route?” distinguishes those readings. An explanation that the edge inequalities sum to a lower bound supports moving on. An answer that relies only on the displayed route points to an exercise on upper and lower bounds.

LearnHarness’s prober asks for predictions or explanations that distinguish competing interpretations. Understand-Anything anchors each tour step to identifiers in its input graph. In X Factor the tutor gets the same checked assessment, certificate and original rubric for both answers. A host authors the question and interprets the replies. The CLI resumes that exchange and limits it to one follow-up per exercise. [LearnHarness prober instructions](https://github.com/amosblomqvist/learnharness/blob/3b57d219ad0341d1541824de4219e75d944891df/src/agent/prompts/prober/10-probe-doctrine.md#choose-questions-that-reveal-how-the-learner-thinks) · [Understand-Anything tour builder](https://github.com/Egonex-AI/Understand-Anything/blob/b232f356446295e4eaa05b9b285e08ce5cd5e8a0/understand-anything-plugin/agents/tour-builder.md#task)

The session starts only after you agree to save your practice locally. This choice applies whether scheduled lessons are off, throughout, end, or both. Choose the [regular lesson](passes.md#replay-and-work-at-your-pace) for a read-only replay. Practice needs a current primary finding marked verified, partial, or conditional, or a current supplementary claim from an investigation that remains open. A practice session stays attached to its chosen finding while the researcher continues other work. Use `--start-local --attempt N` to revisit an earlier primary finding. Changed registered evidence or a superseding rejection blocks feedback and continuation until the evidence is checked again. If the checked basis changes, clear the old practice session and start from the new record.

The 1unarzDev LearnHarness fork assigns review grades from prior practice, including whether a miss arose from a slip. The study desk keeps its fixed 24-hour recall interval because a numeric match or a self-rating supplies little evidence for personalized scheduling. The AleCyriaco copy of Understand Anything retains an earlier breadth-first tour. The maintained tour builder allows prerequisite concepts to guide the order. [Fork review implementation](https://github.com/1unarzDev/learn_harness/blob/b0d08db6daad6adb8f5bbb6df0378d8d18b2ec95/src/core/review.ts#L60-L94) · [Earlier tour order](https://github.com/AleCyriaco/understand-anything/blob/57a25ed4aaca8a116a6f6e011a578985c18e78c6/understand-anything-plugin/agents/tour-builder.md#L220-L233) · [Maintained tour order](https://github.com/Egonex-AI/Understand-Anything/blob/b232f356446295e4eaa05b9b285e08ce5cd5e8a0/understand-anything-plugin/agents/tour-builder.md#L207-L221)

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
