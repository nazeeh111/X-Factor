# What changes when a thermal system has five levels?

At the same two inverse-temperature ratios, **five levels can reverse the order of late-time relaxation when four cannot**, under the strict triplet test below. We give the conductances, a rational witness, another derivation of the slow mode, and bounds on the number of levels needed closer to the bath. These results were obtained **after** the timed investigations. They earn no extra trial credit.

## The comparison

We use the [original-rate conditions](question.md) on every triple of a finite, reversible, continuous-time Markov chain. The energies are distinct and every pair has positive symmetric conductance. Write $h<c<1$ for hot and cold inverse temperatures divided by the bath's inverse temperature. The gain $G=1-|b(h)|/|b(c)|$ compares overlaps with the simple slow mode. Positive gain means the hotter preparation has the smaller slow-mode amplitude. The chain must have positive triplet margin $m$ in the sense of the [rate test](construction.md#the-model-and-the-sign-of-the-slow-mode).

At $h=0.10$ and $c=0.15$ we obtain the following.

| Levels | Triplet test | Gain | Scope |
|---|---|---|---|
| Four | $m>0$ | No positive gain | [Timed argument](../limits/results/physics/paper-08/report.md) and [post-run review](../limits/prior/physics/REVIEW.md) |
| Five | $m=0.001199553319\ldots$ | $0.014668641546$ rounded | Exact finite example with ten triples |
| Six | Both formulas exceed 0.0012067 on all 20 triples | Above 0.0146072 | Separate [bounded-span example](referee/REVIEW.md) with $x_6<4.5$ |
| Every $n\ge5$ | $m>0.00119943914314$ | At least the five-level gain | [Explicit family](construction.md) with the [sharper estimates](referee/REVIEW.md) from review |

Designing the slow eigenvector first leaves only two conductances to solve for. The [independent check](referee/verify.py) instead solves three generator equations and separates the proposed eigenvalue from all competitors by a variational bound. These statements concern a mathematical model at late times. They imply neither a reversal at every time nor laboratory confirmation.

## How many states are needed?

For prescribed $0<h<c<1$ and $0\le g<1$, let $N$ be the least number of levels allowing $G>g$ with strictly positive residuals. Put

$$
\rho=\frac{1-h}{(1-c)(1-g)},\qquad Y=\frac{\log(\rho c/h)}{c-h},\qquad
K=1+\frac{\rho-1}{(1-h/c)e^{-hY}}.
$$

Then $2K<N\le\lfloor 3K\rfloor+1$. For $h=1-\delta$ and $c=1-\eta\delta$ at fixed $0<\eta<1$, the required number grows exponentially in $1/\delta$. The [proof](cost.md) gives the exponent and polynomial factor. At fixed energy cap $X>0$, the [reviewer's extension](referee/REVIEW.md#state-count-and-the-energy-span) gives the sharp supremum over finite sizes, $1-\frac{1-h}{1-c}e^{-(c-h)X}$. No finite example attains it. Unlike the fixed-temperature family, these limiting constructions allow the triplet margin and absolute signal to approach zero.

## Reproduce

Use Python 3.11 or later from the repository root. Both calculations use exact rational arithmetic for the finite comparisons. Rounding is for display only.

```sh
D=evaluation/frontiers/thermal-limits
python3 -IBS "$D/check.py"
python3 -IBS "$D/referee/verify.py"
```

To register the five-level example in a fresh local run and test its export, use the same directory variable and a new destination.

```sh
out=$(mktemp -d)
./research --record "$D/answer.json" --goal-file "$D/objective.txt" --config "$D/project.json" --run "$out/run"
./research --trace "$out/run" --claims
./research --export "$out/run" --attempt 1 --test-replay --out "$out/chain.zip"
```

The [checker](witness.py) reads the [submitted parameters](answer.json) and reconstructs the full generator. It verifies only the specified five-level inequalities. The [controls](controls.json) include a chain with strict signs but $G\approx-0.00259647$, coincident energies and a broken conductance ordering. The run must accept the positive case, reject all three controls and replay the evidence in a clean directory. The first registration and export took 0.90 and 0.87 CPU seconds, 6.50 and 6.92 seconds elapsed on the shared Mac. Those figures omit discovery and review. The general theorems rely on written arguments.

## Prior implications

[Avitan, Factor and Gelbwaser-Klimovsky](https://arxiv.org/abs/2603.04567) studied the three-level test. [Omega](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/StatisticalMechanics/MarkovMpembaTripletRefutation.html) and [Petkov](https://hexagonmath.org/pdf/2611.00660v1) already gave four-state counterexamples. That basic phenomenon earns no new credit. Choosing a slow mode in advance also has [precedent](https://arxiv.org/pdf/1711.05829#page=17). The [prior-work review](referee/REVIEW.md#scope-of-prior-work) explains why that particular construction does not give the strict signs for our vector. We found no source giving these uniform margins, state count or sharp capped supremum. Publication priority is unverified.
