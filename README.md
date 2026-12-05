# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

**X Factor is a research framework for coding agents.** Give your model a conjecture, a paper to reproduce, or an experiment that stopped halfway through. It can test competing explanations, check a result against the original question, and leave the code and evidence another researcher needs to reproduce it.

## Start in your project

Open your project in a coding agent that can read files and run commands, such as Codex, OpenCode or Claude Code. Paste this into the chat.

```text
Install X Factor in this project.
https://github.com/nazeeh111/X-Factor
```

Then ask a question in the same chat. For example, attach a paper and ask, “Can you reproduce Figure 2 from the parameters in the caption?” A bounded question can end with an answer and a working checker. For an investigation that spans sessions, ask the agent to **keep a research run**. You can return with new measurements and see how they change the earlier conclusion. [Project setup](docs/connect.md#set-up-x-factor-in-a-project) · [Resume from notes](docs/connect.md#continue-work-already-in-progress) · [Connect a model command](docs/connect.md#run-a-model-command)

If work stalls, ask the agent to **try a moonshot**. It can test a different explanation or representation against a small case, then return to focused work within the same budget. Ask “Where did we leave off?” to recover the current evidence and next test. [Research controls](CLI.md)

## Learn alongside the research

Choose **as we go** during setup and X Factor offers to open Study when the first verified finding is ready. The app comes with the local installation and follows the investigation in your browser. Open the exact evidence behind a finding, try an explanation in your own words, and return for practice. If you prefer **at the end**, Study waits for the closing result. You can also open it only when you ask. [Study guide](docs/learning.md)

## Inside an investigation

**Can an initially hotter system get closer to equilibrium first?** In a reproduction of a three-state model, the hot and cold relaxation curves crossed as reported. Using the parameters printed in the paper, a second researcher found that the slowest relaxation mode reached its peak near a temperature of 0.401. The paper reports about 0.418. The note gives the inputs and separates the reproduced effect from the numerical discrepancy. [Read the physics note (PDF)](evaluation/field-research/three-state-relaxation/mpemba-research-note.pdf) · [Reproduce the calculation](evaluation/field-research/three-state-relaxation/README.md)

**How many machine orders must change to improve a schedule?** For the published Ta32 schedule of length 1783, improving it requires changing the order of jobs on at least twelve machines. The paper ships with editable source, the schedule, and the certificates that rule out improvements through eleven machines. [Read the scheduling paper (PDF)](evaluation/release-field/paper/paper.pdf) · [Inspect the certificates and rebuild the paper](evaluation/release-field/paper/README.md)

## Replay a checked result

Try a small complete investigation offline. From the repository root on a POSIX system with Python 3.10 or later, run the bundled scripted example.

```sh
python3 -S examples/plug-in/test.py
```

<img src="docs/media/route-certificate.svg" width="470" alt="The route S to A to B to T costs 2 + 1 + 4. Other edges are S to B for 4, B to A for 1 and A to T for 6.">

The solver finds a route costing **7**. A separate checker labels S, A, B and T with 0, 2, 3 and 7. Every edge costs at least the increase in its label, so every route from S to T costs at least 7. The replay also rejects a route costing 8 claimed as optimal and a certificate submitted for a changed question. [Inspect the checker](examples/plug-in/check.py) · [Use your own problem](examples/plug-in/README.md)

[Research archive](evaluation/README.md) · [Export a checked finding](docs/passes.md#reproduce-a-checked-certificate-on-another-machine) · [Prepare a paper](docs/paper.md) · [CLI reference](CLI.md) · [MIT license](LICENSE)
