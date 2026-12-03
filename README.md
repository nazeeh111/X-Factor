# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

X Factor turns a problem name, paper URL, or research objective into a resumable investigation. Your coding agent checks prior work, tests approaches, and records what the evidence supports and what remains open.

[Start an investigation](#start-an-investigation) · [Benchmarks](evaluation/README.md) · [CLI](CLI.md)

## Start an investigation

Clone or download this repository, open it as a project in your coding agent, and use this prompt.

> Run the X Factor skill on [your research question].

The agent uses your current model and tool access. Choose when you want explanations, or ask it to work hands-off. To continue later, ask it to resume the saved run.

From a terminal, use `./research "Your question" --model YOUR_COMMAND`.

[Project skill](.agents/skills/x-factor/SKILL.md) · [Use with Stack+](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation) · [Connect a model](docs/connect.md)

A saved run records sources, attempts, and checker findings. Recheck claims against changed inputs or export a local HTML notebook. The benchmarks compare verified progress against the same model working directly and include saved submissions and replay commands.

[Verification passes](docs/passes.md) · [Design notes](docs/design.md) · [MIT license](LICENSE)
