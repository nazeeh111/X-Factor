# Reproduce the interrupted calibration handoff

Each published case includes the original and corrected campaign, acquisition receipts, scientific code, verifier configuration, native checkpoint and its frozen SHA-256 manifest. The confirmation cases also include the shared fast per-cell adapter. These four cases are public replay material. A blind comparison requires newly drawn cases and a separate answer custodian.

From the repository root, use Python 3.10 or later to prepare an episode in a new directory.

```sh
python3 -B evaluation/restart-benchmark/prepare.py cedar /tmp/calibration-replay-cedar
(cd /tmp/calibration-replay-cedar/direct && shasum -a 256 -c SHA256SUMS)
(cd /tmp/calibration-replay-cedar/xfactor && shasum -a 256 -c SHA256SUMS)
diff -qr /tmp/calibration-replay-cedar/direct /tmp/calibration-replay-cedar/xfactor
python3 -B xfactor.py next /tmp/calibration-replay-cedar/xfactor/native
```

Use `alder` or `birch` for the original cohort and `cedar` or `linden` for the confirmation cohort. The optional `--xfactor /path/to/xfactor.py` selects another installed CLI. The preparation command checks the archive and every file in the selected case. It feeds the recorded historical responses to the CLI against the old release and requires the resulting claims, scores and evidence hashes to match the frozen verifier receipts. It then installs the corrected campaign in the shared evidence directory and provisions the same resulting files in both desks. Each desk has its own writable native state and per-call logs. Keep the shared `common/` directory beside the desks. To relocate again, prepare a fresh destination. Native run IDs, request IDs, timestamps and the bound working directory depend on the reconstruction.

Give each investigator the `BRIEF.md` in its desk. Run the published public checker in that desk with `python3 -B validate.py final.json`. To independently regrade the recorded study submissions and timing windows, run `python3 -B evaluation/restart-benchmark/replay.py` from the repository root.

The archive SHA-256 is `860be5189ae5a45634f07c0c9a2208a0bd43214a1a8f76e9ff960c44451a7fcd`. Archive entries follow the layout `cohort/case/relative-file`. The deterministic ZIP uses sorted entries, fixed ZIP timestamps and modes, and stored file bytes. The four original native states retain their generic absolute temporary evidence paths, synthetic run IDs and acquisition timestamps. A scan of the archived text found no personal home directories, account names, email addresses, service URLs or recognizable credentials.

## Generate new blind cases

From the repository root, the custodian can prepare two new instances before giving investigators access. The command uses the same generator and genuine historical acquisition procedure as the confirmation cohort. It draws two independent 128-bit seeds once, records their commitment and admissibility, recomputes old exact receipts, and initializes each historical run through the released CLI.

```sh
python3 -B evaluation/restart-benchmark/generator/generate.py /tmp/new-calibration-study
```

Keep the generated `private/` and `build/` directories outside the investigator environment. Provide each arm a fresh copy of the corresponding `packets/cedar/` or `packets/linden/` directory and read access to that case's `common/` evidence directory at the recorded path. Each investigator uses its own writable desk. These case names identify positions in the pair across draws. The seeds determine their contents. Review the custodian's `private/admissibility.json` before launching the comparison. A current tie makes an episode ineligible under the unique-design contract. Preserve the draw and report its status.

A coordinator can monitor a fresh desk from dispatch using the command below. The last argument identifies a new private directory for its sealed submissions and verdict. The independent grader also accepts a single final artifact. To regenerate the same scientific cases in another new location, pass `--seeds /path/to/private/seeds.json` to the generation command. Measured acquisition times and native runtime metadata are newly recorded.

```sh
python3 -B /tmp/new-calibration-study/private/watch.py cedar /path/to/assigned-desk /path/to/new-private-spool
python3 -B /tmp/new-calibration-study/private/grade.py cedar /path/to/assigned-desk/final.json
```
