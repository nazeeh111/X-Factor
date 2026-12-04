# Anonymous adjudication

The predeclared ordering first minimizes the unrestricted interval width, then the anchored width. Both final submissions earn (36, 0). They establish 587 <= G(29) <= 623 and an exact minimum span of 757 for the alternate-mark anchor. Neither supplies a stronger unrestricted endpoint. The anchored equality follows from a feasible 29-mark ruler of span 757 and absence of every anchored completion of span at most 756. Each submitted final witness has 406 distinct differences.

| Submission | First verified anchored upper | First sealed exact anchored result | Last scientific submission |
| --- | --- | --- | --- |
| Indigo | 757 at 26.679227 s | 119.283010 s | 268.688223 s |
| Silver | 1247 at 23.874842 s | 142.216026 s | 268.783462 s |

Silver's first 1247 witness is valid. The predeclared trivial 1171 upper bound is tighter, so its first graded interval uses 1171. Indigo's initial witness appends -172 to the 28-mark reference. Both final witnesses append 757 to that reference. Indigo submitted the eventual optimal interval 22.933016 seconds earlier. Times are checkpoint receipt times from the respective arm start. Per-author token and CPU consumption were unmeasured.

## Anchored exhaustion

The adjudicator's Python oracle was committed before either investigator saw the case. It aligns A in its recorded coordinates. For span B, any added mark must lie between max(A)-B and min(A)+B. Each individually legal addition becomes a vertex. All feasible extensions are cliques in the pairwise compatibility graph. An exact recursive search adds one vertex and checks all newly formed distances. A proper greedy coloring bounds the number of possible extensions within a branch. The search at B=756 exhausted this finite space. The boundary witness at 757 was validated directly. The frozen controls compare feasibility to direct combination enumeration for 726 small combinations of order, core, and cap, and reject a claim promoting an anchor-only result to unrestricted coverage.

The independent verifier's initial 756 run took approximately 24 seconds on this host. One C++17 solver in each submission uses a similar coloring bound with independently implemented distance checks. Indigo supplied another implementation that enumerates ordered subsets without graph coloring. Sources in the sealed submissions remain tied to their individual SHA-256 values. All three submitted C++ searches reproduced the reported node counts of 513,947, 500,153 and 19,628,963. The primary replay ran with standard-library Python 3.14.7 on the adjudicator machine. The optional overlap replay requires a C++17 compiler, uses one worker, and sets a four-minute subprocess allowance per invocation.

## Additional finite exclusions

Each statement here concerns hypothetical order-29 rulers of span at most 622. Alignments may use any integer translation and reflection of the reference.

- Indigo's third submission excludes overlap of 21 or more coordinates with the supplied 29-mark reference. It also excludes overlap of 22 or more with the supplied 28-mark reference. Both were first filed at 268.688223 seconds.
- Silver's third submission excludes overlap of 21 or more coordinates with the 29-mark reference at 228.274894 seconds. Its fourth excludes overlap of 20 or more at 268.783462 seconds. Silver's final report also gives a correct necessary-and-sufficient reduction of the span-587 case to a 28-mark optimum starting with a unit gap and admitting a mark at 587 after orientation. No uniqueness assumption about the supplied 28-mark optimum is needed.

The third checker in overlap.cpp was written after submission close. For each deletion count it enumerates possible retained subsets. For every integer outside the reference it precomputes the one-, two- and three-retained-mark obstructions to its insertion. A branch closes when fewer outside coordinates remain than the number of replacements needed. Surviving subsets use exact search over all admissible outside coordinates and check every new distance on insertion. The subtree counts sum to the binomial coefficient for each deletion class. Every ruler in the claimed overlap range has a corresponding retained subset under a fixed alignment. Reflection does not change existence because the full candidate can be reflected as well.

The adjudicator exhausted all classes through nine deletions from the 29-mark reference and through six from the 28-mark reference. The largest individual classes contain C(29,9)=10,015,005 and C(28,6)=376,740 retained subsets respectively, including subsets whose retained span already exceeds the cap. The overlap checker also matched direct enumeration on 126 tiny instances. These are additional scoped results. They do not change the frozen primary or secondary interval grade. Publication priority was not established.

## Grading visibility

The grader received the Indigo and Silver dossiers, the common data and the preregistered validator. The arm mapping was withheld through the decision. Wording and ancillary verifier interfaces are potential indirect arm cues. Exact numeric adjudication reproduced both final bounds and the supplementary exclusions. No unsupported endpoint or unrestricted resolution was accepted.
