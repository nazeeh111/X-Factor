# Numeric implication under a token budget

**Adding instructions or a computed hint did not improve this model.** In this small forced choice experiment, every method answered at least once correctly on each case. Requiring all three decisions to be correct changes that picture.

| Variant | Correct out of 36 | Cases with 3/3 | Prompt + generated tokens | CPU s per correct | Total wall s |
|---|---:|---:|---:|---:|---:|
| Plain | 18 | 1 of 12 | 3,555 + 108 | 16.09 | 926.79 |
| Extra instructions | 16 | 0 of 12 | 4,707 + 108 | 22.27 | 1,114.45 |
| Computed comparison in prose | 16 | 0 of 12 | 4,230 + 108 | 20.21 | 927.11 |

[Preregistered local protocol](protocol.md) · [Prompts and grading](trial.py) · [All 108 observations](observations.jsonl)

The three samples change seed **and** option order. The plain arm chose A on 34 of 36 decisions. Each augmented arm chose A every time. A fixed A response earns 16/36 and at least one correct answer on every case. All outputs contained a letter followed by the option text. All would fail a strict single-letter-only parser. The frozen score uses the first non-space character. The two extra plain successes are too few to support a benefit. Option bias, 12 authored examples and one local model limit interpretation. This is a negative result about a short decision format. It says little about open-ended investigation with another model.

The scoped arithmetic operation itself matched the 12 authored keys. Its use in [attribution](../../integrations/attribution.py) is to report a signed comparison explicitly. Training a model to select a letter or trusting its paraphrase would add no demonstrated value. The operation requires the correct hypotheses, units and source to be supplied. It never establishes the truth of a citation or priority.

## Reproduce

Rebuild the prompts, compare their hashes and recompute all scores and resource totals offline.

```sh
python3 -B -S evaluation/decision-cost/trial.py
```

To repeat inference, build [predict.cpp](predict.cpp) against the local CPU build of [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/aa16847d7). Pass the same interface headers and a compatible local library directory. This run used the x86_64 Ollama libraries under translation on an Apple Silicon machine, a new process for every prompt and one inference thread. The local Qwen3 0.6B quantized weight file had SHA-256 `7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa`. No weights or third-party headers are bundled. Timings include model loading and shared-host contention.

```sh
c++ -std=c++17 -O2 -I"$HEADERS" evaluation/decision-cost/predict.cpp \
    -L"$LIB" -Wl,-rpath,"$LIB" -lllama -lggml -lggml-base -o predict
python3 -B -S evaluation/decision-cost/trial.py --executable ./predict \
    --lib "$LIB" --weights "$GGUF" --output observations-new.jsonl
```

The observation file resumes only from the exact recorded sequence. Choose a new file to rerun all rows. The initial smoke test failed to answer 2 + 3 within a 12-token output budget. A subsequent 9-cube pilot was used to check the transport and prompt format. These development calls are excluded from the comparison and cannot count as new replications. The [paired investigations](../replication/protocol.md) use a different model and endpoint.
