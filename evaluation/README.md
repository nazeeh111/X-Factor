# Research archive

The records below include the original questions, inputs, submitted results and independent checks. To reproduce one result from this checkout, run the exact experimental-design checker with Python 3.10 or later.

```sh
python3 -B -S evaluation/constructive-search/check_ceiling.py
```

## Investigations to reproduce

| Question | What you can inspect |
| --- | --- |
| Which design maximizes the smaller of two determinants? | An optimal design, an exact upper bound that matches it, and the [optimality proof](constructive-search/design-proof.md). |
| Can the initially hotter state approach equilibrium sooner? | A three-state model, published parameters, an independent calculation and a [replication note](field-research/three-state-relaxation/README.md). |
| What would it take to improve the Ta32 schedule? | The posted incumbent, machine-order constraints, branching certificates and a [rebuildable paper](release-field/paper/README.md). |
| Which structure fits the instrument after an orientation correction? | The original and corrected solution sets, unresolved possibilities and a [measurement that distinguishes them](identifiability-audit/README.md#scientific-result). |
| How far must the Erdős–Straus search go on a finite prime domain? | Generators and an independent checker for the sharp shift of 107 on 179,468 primes in six residue classes below 100 million. [Finite-domain investigation](../examples/erdos-straus/README.md) |

## Study records

Each comparison documents its tasks, methods and observed outcomes. Timing, scientific correctness and recovery after an interruption are distinct measurements.

- **Search.** [Constructive design](constructive-search/README.md) · [Frontier placement](frontier-resource-trial/README.md) · [Experiment selection](experiment-selection/README.md) · [Open construction trials](discovery-and-transfer/README.md#x-discoverybench) · [Pinned baseline](discovery-and-transfer/baseline.json)
- **Bounds and witnesses.** [Words and packing](discovery-and-transfer/word-and-packing/README.md) · [Constant-weight codes](discovery-and-transfer/constant-weight/README.md) · [No-three-in-line](discovery-and-transfer/grid-75/README.md)
- **Correction and transfer.** [Changed signoff](amended-investigation/README.md) · [Two corrected models](new-field-trial/README.md) · [Conditional history](conditional-history/README.md) · [Diagnostic retrieval](research-followup/README.md) · [Inverse problems](discovery-and-transfer/inverse-problems/README.md)
- **Handoffs.** [Interrupted research](discovery-and-transfer/README.md#x-harnessbench) · [Calibration restart](restart-benchmark/README.md) · [Scheduling study](release-field/README.md) · [Matched release study](release-study/README.md)
- **Using the framework.** [Direct and recorded workflows](native-efficiency/README.md) · [Learning and practice](learning-practice/README.md) · [Runtime measurements](performance/README.md) · [Context-size replay](journeys/observation_size.py)

[Evaluation criteria](../docs/research-criteria.md) · [Field investigations](field-research/README.md) · [Earlier studies and measurements](earlier-studies.md)
