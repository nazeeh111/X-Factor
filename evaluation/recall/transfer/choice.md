# Does a local model improve selection after an interruption?

This separate component experiment follows the [four-reader protocol](protocol.md). That comparison and its primary outcome are unchanged. The [earlier choice experiment](../../decision-cost/README.md) found a strong preference for A. Test a different decision with **every ordering by cyclic rotation**, preserving the association with the original position. Fix the design and driver before any author receives the new assignment.

## Selection and input

Within each subject sort the positive questions by SHA-256 of the UTF-8 canonical JSON array of objective and note (empty string if absent), using question ID only to break exact ties. Take four. Repeat for two negative questions. The fixed 4 + 2 sampling is independent of retrieval success. These weights deliberately oversample negative controls. Keep all 24 questions, including those the reader missed.

Compare the packets returned by Notes, Current and Lexical on all 24 questions. Use their unmodified first choice as each baseline (if empty, abstention). In each packet offer the three leads in their original order, padding missing positions with explicit unavailable options, followed by an abstention option. Show the question, latest note if any, and for each lead the original research question, finding, type of support and any assumptions. Hide all path, ID, answer, rank, score and explanation fields. Give each option each of the four labels once, including unavailable options and the abstention. Randomize execution order by a digest of the plan.

## Inference and scoring

Use the same local Qwen3 0.6B quantized file as earlier (SHA-256 `7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa`). Start a fresh [llama.cpp process](https://github.com/ggml-org/llama.cpp/tree/aa16847d7c49c1094d076dc8e1cdd2413b485a98) per decision, CPU only, one inference thread, no sampling or tools. Allow 1,024 input tokens and one decision by maximizing next-token logits among A, B, C, D (first label on an exact tie). There is no generated continuation. Preserve raw logits, input tokens, process exit, CPU and elapsed time including model load for each call. A 300-second elapsed timeout, invalid inference, overlength prompt, or unavailable selection earns zero. Do not repeat failed decisions. Preserve partial logs on interruption and account for unmetered work.

The primary test is how often Current selects a correct first record under **all four rotations**, compared with taking its own first record. Apply the same strict provenance and whole-packet safety rule as for a first hit. An abstention is correct if and only if no evidence is requested and the packet is safe. A positive question seeking multiple leads needs only one for this decision. Report positives and negatives separately, also per-decision results, disagreements, label bias, empty selections, abstentions and CPU and input tokens per correct decision including misses. A fixed-letter policy and the raw first record are controls. Rotations do not create new questions. No automatic inference step will be installed from this trial alone.

This measures the marginal cost of choosing one lead from already retrieved records. It cannot establish a new scientific result, net savings versus conducting fresh research, hosted-model efficiency or general model superiority. Include reader costs separately from model costs. Treat altered prompts, key changes and new versions tested after opening as exploratory.

## Development controls and reproduction

Before the new authoring assignment, the driver reconstructed 288 prompts on the older catalogue and regraded constant-label and fixed-rank controls. It rejected invalid logits, an overlength token count and a late decision. The ARM64 program processed a separate 101-token archive pilot and the longest preceding-catalogue prompt by character count (424 tokens across two batches). These pilot decisions do not enter the experiment.

Build against the linked revision of llama.cpp. Set `SOURCE` to the checkout, `LIB` to the directory containing the built libraries and `GGUF` to the local weights. This host used a Release build with Metal and OpenMP off, BLAS and Accelerate on. Model weights and third-party headers are excluded.

```sh
S=evaluation/recall/transfer
c++ -O2 -std=c++17 -Wall -I"$SOURCE/include" -I"$SOURCE/ggml/include" "$S/choice.cpp" \
  -L"$LIB" -Wl,-rpath,"$LIB" -lllama -lggml -lggml-base -o choice
python3 -IBS "$S/choose.py" packets.json observations.jsonl --executable ./choice --weights "$GGUF"
python3 -IBS "$S/choose.py" packets.json observations.jsonl
```

Use packets from [the four readers](run.py). The last command rebuilds and checks the input sequence and scores a complete file without loading the model. The command with the executable continues only from a matching prefix. Choose a new path to make a fresh set of measurements.
