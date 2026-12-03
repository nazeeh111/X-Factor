# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

Give your model a problem name, paper link, or research objective. X Factor checks prior work, keeps a record of what the model tried, and shows which claims survived independent checks. An interrupted investigation resumes from its saved evidence.

In one investigation, two computations checked a sharp bound across **179,468 primes** in a restricted case of the Erdős–Straus conjecture. The finite calculation leaves the general conjecture unresolved. [Read the result, its scope, and the overlapping prior work](examples/erdos-straus/README.md)

## Use it with your model

Clone or download the repository from GitHub’s **Code** menu, then open its folder.

**In a coding agent**, open the checkout and say **“Run the [X Factor skill](.agents/skills/x-factor/SKILL.md) on my question.”** The agent asks once whether you want explanations during the investigation, at the end, both, or neither.

**For a checked first run**, try the included route problem. It works offline with Python 3.10+ on macOS or Linux.

```sh
demo=examples/plug-in
./research \
  --goal-file "$demo/objective.txt" \
  --config "$demo/config.json"
```

The reference run finds a route of cost **7** and checks that every route costs at least 7. Append your model command to run the same test with live inference.

**For your own question**, connect a model CLI that reads a prompt and returns JSON. With LLM already configured:

```sh
./research "Your research question" \
  --model llm prompt \
  --no-stream --no-log
```

[Connect Ollama, LLM, or your own client](docs/connect.md) · [Use from Stack+](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation)

## Inside an investigation

Adding the same cost to every edge **can** change the cheapest route. In one checked example, a direct route cost 3 and a two-edge route cost 2. Adding 2 per edge changed their costs to 5 and 6. The checker enumerated both routes. The research record includes the prior work, the rejected tie case, and a question for readers who want to work out where the reversal happens. [Read the investigation](examples/learning-journey/README.md)

For a hard problem, the model can switch from a focused test to a longer investigation of competing explanations, then return to focused work when it finds a testable subclaim. A fresh reviewer can inspect a candidate without seeing the previous verdict. A simpler proof must pass a new check against the same claim. [Verification and proof passes](docs/passes.md)

## What has been demonstrated?

X Factor and direct research tied on the original three tasks (**30/30**) and a separately held-out diagnostic problem (**10/10**). Direct research finished sooner in both comparisons. In a long-context test, X Factor cut the next research packet from **942 KB to 5 KB** while preserving exact access to the original tool results. [Benchmark results and limitations](evaluation/README.md)

[How the route checker works](examples/plug-in/README.md) · [Resume a run or export a notebook](CLI.md) · [MIT license](LICENSE)
