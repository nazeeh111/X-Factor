# Write a research paper

Ask for the document you want in your own words. Give a venue, template, language or format if one matters. A research letter, journal article and technical report can use the same checked finding. The authoring model writes to the latest brief. For a LaTeX deliverable, it can also compile the PDF and package the editable sources.

## From the result to the manuscript

Start with the strongest statement the evidence supports. State the setting, assumptions and result in the abstract. Give the proof or experimental method in enough detail to reproduce it. For an open problem, identify precisely what remains open. Credit prior results at the point where the argument uses them.

If the conclusion turns on how the evidence is interpreted, ask a fresh reader to reconstruct the supported claim before sharing the draft. Then give them the draft and the underlying evidence. Ask them to check the hardest inference, trace reported numbers and figures to completed computations, and verify that each consequential citation supports the statement attached to it. Resolve discrepancies in the source and read the rendered pages. [Checked manuscript handoff](passes.md#manuscript-handoff) · [Fresh review](passes.md#handoff-for-a-fresh-review)

## Package a LaTeX manuscript

From the Project Z checkout, point the builder at the main file and choose a new output directory.

```sh
python3 integrations/paper.py paper/main.tex --out delivery
```

The builder collects named local inputs, figures, bibliography files and styles, then checks which files the build used. A file mentioned only in a dormant TeX branch is omitted from the archive. The delivered PDF is compiled from the archived sources. Use `--include FILE` for a dynamically named dependency or a supplementary file you want to distribute, relative to the main file's directory. A local TeX installation needs the packages the article uses. For an arXiv target, choose an engine and font set available on its servers. [arXiv TeX environment](https://info.arxiv.org/help/faq/texlive.html#supported-tex-processors)

Open `delivery/paper.pdf` to review the typeset article. Inspect the contents of `delivery/source.zip` before sharing. Each retained source file includes its original comments and dormant text. arXiv can process the bibliography from its source or use a compatible prebuilt `.bbl` matching the main file's basename. [arXiv source preparation](https://info.arxiv.org/help/submit_tex.html)

The authors supply the byline and any venue-specific statements, choose the submission metadata and license, and inspect arXiv’s own generated PDF before submission. [Author policies](https://info.arxiv.org/help/moderation/index.html) · [Submission agreement](https://info.arxiv.org/help/policies/submission_agreement.html)
