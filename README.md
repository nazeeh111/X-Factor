# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

**An autonomous research framework for algorithmic discovery, mathematical proof and computational science.** Give your model an open problem or the notes from an investigation already underway. X Factor checks what is known, tests competing approaches and keeps the strongest result it can verify.

## Start an investigation

Paste this into an AI agent that can edit files and run commands in your project.

```text
Install this in my project.
https://github.com/nazeeh111/X-Factor
```

The initial setup remembers two choices.

- **When should I explain?** Just the result, as we go, at the end, or both.
- **How involved would you like to be?** Work independently, send me updates, or ask me when you need me to choose.

Want a research notebook? Choose an existing Obsidian vault or create one during setup. You can also add individual Stack+ skills, or skip both and start researching. Send a question, a paper link or your working notes. You can add evidence or correct an assumption as the investigation progresses. [Setup and handoffs](docs/connect.md#set-up-x-factor-in-a-project) · [Learning guide](docs/learning.md)

To learn alongside a running investigation, open its local study app with `./research --study RUN` and follow the printed address. Open a specific finding with `./research --study RUN --attempt N`. You can bring a question and its selected evidence field back to your current research chat. Explain a checked finding in your own words, follow a question back to the evidence, and revise your reasoning. After transfer practice, you can schedule another session. The app recovers unfinished answers during the session and lets you choose whether to save drafts across restarts. Research can keep running when you close the app. If you configure a tutor command, you can ask your own question or answer its follow-up inside the app. Each send previews the exact question and evidence. [Study and private practice](docs/learning.md)

## What you get

Ask for a proof, a reproducible experiment, a working implementation or a paper for a particular audience. For a LaTeX paper, you receive editable source and a compiled PDF. [Prepare a paper](docs/paper.md)

You can export a checked finding with its certificate, inputs and assumptions. Add `--test-replay` to run the trusted portable Python checker on the exact public packet before the archive is published. If a constraint changes, the researcher can open a linked investigation for the revised question and transfer an explicit share of the remaining rounds. The first result stays available under its original assumptions. [Portable reproduction](docs/passes.md#reproduce-a-checked-certificate-on-another-machine) · [Amending a question](docs/connect.md#change-the-research-question)

Resume from the best checked result, see what remains open, or inspect why an approach failed. You can also request a simpler proof and have a fresh reviewer check it against the original statement and assumptions. [Research workflow](docs/passes.md)

For a long investigation, `./research --progress RUN` shows the latest committed assessment, round budget and next action while the model or checker is working. Use `./research --cancel RUN` to end further rounds and keep the evidence.

[Run a checked example](examples/plug-in/README.md) · [Research evaluations](evaluation/README.md) · [CLI reference](CLI.md) · [Stack+ integration](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation) · [MIT license](LICENSE)
