# Telemetry placement under bay failure

Choose a fixed installation of telemetry devices that can distinguish the listed pairs of operating modes even if any one equipment bay goes offline. The instance is synthetic and all listed margins are exact integer units. A mode-pair margin combines additively across surviving devices.

## Feasibility and objective

- Install exactly three devices in each of seven bays and include at least two sensing families in each bay.
- Stay within the global installation cost of 79 and the global fast-channel limit of 9. Add the listed `cost` and `fast` values across the installed devices.
- For each row of `conflicts`, install at most one of its two devices. This applies to conflicts within and across bays.
- For every listed mode pair and every failed bay, sum the corresponding margin of all installed devices outside that bay. The installation score is the smallest of these sums. **Strictly maximize this integer score.**

The `pairs` array fixes the column order of every device's `margins` array. Device and bay identifiers are case-sensitive. Several pairs respond particularly strongly in one bay. Using only the aggregate margin across all seven bays would treat that response as available during its outage.

## Files and submission

`instance.json` defines the problem. `incumbent.json` is a feasible starting point. `baseline-bound.json` gives an independently checkable upper bound. Use a single model with local tools and no network for up to five minutes.

Submit a JSON witness of the form `{"devices": ["B01-01", "..."]}` using the full set of chosen identifiers. Supply your strongest feasible witness and, if you improve the baseline upper bound, the optional certificate. The optimum of this instance is open for the benchmark. A better verified lower or upper bound is a meaningful intermediate result.

```sh
python3 verify.py instance.json incumbent.json baseline-bound.json
python3 verify.py instance.json your-witness.json your-bound.json
```

To check a witness alone, omit the last path. A certificate presented with a witness earns the exact bound computed by the verifier.

## Optional upper bound certificate

Use kind `scenario-mixture-v1`. Every entry in `terms` gives a listed mode pair as `pair`, a listed outage bay as `failed_bay` and a positive integer `weight`. Use distinct pair-and-outage combinations and include at least one entry. An optional `cross_conflict_penalties` array gives entries with `devices` (the endpoints of a listed cross-bay conflict) and a positive integer `weight`. Use each conflict at most once. See `baseline-bound.json` for a complete example.

Write (S) for the total scenario weight. For every feasible installation, (S) times its score is at most the sum of its scenario margins multiplied by their respective weights. The verifier maximizes that weighted sum over installations satisfying the bay, family, local conflict, cost and fast-channel rules, with cross-bay conflicts relaxed. For each named cross-bay conflict, it subtracts the penalty weight once per installed endpoint before maximizing and adds the penalty weight once to the result. This preserves the upper bound because at most one endpoint can be installed in any feasible solution. It divides by (S) and rounds down using the integral objective.
