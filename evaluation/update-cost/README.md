# What can a continuing host avoid repeating?

[The policy experiment](../policies/README.md) retained every feedback message. In the six runs of revised X Factor, **35 requests fell from 265,463 to 100,675 bytes** with exactly the same decoded contents. The savings include the six initial requests, all transmitted whole. On the 29 follow-ups the shorter message worked every time. The simplest shortcut, appending only the last result, lost or changed fields on every follow-up.

| Method | Revised exact /35 | Bytes | Tokens | CPU ms | Frozen exact /44 | Bytes | Tokens | CPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Entire packet | 35 | 265,463 | 86,456 | 6.1 | 44 | 343,268 | 111,407 | 7.1 |
| Last result, ID and budget only | 6 | 53,700 | 21,325 | 12.5 | 6 | 65,426 | 26,745 | 15.8 |
| Reuse unchanged fields | 35 | 162,152 | 64,868 | 18.2 | 44 | 198,363 | 81,464 | 21.4 |
| Also reuse matching history | 35 | 100,675 | 33,781 | 15.9 | 44 | 118,448 | 41,086 | 21.2 |

Each column group uses that arm's actual requests. Differences in how far investigators got make sizes across arms incomparable. The frozen run supplies a second set of inputs for the same transformations. The original engine had no such option. This replay measures transport, including rebuilding the object, over two observed workloads. The CPU figure is the total per pass averaged over three passes of encoding, reconstruction where applicable and comparison. It excludes tokenization and starting a process. CPU times are noisy. All counts use the same compact sorted JSON encoding, ASCII escapes, without a chat template. Tiny changes in representation can affect counts. Token counts use the Qwen3 0.6B vocabulary. They are a proxy for the size of the messages, with **no evidence of smaller inference bills or improved research performance**. Sending the reconstructed packet to a model repeats its full input.

The [new option](../../CLI.md#keep-a-previous-request-in-a-host) carries forward only named equal fields. It can retain the exact suffix of the old history that begins the new one. It sends live results from other runs, operator choices and researcher notes anew, and omits deleted fields. Compare the parent request ID and SHA-256 of the entire reconstructed request. If either fails, retrieve the current full request. Cold start, checkpoint recovery, duplicate submission and end of run work without the previous packet. There is no additional saved history. [Interruption and correction tests](../../tests/test_continuation.py) exercise the ordinary CLI too.

## Reproduce

From the repository root, verify each input against its archived digest and compare stable counts with the [observations](measurements.jsonl).

```sh
python3 -B -S evaluation/update-cost/compare.py --check
python3 -B -S -m unittest discover -s tests -p test_continuation.py
```

For optional token counts use the same [llama.cpp headers, library and GGUF checksum](../decision-cost/README.md#reproduce) as the local decision test. The counter loads only the vocabulary.

```sh
c++ -std=c++17 -O2 -I"$HEADERS" evaluation/update-cost/tokens.cpp \
    -L"$LIB" -Wl,-rpath,"$LIB" -lllama -lggml -lggml-base -o count
python3 -B -S evaluation/update-cost/compare.py --check --tokenizer ./count "$LIB" "$GGUF"
```
