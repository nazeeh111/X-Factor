# One conclusion after a correction

A researcher asks whether a particular quantitative statement remains justified. Should the harness revisit the entire ledger, just the required earlier claims, or start a new calculation for that result?

[Adapton](https://matthewhammer.org/adapton/) distinguishes what observers demand from what an incremental computation can reuse. [Build Systems à la Carte](https://simon.peytonjones.org/assets/pdfs/build-systems-original.pdf) distinguishes scheduling dependencies from deciding what needs to be rebuilt. Here, rechecking an identical value can change the evidence digest. Children cannot skip retesting merely because the value stayed the same.

## Development comparison

Use the three existing [two-edit graphs](../repair/README.md), with 20 entries per ledger, the original scalar checker and the same two independent calculations. Neither case selection nor parameter choice is blind. Take two prespecified requests per field. Use the first node with an earlier prerequisite and the last node. Consider two interventions.

* Reformat all observation files without changing their contents as JSON. Recompute every registered claim needed for the requested result. This checks invalidation even when all numbers stay the same.
* Apply both actual corrections. Never present an obsolete claim as current. Recompute necessary replacements when the old certificate fails, including descendants of a rejected parent.

In each case compare an ordinary full selective recheck, a selective recheck restricted to the requested claim and its predecessors, and rebuilding the same answer in a new ledger with the same supplied data. Keep the entire original investigation intact. Each arm should deliver the target and every prerequisite as an independent, current statement with the correct links. The request ends there. After measuring the targeted route, check the rest of that ledger separately. Count deferred cost explicitly. Retain every failure and its measured cost, including any with an incomplete answer.

Count verifier invocations, elapsed seconds, driver and child CPU seconds, commands, proposal and returned bytes, and the storage occupied by the ledger. Use two blocks in reversed order, with field and method order varied. Retain each completed panel immediately. Check the before and after state, validate against a separate graph walk and the sealed numerical answers, and test contradictory, withdrawn, missing and unrelated premises. The first use of a view must not rely on the solver's earlier working memory. Report paired gains and losses. Treat the two repeated measurements and the two requests from the same field as correlated.

Keep the option if every returned claim and link matches the required subgraph, no unrelated verifier is invoked during the focused operation, none of the later source comparisons is lost, and the targeted route saves at least 25% in total checks and bytes over full retesting for these requests. This is a comparison of scheduled work for a known objective, distinct from a general discovery or model-quality claim.
