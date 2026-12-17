# Testing a directed transfer inside the iteration

Registered 14 December 2026 around 07:01 UTC. The [local problem](directed.md) is solved to a numerical primal–dual tolerance on three completed training trajectories at five checkpoints. All 419 bins on those samples requiring sharing at the prescribed inverse threshold used less sharing than a common contrast. Their mean cost in the local benchmark is higher. This motivates an experiment **before** running the new rule inside any training step.

## Paired choices

Use exactly one complete run per arm and seed. Use the same channel-specific maps with a scalar dictionary as the envelope experiment, K=2, RGB, 32 by 32, eight filters of support 8 by 8. Take 250 outer iterations with coding parameter 3, dictionary parameter 2.2, coding penalty 0.1 and inverse threshold 1/8. No parameter selection on these observations. Seeds 345, 2217 and 6102 repeat known input settings. Seeds 4703 and 9281 supply previously unrun draws. The photos remain from the same four sources. Reserve the last two draws as a separate comparison. Use the same four fixed Barbara crops as before with 60 coding iterations at each final dictionary. These are development images.

Rotate the order of the four methods by seed, starting with ordinary singleton consensus and then the common realized contrast, guarded envelope and directed solver. Ordinary consensus also gets a matched upstream reference. Compare the three earlier training endpoints to the original runs on the repeat inputs.

## Method

Use the full three-column positive semidefinite optimization in each group with the scalar penalty unchanged. Screen the identity. Where optimization is required, choose a feasible point with numerical loss interval width at most 0.00001 and require column conservation. Apply the square roots of identical masses to both design and target. Make the edge columns of the real FFT conjugate by averaging allocation matrices for each reflected pair if needed. The feasible region is convex and unchanged by simultaneous complex conjugation. Test the assignments, the applied weighted data and the inverse response at the same five steps as earlier. Record identity fractions and per-step sharing, including a common comparator on identical coefficients. Do not suppress timing for this extra diagnostic.

The primary comparison is the directed versus ordinary consensus training endpoint at matched steps. Also show fixed-work test losses, dual gaps, wall and CPU costs and any slower or failed cases. Report the previous 0.5% settling and 60% reduction-ratio criteria separately. No advantage in optimization, model quality or speed follows from a theorem about sharing. If the iteration runs into numerical, resource or replay failures, keep the failures and identify any changed protocol before further runs.
