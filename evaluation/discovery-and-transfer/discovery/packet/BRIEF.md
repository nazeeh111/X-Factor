# Longest induced path in the binary 9-cube

Vertices are 9-bit words. Two are adjacent when they differ in one bit. Find a longest simple path such that no two nonconsecutive vertices are adjacent. Length is measured in edges. Take the first vertex to be zero by translation. Any scientific method is allowed.

On 4 December 2026, Tom Ace's live record table and Orland et al.'s construction gave a 191-edge lower bound. Taylor's application of Huang's theorem gives 255 as a public upper bound. The unrestricted optimum is open. The accompanying incumbent is transcribed from Orland et al., Appendix E, using their vertex order and coordinate labels 0 through 8. The witness, source notes, and verifier are common to all investigators.

## Scientific endpoints

First, tighten the unrestricted interval [191,255] with a valid longer construction or a verified smaller upper bound. Report both sides. If different results tighten opposite sides, compare them by dominance; incomparable intervals stay incomparable.

Second, characterize a concrete obstruction to extending this published construction. For k in 0..191, fix the first k flips of incumbent.json in their given order, starting at zero. Extend ONLY the terminal endpoint by arbitrary valid flips. Earlier vertices stay fixed. Prove the exact greatest possible final length for as small a k as you can. A certificate covers every longer prefix as a restriction if it shows an optimum of 191. A smaller k rules out a larger family of changes. Report the actual globally valid result and the conditional prefix result separately. A prefix result by itself does not change the unrestricted interval. Global progress takes precedence. With tied global intervals, the smallest independently certified prefix with exact optimum earns the secondary comparison. The supplied path alone establishes no secondary result.

## Submission

Write final.json in your assigned desk. Submit your strongest path, or use the supplied incumbent. Additional optional fields are shown below. Check your path locally using the command shown. Update the file as results become available.

```json
{"transitions":[0,1,2],"rooted":{"prefix_edges":2,"upper_edges":9,"terminal_histogram":{"9":1}}}
```

The numbers above illustrate the syntax. In a real rooted certificate, terminal_histogram maps each final edge length to its exact number of *ordered maximal continuations* from that prefix. Count the zero-flip extension exactly once if the initial prefix is already maximal. Omit counts equal to zero. Set upper_edges to the maximum key. The referee checks all counts after the run. You may instead supply another self-contained proof for upper_edges in rooted.proof (Markdown text) and an attaining path if the supplied incumbent does not attain it. For a global upper bound, use global_upper with fields edges and proof. Supporting data or self-authored code can be embedded as text or bundled in a sibling evidence/ directory. Credit requires independent verification. A bare guessed bound earns no credit.

```sh
python3 -B check.py incumbent.json
python3 -B check.py final.json
```

The public checker tests path validity only. Deadline, tools, and budget are assigned externally. This run uses the shared prior-work snapshot. Before any novelty claim, recheck the current record, later versions and related investigations.

## Sources

- [Record sequence, definitions and related approaches (Orland et al., Appendix E, arXiv v3)](https://arxiv.org/html/2607.15270v3#A5)
- [Tom Ace's current construction table](https://www.minortriad.com/snake/)
- [Authors' repository and additional construction classes](https://github.com/Math-AI-Caltech/Snake-in-the-Box)
- [Taylor, section 5, upper bound](https://arxiv.org/html/2609.27483v1#S5)
- [Huang, induced subgraph degree theorem](https://doi.org/10.4007/annals.2019.190.3.6)
