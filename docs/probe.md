# Compare candidate certificates in one tool call

A command model can send up to 16 named certificates to a project's checker in one research round. It receives exact checker feedback for each candidate and can use its next round to refine or submit a witness. Use this optional capability when speculative calls to the verifier are cheap, side-effect-free and authorized. Its results are exploratory. Submit the selected certificate through the primary verifier to establish a finding in the investigation.

## Register the tool

Add a capability to the trusted run configuration. In this example the configuration is `project.json`, the original UTF-8 objective is `objective.txt`, and paths relative to the checker use the configuration's working directory. Replace the absolute path to the integration with the installed location. Include the verifier code and every input that can affect its verdict in `evidence_files`.

```json
{
  "verifier": ["python3", "check.py"],
  "evidence_files": ["check.py", "instance.json"],
  "capabilities": {
    "probe_candidates": {
      "bind_verifier": true,
      "description": "Check 1 to 16 candidates. Input contains candidates, each with a distinct id and a certificate. Inspect the best candidate in each comparable group. Submit the selected witness separately.",
      "argv": ["python3", "/path/to/Project-Z/integrations/probe.py", "--config", "project.json", "--goal-file", "objective.txt"]
    }
  }
}
```

Launch with `./research --config project.json --goal-file objective.txt --model YOUR_COMMAND`. The capability setting `bind_verifier` binds each call to the run's equipped primary verifier. Its command, effective scope, working directory, evidence root and registered file names must match the probe configuration. A mismatch stops the probe before it evaluates candidates. Equip the intended configuration explicitly when changing the checker. The outer capability timeout covers the entire batch. Choose a batch size the project can afford within that time.

The model includes a regular tool call in its response.

```json
{
  "name": "probe_candidates",
  "input": {
    "candidates": [
      {"id": "baseline", "certificate": {"setting": 8}},
      {"id": "neighbor", "certificate": {"setting": 14}}
    ]
  }
}
```

The engine supplies the original objective to the tool. It must match the goal file exactly, including line endings. Candidate IDs identify submitted certificates and may contain 1 to 64 printable characters. The tool gives the checker a standard response whose claim is the objective and whose certificate is the candidate's supplied JSON value. It validates the whole input before starting any checks.

## Interpret the observation

Each row in `results` includes the candidate ID, checker status, detail and measurement. A `measured` row gives its exact value and a zero-based index into `groups`. The group records the metric name, scope, direction, conditional status, stated assumptions and best candidate ID. Fractions are compared exactly. Equal values retain the earliest candidate in the input. Each group has its own best value. Different conditional details stay separate. For a declared [integer bound](../CLI.md), the group preserves the original value and records the implied integer as `effective_value`. An inclusive bound of 200½ and one of 200 tie on an integer upper bound.

An `unmeasured` row has no eligible exact metric. Its checker detail can still explain what failed or what narrower fact was established. A checker that establishes infeasibility can explicitly return the boolean `"feasible": false`, which yields an `infeasible` row. An unresolved verdict alone leaves feasibility unknown. Full verifier statuses and any `verified_claim` remain visible as exploratory feedback. Additional checker-defined diagnostics appear under `feedback`. A large observation can be read through the normal record reader. [Tool observation retrieval](connect.md)

The observation records the objective, verifier identity and registered input digests. A change to registered evidence during the batch discards the comparison. The next research packet checks those digests again and withdraws an obsolete winner. Run a fresh probe to compare candidates under the new inputs. The record reader preserves the old observation as historical evidence. Submitting the chosen certificate runs the primary verifier against the run's current configuration and inputs.

A native host with shell access can run the project checker directly on a bounded candidate list and submit its choice once. To evaluate a standalone snapshot, provide `{"objective": <exact goal text>, "input": {"candidates": [...]}}` on stdin to `python3 integrations/probe.py --standalone --config project.json --goal-file objective.txt`. Projects with an efficient batch scorer can keep exposing it through the ordinary capability interface.

## Reproduce the command comparison

Run `python3 -m unittest discover -s tests -p test_probe.py -v`. A deterministic text-only command receives a fixed list of five settings and chooses its final certificate from checker feedback. Every arm has a six-turn cap. The final submission adds a proposed lower bound and the primary checker verifies the minimum over the entire registered domain. Independent enumeration also gives error 4 at setting 14.

| Method | Scientific checker calls including final verification | Command-model turns used | Verified minimum |
| --- | ---: | ---: | ---: |
| Submit candidates one at a time | 6 | 6 | 4 |
| Project-specific batch capability | 6 | 2 | 4 |
| Portable batch capability | 6 | 2 | 4 |

The five settings and search policy are fixed across arms. The comparison measures command turns and verifier use. Discovery quality under a free-search budget requires a separate experiment. [Integration tests](../tests/test_probe.py)
