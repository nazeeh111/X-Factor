# How many separate checks does a research result need?

This is development on the three published [two-input corrections](../repair/README.md). Every answer is already known. The question is whether the way we divide work into certificates changes the cost of maintaining equally precise evidence. It is a systems comparison on fixed calculations, with no model calls and no claim about new discoveries.

Use the [same engine](https://github.com/nazeeh111/X-Factor/tree/10d650369244c536b0d2ce24692a253d7f1af6bc), original proposers, separately authored checkers, inputs, units and dependency graphs. Preserve the complete state of the original investigation. Each original calculation and each corrected result must recover all 20 exact statements, answering each question once, with the correct prerequisites. An answer can depend on earlier checked statements. The trusted checker must recompute the contents of each certificate and match the wording, units, input group and the exact required premises. It must not read either ground-truth file. Require negative controls before timing.

## Interventions

* **One** registers the entire investigation as one certificate.
* **Each** registers one certificate per quantity.
* **Inputs** uses one certificate per distinct set of observations on which a quantity depends, including through earlier quantities.

Use a fresh solver context after the simultaneous edit. For each layout try two routes. **Reuse** asks for current statements before retesting, selectively retests existing claims and computes the missing ones. **Fresh** starts a separate run on the new files. Count the diagnostic read on the reuse route. Both routes must finish with two identical readings of the current claims. Keep a comparison with computing all quantities directly by both algorithms without issuing any persistent receipts.

Use the public CLI parser in a single process with the actual checker in a fresh child for every certificate. Reconstruct each subsequent request from the previous request using the released changes format where available. Charge the actual reply bytes and submitted files and count returned tokens with o200k_base when available. Record CPU of the driver and children, elapsed time and size of the persistent files. Include all attempts in the ledger, all repeat jobs and failures. Count the correction separately from initial setup. Treat timing failures or incomplete results as failures. Archive each outcome immediately. Do not replace a failure with a successful retry. Durations on a shared Mac include contention. They cannot estimate user effort, inference time, billing or multi-host throughput.

## Decision and checks

Run three blocks with rotating field order and rotating layout order. Within each field rotate the order of the two correction routes. Record the same 54 assignments in advance, including cold starts. Report saved work, unavailable findings, checks, bytes and both clocks by field, with paired comparisons and all losses. Compare the totals per complete result and describe the spread. These observations share three graphs. Avoid population-level conclusions.

Before retesting, require that every quantity justified by unchanged observations survives in the Inputs and Each layouts, and that no changed observation is overlooked. Use an independent graph walk from the altered groups to check the set of affected statements. Also check the behavior when one input is missing and when a certificate is wrong in one place. Require zero accepted errors. Quantify unrelated work that can be held back inside the same certificate.

Keep the Inputs example for calculations with shared withdrawal conditions only if it has no loss of exact final answers, no loss of unaffected quantities at the first read, at least 25% fewer verifier calls on corrections than Each with reuse, lower total correction CPU and fewer returned bytes. Keep the simplest successful alternative visible even when it loses precision during an edit. A favorable result here merits independent testing on unseen cases. It does not warrant changing the default behavior or combining claims without the researcher's judgment.
