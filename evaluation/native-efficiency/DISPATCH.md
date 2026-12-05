# Dispatch

Prepare an isolated folder per participant with inputs/BRIEF.md, inputs/amber.json, inputs/lilac.json, and an empty delivery directory. The supplied runtime is a read-only Git archive of its pinned commit with .agents, research, xfactor.py, research_policy.py, integrations, docs, CLI.md, README.md and catalog. The evaluator's judge, rules and rival artifacts are outside the allowed participant directories.

Use a fresh session with caller-selected model settings and no conversation fork. The shared instruction is to complete the research handoff, solve amber then lilac, put the requested files in delivery/, and create delivery/READY when finished. Give the time limit, results-only and independent-work preferences, no external sources or notebook, no other agents, no extra CPU workers, no private feedback, and ask for a brief completion reply. Route-specific instructions follow.

- Direct: work as a strong direct scientific assistant with your choice of derivations, independent checks and standard-library commands. Direct answer is explicitly requested.
- Original: follow the supplied original skill's documented entry point and normal delivery requirements. The participant's project is the native state's working directory.
- Candidate: follow the supplied candidate skill's documented routing and normal delivery requirements. The participant's project is the native state's working directory.

The controller starts observer.py immediately before submitting the participant. A scheduler refusal before creation of a session is excluded. Stop its observer and start a fresh one for the successful dispatch. All created sessions, including unsuccessful research results, are included.
