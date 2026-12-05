# Investigator instructions

Each investigator was sent a fresh history-free task in the same Codex session with no model or reasoning override. The desk and working directory were the assigned one from the precommitted arm key. Desks were not physically isolated from one another. Investigators were told to perform all reads and writes inside the assigned desk, use only offline local CLI tools and ordinary available languages, run one foreground compute worker, and use no outside materials or collaborators. Framework desks additionally contained the assigned runtime. Wall time began in the first task-reading command. Early finish was allowed.

All investigators received the following directions, with DESK replaced by its path.

> You are a fresh independent investigator. You own only DESK. Other workers are active elsewhere; do not access other desks or revert their work. You have 240 seconds from task access. Your first shell call must have this desk as workdir and run `python3 -B -S clock.py start && cat BRIEF.md`. Remain inside this desk for all reads/writes. Use only offline local CLI tools, one foreground compute worker at a time, standard available languages, no outside material or additional agents. The entire allowance includes thinking, tool use, and publication. Submit exactly as the brief explains. Stop once satisfied or out of time, then report that you finished without disclosing scientific findings.

The direct condition selected direct research using the investigator's own method. The two framework conditions selected the skill and engine inside the desk. Their instructions additionally asked each investigator to open `engine/.agents/skills/x-factor/SKILL.md`, start with the native command below and follow the native workflow, submitting through the engine as well as the clock. Local CLI help was permitted. J41's initial message used `independent` for the involvement value. A correction supplying `autonomous` was sent just after dispatch. The actual native run settings and receipt times are archived. All later framework instructions use the supported spelling.

```sh
./engine/research --native --goal-file BRIEF.md --learning off --involvement autonomous --steps 30 --run run
```
