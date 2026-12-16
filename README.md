# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

**X Factor helps coding agents investigate open questions and check their answers.** Use your current model and tools. For research that spans sessions, keep the original question, remaining budget, evidence and failed attempts in a local run. If an input changes, retest the conclusions that used it.

## Start in your project

Open your project in a coding agent that can read files and run commands, such as Codex, OpenCode or Claude Code. Paste this into the chat.

```text
Install X Factor in this project from https://github.com/nazeeh111/X-Factor.
While pull request #31 is open, use the codex/project-x-research branch.
Check that I can start and resume a question without spending a research round.
```

Then ask a question in the same chat. For example, attach a paper and ask, “Can you reproduce Figure 2 from the parameters in the caption?” A bounded question can end with an answer and a working checker. For an investigation that spans sessions, ask the agent to **keep a research run**. You can return with new measurements and see how they change the earlier conclusion. [Project setup](docs/connect.md#set-up-x-factor-in-a-project) · [Resume from notes](docs/connect.md#continue-work-already-in-progress) · [Connect a model command](docs/connect.md#run-a-model-command)

If work stalls, ask the agent to **try a moonshot**. It can test a different explanation or representation against a small case, then return to focused work within the same budget. Ask “Where did we leave off?” to recover the current evidence and next test. [Research controls](CLI.md)

## Check the research

**How long can an induced path in a 9-cube be?** The archived investigators improved the supplied upper bound of 255 to 250 at best. A later reading of the literature implied 247. [Lean checks the deduction of 247 and a later argument for 244](evaluation/frontiers/face-limits/README.md) conditional on the published table. A restriction found in a timed trial led to a series of searches. Two searches now support an upper bound of **219 edges**, conditional on the earlier eight-cube forest calculations. The [first search](evaluation/frontiers/cube219/README.md) used a restriction on the endpoints. A [separate implementation](evaluation/frontiers/prefix/README.md) rebuilt all 6,182,936 masks in a [fresh Linux check](https://github.com/nazeeh111/X-Factor/actions/runs/49442522261/job/152195292086). The longest supplied construction has 191 edges. The exact answer and priority remain open. [Reduction and code](evaluation/frontiers/cube221/README.md) · [Second calculation](evaluation/frontiers/cube221/review/REVIEW.md) · [Original trial](evaluation/discovery-and-transfer/README.md)

**When is the Eliahou number nonnegative?** For numerical semigroups with four left primitives $m,m+1,a,b$, a [proof and two exact calculations](evaluation/frontiers/eliahou/adjacent/README.md) establish nonnegativity for every conductor when the smaller residue of $a,b$ modulo $m$ is at most 12. [A separate calculation](evaluation/frontiers/depth/README.md) covers **every residue through depth 24** and characterizes equality. [Lean checks the earlier criterion](evaluation/frontiers/eliahou/README.md), including $a=m+2$ through $m+4$. The unrestricted case and publication priority remain open.

**Does the printed heating example reverse?** The cooling effect reproduces near time 8.4317 in the paper's units. The printed three-state heating parameters give no strict reversal for any continuous convex divergence of the stated form. Across a specified physical rounding region, [the threshold for power divergences](evaluation/frontiers/power/README.md) lies near 208.564336. [Four-page note](evaluation/frontiers/physics/mpemba.pdf) · [Inputs and assumptions](evaluation/frontiers/physics/README.md) · [Rounding proof](evaluation/frontiers/physics/review/ROUNDING.md)

**How far must a shorter schedule move?** A strict improvement on the posted Ta32 schedule must change at least **14 of 15 machine orders** and reverse at least **37 pairs**. A second implementation reproduced the count of 444,299,227,924,285,440 ties in one specified swap neighborhood. The unrestricted optimum remains between 1774 and 1783. [The split certificate and second checker](evaluation/frontiers/inversions/splits/README.md) · [All 105 pairs](evaluation/frontiers/ta32/README.md) · [Earlier evidence](evaluation/frontiers/scheduling/README.md) · [Independent audit](evaluation/frontiers/scheduling/review/review.md)

**Does sharing less information across color channels improve training?** A directed rule reduced sharing on all five tested sets of coefficients. The two unused draws split on training and test losses. The rule took 8.5–25.1 times the training CPU of ordinary consensus, including diagnostic work. [Analysis and comparisons](evaluation/into-the-unknown/README.md) · [Applied weights and inverse checks](evaluation/into-the-unknown/proposal/code/fit_probe.py)

These are separate research investigations. They provide no estimate of how often a workflow will make a discovery. [Open questions and replays](evaluation/frontiers/README.md) · [32 follow-up trials and two independent readings](evaluation/frontiers/followups/README.md) · [Matched corrections](evaluation/replication/protocol.md) · [What it costs to reuse evidence](evaluation/retest/README.md)

## Continue after a correction

```sh
./research --progress
./research --recall RUN --find "sensor offset"
./research --trace RUN --impact
./research --retest RUN --claims
./research --resume RUN
```

Replace `RUN` with a local run directory. Use your own search terms to find shared records containing every word, then inspect the supporting evidence and assumptions. [When literal search helped](evaluation/recall/interference/README.md) The impact view shows what changed and which premises lost support. Retest uses the configured verifier. The claims view returns the current statements with their assumptions and sources. [Compare three paired corrections](evaluation/repair/README.md) Review that command and its inputs before using it on another person's run. For an interpretation or assumption that changed, attach a note with `--resume RUN --context "…"`. [Register inputs, earlier premises and prior bounds](CLI.md#trace-a-claim-and-test-a-correction)

## Replay a checked result

Try a small complete investigation offline. From the repository root on a POSIX system with Python 3.10 or later, run the bundled scripted example.

```sh
python3 -S examples/plug-in/test.py
```

<img src="docs/media/route-certificate.svg" width="470" alt="The route S to A to B to T costs 2 + 1 + 4. Other edges are S to B for 4, B to A for 1 and A to T for 6.">

The solver finds a route costing **7**. A separate checker labels S, A, B and T with 0, 2, 3 and 7. Every edge costs at least the increase in its label, so every route from S to T costs at least 7. The replay also rejects a route costing 8 claimed as optimal and a certificate submitted for a changed question. [Inspect the checker](examples/plug-in/check.py) · [Use your own problem](examples/plug-in/README.md)

[Research archive](evaluation/README.md) · [Export a checked finding](docs/passes.md#reproduce-a-checked-certificate-on-another-machine) · [Prepare a paper](docs/paper.md) · [CLI reference](CLI.md) · [MIT license](LICENSE)
