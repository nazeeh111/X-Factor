# Repeat the study with a model host

Prepare a separate directory for each arm. For example, from the repository root:

```sh
python3 evaluation/research-progress/prepare.py transfer /tmp/xf-direct
python3 evaluation/research-progress/prepare.py transfer /tmp/xf-model
```

Give each participant only its own directory and the same local programming tools. The framework arm also receives the X Factor engine and project skill at the revision being tested. Use fresh contexts with the same model, reasoning effort, time, network rules and worker allowance. The clock starts with `python3 trial.py start` in the participant directory. A native framework run uses `research --goal-file brief.md --config config.json --learning off --steps 100 --run run`; use `TASK.md` for a public frontier case. The direct arm chooses its own method.

Each arm publishes an intermediate or final `candidate.json` with `python3 trial.py publish candidate.json`. The candidate contains the submitted `witness` and an optional `bound`. Use `--report` and repeatable `--artifact` to seal a proof and replay files with that result. Failed approaches remain eligible for inspection, and late submissions are excluded. Use the case's checker on the submitted mathematical object. Adjudicate any supplemental proof independently against the original objective.

These cases, certificates and research accounts are now public. Repeating them measures reproducibility and variation on known instances. A confirmatory comparison with unfamiliar tasks needs new inputs withheld from framework development.
