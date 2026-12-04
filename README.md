# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

X Factor is an autonomous research framework for algorithmic discovery, mathematical proof, and computational science. Give your model a conjecture, a source link, or an experimental question. It checks what is already known, tests competing explanations, and saves the strongest result it can verify along with what remains open.

[Benchmarks](evaluation/README.md) · [Learning](docs/learning.md) · [Manuscripts](docs/passes.md#manuscript-handoff) · [CLI](CLI.md)

## Start an investigation

Open your project in your coding agent and paste this instruction.

```text
Install this in my project.
https://github.com/nazeeh111/X-Factor
```

On first interactive install, your agent asks two questions and saves your answers for this project.

- **When would you like to learn?** Just the result, as we go, at the end, or both.
- **When should I involve you?** Work independently, send checked updates, or ask about consequential decisions.

You can choose a quiet run with a final lesson, or follow the research closely with no lessons. [Project setup](docs/connect.md#set-up-x-factor-in-a-project)

Then send your problem name, source link, or full brief. “Solve [conjecture name]” is enough. Your agent uses its existing tools and resumes from the last check. In a checkout of this repository, Codex can start investigating immediately. Other skill-aware hosts can select `x-factor`.

From a terminal in a project installed by the instructions above, use `./.x-factor/engine/research "Your question" --model YOUR_COMMAND`.

[Use with Stack+](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation) · [Connect a model](docs/connect.md) · [Run the offline example](examples/plug-in/README.md)

Ask “What has been checked so far?” for the current result and its evidence. Resume the investigation after an interruption, practice a finding with the tutor, or request a manuscript from the checked record.

[Research criteria](docs/research-criteria.md) · [Design notes](docs/design.md) · [MIT license](LICENSE)
