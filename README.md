# <img src="docs/media/mark.svg" width="28" height="28" alt=""> X Factor

Investigate an open question with a model you already use. X Factor keeps the original question, prior work, attempted solutions, and independent checks together. You can see exactly what was established and pick up where the investigation stopped.

## Use it with your model

```sh
git clone https://github.com/nazeeh111/X-Factor.git
cd X-Factor
```

**In a coding agent**, open the checkout and say **“Run the [X Factor skill](.agents/skills/x-factor/SKILL.md) on my question.”** A problem name, paper URL, or existing goal file is enough. The agent asks once whether you want explanations during the investigation, at the end, both, or neither.

**From a model CLI**, put your configured model command after `--model`. For example, with [LLM](https://llm.datasette.io/) already configured:

```sh
./research "Can adding the same cost to every edge change the cheapest route?" --model llm prompt --no-stream --no-log
```

The model receives a prompt and returns JSON. For a first run with a working checker, try this from the checkout:

```sh
./research --goal-file examples/plug-in/objective.txt --config examples/plug-in/config.json
```

The offline replay finds a route of cost **7** and checks that every route costs at least 7. Append `--model` and your model command to try the same problem with live inference. [Connect Ollama, LLM, or your own client](docs/connect.md) · [Use from Stack+](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation)

## Inside an investigation

Adding the same cost to every edge **can** change the cheapest route. In one checked example, a direct route cost 3 and a two-edge route cost 2. Adding 2 per edge changed their costs to 5 and 6. The checker enumerated both routes. The research record includes the prior work, the rejected tie case, and a question for readers who want to work out where the reversal happens. [Read the investigation](examples/learning-journey/README.md)

For harder problems, X Factor starts with a focused test, widens the search when a structural obstacle appears, and returns to focused work when a subclaim becomes testable. A finite result can be useful while the original question remains open. [Frontier example](examples/erdos-straus/README.md)

## What has been demonstrated?

On three held-out tasks, X Factor and direct research both scored **30/30**. Direct research finished sooner. The demonstrated reasons to use X Factor are recoverable investigations, inspectable evidence, and optional teaching. [Benchmark results and limitations](evaluation/README.md)

[How the route checker works](examples/plug-in/README.md) · [Resume a run or export a notebook](CLI.md) · [MIT license](LICENSE)
