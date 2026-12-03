# Normalized worked-guidance readback

## Learning recap

**Objective** — Factor 6 into primes; establish only this exact finite claim.  Keep quantifiers and this wording.

**Checkpoint** — 1 committed attempt. Run state: verified.

**Investigation so far**

- Attempt 1 (local evidence link) recorded verified — 6 = 2 × 3 with prime factors

**Current assessment** — verified. Exact multiplication gives 6; trial division establishes primality of 2 and 3.
Checkpoint record (local evidence link)

**Checker statement** — 6 = 2 × 3 with prime factors
Independent recheck (local evidence link)

checker.py (local evidence link) · SHA-256 `54d0a8a005c463c02ca2fcbded2ca25bf35986121b490a59879d11ed696529eb`

**Submitted certificate excerpt** — [2, 3]

**Intuition** — The certificate gives the checker concrete inputs. The checked statement sets the scope of the conclusion.

**Explain it yourself** — If you replace the first certificate entry 2 with 3 and leave the rest fixed, which relation in the recorded assessment must still hold?

**Next test** — Work out the changed input to that relation, then replay the checker on a separate candidate if you want to test your prediction.
Recorded research suggestion (unchecked) — Explain why the checker covers this finite claim.

**Worked guidance** — Use the exact assessment shown above to identify the relation. Change only the stated field and recompute it. The original result applies to the submitted certificate. The altered version needs its own check.
