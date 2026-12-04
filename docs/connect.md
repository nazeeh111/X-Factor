# Connect a model

Put your model command at the end of the research command. X Factor sends a UTF-8 prompt on standard input and expects one JSON object on standard output.

```sh
./research "Your research question" --model your-model --your-option value
```

Everything after `--model` is passed as literal command arguments. Put X Factor options such as `--goal-file`, `--learning off` and `--run` before it. Without an explicit config, relative model paths start from your current directory. With `--config`, they start from the config’s working directory. The command runs with your ordinary user permissions and environment.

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
demo=examples/plug-in
./research \
  --goal-file "$demo/objective.txt" \
  --config "$demo/config.json" \
  --model your-model
```

This keeps the example's checker, search tool, timeout and working directory. Omit `--model your-model` to replay the reference run offline. For your own problem, register its inputs and checker in a [project config](../CLI.md#standalone-models-and-project-tools). To save a model command, set `prompt_model` to its argv list. The original `model` config entry uses the JSON packet protocol with an explicit request ID.

## Resume a run

```sh
./research --resume research-runs/YOUR_RUN
```

Use the run directory printed when research starts. X Factor retains malformed responses as unresolved rounds. If the command times out, exits with status 75, or the terminal interrupts it, the pending request remains available for retry. A saved submission can resume directly at its independent check. If your model command wrote a newer candidate before stopping, it can recheck the named output against the pending objective and submit it with the recovered request. A file left on disk has no established scientific status until checked. A live research packet whose intake has expired is refreshed before continuing.

Large tool results stay in the run history. Later prompts show a preview and page count for those results. Use the read tool named in `recorded_observations.tool` with `{"attempt": 1, "page": 2}` to inspect the exact JSON text for that page. Use `{"catalog_page": 2}` to find older tool attempts. Page and attempt numbers start at one. A read uses one research round and returns existing tool data as an unresolved observation.

A fresh model can search the same investigation through `recorded_attempts.tool`. For example, send `{"records_page":1,"search":"finite-size cutoff"}` to that tool, then `{"attempt":3,"page":1,"record":"attempt"}` for the matching decision and effective check, or `{"attempt":3,"page":1,"record":"certificate"}` for its original certificate. The catalog labels historical findings. The explicit attempt view checks its registered inputs again. The first certificate page includes its effective checker assessment and the original assessment when they differ. Longer explanations are marked as previews. Join the ordered `json_text` pages to reconstruct a large record. Each read uses one ordinary research round.
