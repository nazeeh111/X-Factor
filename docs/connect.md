# Connect a model

Put your model command at the end of the research command. X Factor sends a UTF-8 prompt on standard input and expects one JSON object on standard output.

```sh
./research "Your research question" --model your-model --your-option value
```

Everything after `--model` is passed as literal command arguments. Put X Factor options such as `--goal-file`, `--learning off` and `--run` before it. Relative command and file paths start from your current directory. The command runs with your ordinary user permissions and environment.

## Use a model you already have

With a running Ollama installation and a model already available to it:

```sh
./research "Your research question" --model ollama run YOUR_MODEL --format json --hidethinking
```

Ollama supports piped input and JSON mode. Use a CLI version that supports the flags in `ollama run --help`. [Ollama CLI source](https://github.com/ollama/ollama/blob/main/cmd/cmd.go)

With Simon Willison's LLM and a model already configured under the ID you pass to `-m`:

```sh
./research "Your research question" --model llm prompt -m YOUR_MODEL --no-stream --no-log
```

The model must follow the prompt's JSON instructions. If it supports structured output, you can also pass LLM's `--schema` with a schema that covers the fields required by your run. LLM's `--json` emits its own response envelope. [LLM usage](https://llm.datasette.io/en/latest/usage.html) · [LLM CLI reference](https://llm.datasette.io/en/stable/help.html)

For an API-only model or an imported Python callable, use a small command that reads all of stdin, calls your model and writes its response object to stdout. If your client returns an envelope, extract the model's answer before writing it. The wrapper owns model selection and credentials.

## Set up the checks

The prompt carries the objective, instructions, previous findings and any configured tools. The response includes `strategy`, `claim` and the research fields requested in that round. X Factor supplies the request ID. Write diagnostics to stderr and keep stdout to a single JSON object of at most 1 MiB.

A plain command gets the regular research workflow, including live intake for open questions. A model without access to live sources can report the limits in its intake. A submitted claim can only be marked verified by a trusted checker. Try the [included route checker](../examples/plug-in/README.md) with your configured model:

```sh
./research --goal-file examples/plug-in/objective.txt --config examples/plug-in/config.json --model your-model
```

This keeps the example's checker, search tool, timeout and working directory. Omit `--model your-model` to replay the reference run offline. For your own problem, register its inputs and checker in a [project config](../CLI.md#standalone-models-and-project-tools). To save a model command, set `prompt_model` to its argv list. The original `model` config entry uses the JSON packet protocol with an explicit request ID.

## Resume a run

```sh
./research --resume research-runs/YOUR_RUN
```

Use the run directory printed when research starts. X Factor retains malformed responses as unresolved rounds. If the command times out, exits with status 75, or the terminal interrupts it, the pending request remains available for retry. A saved submission can resume directly at its independent check. A live research packet whose intake has expired is refreshed before continuing.
