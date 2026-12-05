# <img src="docs/media/masthead.svg" width="860" alt="X Factor">

**X Factor helps your coding agent investigate open questions in mathematics, science and engineering.** Give it a conjecture, a paper to reproduce, or notes from unfinished work. It uses your selected model and tools to check prior work, test an idea and explain what the evidence establishes.

## Start in your project

Open your project in an agent that can read files and run commands. Paste this into the chat.

```text
Install X Factor in this project.
https://github.com/nazeeh111/X-Factor
```

Then ask your question. For example, *“If I add the same cost to every edge of a graph, does the cheapest route stay the same? Give me a proof or a counterexample.”*

The agent can answer a bounded question in the chat. For work you want to resume or independently check, ask it to keep a research run. The run saves attempts, evidence and open questions in your project. You choose when to get explanations or take part in decisions. [Project setup and preferences](docs/connect.md#set-up-x-factor-in-a-project) · [Continue from existing notes](docs/connect.md#continue-work-already-in-progress)

## Replay a checked result

What is the cheapest route from S to T? In this bundled example, a search finds a route costing **7**. A separate checker verifies its cost and proves that every route costs at least 7.

<img src="docs/media/route-certificate.svg" width="470" alt="Directed network. The highlighted route goes from S to A for 2, A to B for 1 and B to T for 4. Other edges are S to B for 4, B to A for 1 and A to T for 6.">

From the repository root on a POSIX system with Python 3.10+, run the offline replay. It uses a scripted model adapter and the Python standard library.

```sh
python3 -S examples/plug-in/test.py
```

The search labels S, A, B and T with 0, 2, 3 and 7. The checker confirms that each edge costs at least the increase in its label. Along any route, those increases add up to 7. The replay verifies the minimum in two rounds and rejects a route costing 8 claimed as optimal. [Inspect the checker](examples/plug-in/check.py) · [Adapt the example to your project](examples/plug-in/README.md)

## Research records

- **A finite result for an open conjecture.** An Erdős–Straus investigation found the sharp search cutoff on 179,468 primes in six residue classes below 100 million. The record includes the witnesses and an independent check. The certificate covers that finite domain. [Read the investigation](examples/erdos-straus/README.md)
- **A counterexample you can study.** On a three-vertex graph, adding 2 to every edge reverses the cheapest route. The notebook preserves both attempts and the checker's calculation. [Read the worked example](examples/learning-journey/README.md) · [Study a finding from your run](docs/learning.md)

[Export a finding for replay](docs/passes.md#reproduce-a-checked-certificate-on-another-machine) · [Prepare a paper](docs/paper.md) · [CLI reference](CLI.md) · [Research archive](evaluation/README.md) · [MIT license](LICENSE)
