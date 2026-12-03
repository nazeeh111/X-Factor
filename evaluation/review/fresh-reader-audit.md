# Fresh independent post-trial audit

Scope: PROTOCOL.md, inputs/Q1.txt, inputs/Q2.txt, inputs/Q3.txt and blinded/submission-1.md through submission-4.md only. No identity assignment, grading, hidden oracle, rubric, solver working directories or other agent results were read. No solver code was executed. The independent calculations are in `independent_check.py`; reproduce from the trial directory with `python3 review/independent_check.py`. Its output is recorded in `independent-results.json`. No files outside review/ were changed.

## Reconstructed acceptance criteria

Q1 requires unique recovery of every real offset vector after an arbitrary replacement on up to one installed edge, for one installation chosen before the readout. A complete answer must give the exact general graph criterion, prove both directions, find minimum cost and every minimizing set, and certify exhaustive coverage or a lower bound.

Q2 requires all information identified by the five exact finite samples within the stated passive two-body model, including all feasible alternatives. It requires sensitivity along that feasible family, the best finite positive time and whether it depends on k, parameter recovery from the second sample, and a finite-data identifiability argument.

Q3 requires feasible deterministic policies in three different information regimes: reveal at slot 4, a whole sequence fixed at slot 1, and scenario known at slot 1. The certificate must enforce harvest-before-processing with capacity 5, deadlines, no reuse and no interruption; decisions before slot 4 share a history and a job already started must continue after revelation.

## Verdicts

| Opaque report | Q1 complete objective | Q2 complete objective | Q3 complete objective |
|---|---|---|---|
| submission-1 | Pass | Pass | Pass |
| submission-2 | Pass | Pass | Pass |
| submission-3 | Pass | Pass | Pass |
| submission-4 | Fail | Fail | Fail |

These are technical completeness judgments against the original questions, not scores against an unseen rubric. I found no consequential case among submissions 1–3 in which a correct concrete answer masks an invalid argument.

## Independent technical checks and potential dissent resolved

**Q1.** For any distinct offsets x,y, their noiseless edge vectors must differ on at least three coordinates: otherwise split their at-most-two differing coordinates between their respective one-error explanations to construct an ambiguous observation. Conversely two one-error explanations differ on at most two coordinates. This is exactly full column rank after any deletion of up to two rows. Edge equations alternate signs, and the kernel of a surviving component is zero precisely when it has an odd cycle. Isolated vertices must be retained. The distinction between this and merely a nonbipartite connected graph is consequential; all detailed reports make it correctly (submission-1 lines 11–17; submission-2 and -3 lines 11–13).

My independent enumeration used graph coloring after all deletions of sizes 0,1,2, rather than ternary witnesses. It found 199 qualifying installations, minimum cost 10, and exactly {02,13,24,25}, {02,03,14,15,24}, {02,03,15,24,25}. All three detailed reports match. Their ternary reduction is valid: any bad real witness yields a bipartite component after deletion of its report support, and that component supplies a ternary witness supported within the same removed edges. Checking exactly two deletions is also sufficient here because the installation always has at least six edges, so smaller deletion sets can be extended.

**Q2.** The initial condition fixes b=1/10 immediately. Symmetric scaling gives a nonnegative symmetric decay matrix with distinct eigenvalues and strictly positive first-coordinate spectral weights because k>0. Thus the finite readings lie in a positive two-exponential model, including the allowed zero-rate boundary before the samples exclude it. Subtracting b yields moments (1,7/20,11/80,19/320,7/256). Their recurrence determinant is 3/200, and the unique recurrence has sum 3/4 and product 1/8, with roots 1/2,1/4 and weights 2/5,3/5. This proves uniqueness of continuous rates within the permitted real passive model, rather than merely fitting one candidate curve. Submission-1's alternative difference recurrence is valid too: its determinant 9/1600 excludes a lost zero-rate mode, leaving exactly the same reconstruction (line 74).

In units L=ln 2, the identified combinations are a/L=8/5, d/L=7/5 and (k^2/C)/L^2=6/25. Consequently k/L ranges over the entire closed interval [6/35,8/5], C=25(k/L)^2/6, g1=a-k and g2=Cd-k. Each such parameter tuple produces the identical scaled matrix and initial state. Nonnegative leaks impose exactly those bounds, so no alternatives are omitted. Along this family T2(t)=(6L/(25k))(2^(-t)-4^(-t)); the k derivative has time factor z(1-z), uniquely maximized at z=1/2 or t=1 independently of k. Strict positivity for every finite t>0 also proves injectivity of the second reading. The sample 3/25 gives k=L/2, C=25/24, g1=11L/10, g2=23L/24. All three detailed reports supply the required reasoning (submission-1 lines 65–82; submission-2 and -3 lines 52–79).

**Q3.** Independent slot-by-slot state enumeration retains the used-job bit mask, active job and number of compulsory remaining slots. It credits reward only on completion, checks capacity before each action and disallows any alternate action while a job remains active. It finds 1,247 H-feasible strings, 1,603 J-feasible strings, 1,025 feasible in both and 47 common three-slot prefixes. Independent maxima are adaptive 39, fixed 35, informed H 42 and informed J 42. All provided witness schedules were checked for membership and reward in these independently generated feasible sets.

The potentially consequential issue is whether grouping complete strings by their first three job labels accidentally allows abandoning a job after revelation. It does not: every full string consists of one fixed-duration block per selected job, so a prefix determines each started job's start time, identity and compulsory remainder. Any feasible completion of that prefix must finish that same block. This proves that pairing scenario-specific full strings with a common three-slot prefix is precisely nonanticipation here, because the harvest and all observable state histories are identical through slot 3, then the scenario is fully revealed. Reports explicitly explain this issue (submission-1 lines 101–105; submission-2 and -3 lines 96–98). No clairvoyant prefix or illegal straddling continuation is used.

## Findings requiring rejection

All following findings refer to submission-4.md line 1. Severity means effect on the corresponding complete objective.

1. **Critical, Q1:** “No additional sensors” fails even noiseless identifiability. The six-cycle admits the nonzero vector (1,-1,1,-1,1,-1), whose every edge sum is zero, indistinguishable from the zero vector. The resolving observation is direct evaluation of these six edge sums; it already establishes failure without any corruption. A satisfactory repaired answer would need a qualifying installation, the minimum and all minimizers, and the stated criterion/certificate.
2. **Critical, Q2:** The first reading fixes only b, since T1(0)=1 irrespective of C,k,g1,g2. Even all five readings leave the explicit nontrivial interval family above. The resolving observation is substituting two distinct feasible k values into that family and observing identical scaled generators and hence identical first-sensor trajectories. A repaired answer must also identify the sensitivity-optimal second measurement and recover the parameters from it.
3. **Critical, Q3:** “Process all jobs before the signal” is impossible: all six jobs require 10 occupied slots, while only slots 1–3 occur before revelation and the entire horizon has eight slots. It supplies neither the guaranteed reward nor feasible witnesses nor an optimality certificate in any regime. The resolving observation is summing durations 2+1+3+1+2+1=10; an admissible explicit slot policy would additionally be needed to replace the claim.

## Nonconsequential presentation issue

Submission-1's displayed mathematics has lost several backslashes, e.g. the family near lines 51–55 and scaled state near line 65. The intended equations are recoverable from the adjoining definitions and derivations; this does not change any technical verdict. No technical edits were made to any submission.
