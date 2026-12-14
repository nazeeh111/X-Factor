# Can a model inspect the right evidence within a reading budget?

The automatic reader mixed up similar experiments on [new questions](../continuation/README.md). We added an optional listing and a way to open specific results. This test asks whether the needed records are visible to someone using that listing. It stops before a researcher picks the right ones or solves a problem.

```sh
./research --recall RUN --browse "green light, comb mask, noon"
./research --recall RUN --pick REF
```

The earlier red-light result still ranks first for the [green comb question](../continuation/cases/catalogue.json). Now the green reading appears on the first page. Inspecting its conditions matters. A returned record is always a historical lead. Choosing one checks the evidence again and fails if its reference is no longer current. Neither command writes an index or calls a model.

## Measured benefits and losses

These 336 questions were exposed before choosing the algorithm. There are 265 positive requests with 404 target records, plus 71 requests without a valid source. The [full results](coverage.md) cover each case, component comparison and reading budget.

* **In actual project order**, automatic suggestions contained all targets on 193 positives. The first three results of an explicit search contained them on 198. The changes by bank were 39 to 33, 54 to 54, 71 to 63 and 29 to 48. The three-result trade was poor in two banks. With all eight on the first page, coverage reached **248/265**. This is one reason to leave the extra view on demand. One page per question cost 1,041,583 bytes and 87.597 child CPU seconds, including interpreter startup. The default reader used 447,495 normalized bytes in the [development](../selection/results.md) and [transfer](../continuation/results.md) comparisons.
* **Under a common 512-token evidence limit**, a new document order and its reverse gave 221 and 223 complete sets for the listing. SoMem's offline lexical index reached 208 in both orders. AutoMEM and DCI-Lite in their offline fallback paths reached 192 and 184. The methods drew on the same eligible records. No ranking returned an empty page for any of the 71 negative examples. A blind decision to use the results would be unsafe.
* On the hardest bank, the first 512 tokens of SoMem covered **63/90** in the first order against **60/90** here. Title-only matching and merely counting shared words were weaker overall. Dropping adjacent pairs lost seven and eleven complete sets across the two orders at 512 tokens. At 1,024 tokens the simpler alternatives sometimes equalled or surpassed the chosen ordering. Most records fit by then.
* **Cost of direct access.** Two builds reconstructed the same 240 shared records across 11 pages. Each resolved all 240 in 81 calls without changing the histories, including negative findings, corrections and withdrawals. The first build predates ranked search. It used 159.633 child CPU seconds for setup, 3.062 to list and 22.331 to resolve. The new build used 149.870, 2.794 and 20.560 respectively. Listing all the records once used 70,481 bytes. Opening them all used another 149,068. The [first timing](observations/initial-costs.json) and [new builds](observations/) are separate. The first scratch attempt to set up a persistent test project failed renaming a directory before a query. A separate disposable version initialized only the reader it needed. Its 96 results matched before the four-bank experiment.

## What the comparison isolates

[Fixture creation](fixture.py) writes each actual series, amends its inputs and runs the checker. Each displayed entry must resolve to the right shared, current verdict, condition, diagnostic and locator before replacing the opaque reference with the known attempt ID. Costs use the real CLI output, with the project root normalized. Search uses only the objective and the latest return note joined by a space. The first page must match the standalone ordering.

For a ranking comparison use the same checked statements, conditions, status, reassessment indicator and investigation title for every method. Use up to 24 candidates. The listing scores two points per distinct matching term in the finding, one per additional term in the title and one per matching adjacent pair. We also tried title matching, uniform weights, removing pair evidence, inverse frequency, length penalties and extra note weights during development. All design choices saw the exposed examples. Only the named, replayable variants enter the tables.

Each document order uses the same shuffled keys for all methods. Render the selected records as complete JSON lines with a fixed-width neutral reference and title. Charge the [o200k_base](https://github.com/openai/tiktoken/blob/main/tiktoken_ext/openai_public.py) length of each line, including its newline. Stop at the first line that would overspend. This is the evidence payload only. The [line digests and lengths](observations/tokens.json) were measured with tiktoken 0.14.0 and the published vocabulary digest. Billing, reasoning tokens, other host instructions and human review are outside this calculation. No model was called for retrieval. The two document orders are a sensitivity test on the same questions.

The [AutoMEM article](https://aclanthology.org/2026.aacl-long.211/) motivates comparing indexed access and direct search. [SoMem](https://arxiv.org/abs/2611.11929) lets a reader use the original evidence behind an organized memory. This experiment gives all methods the same checked statements upfront. It exercises the actual [DCI-Lite and AutoMEM modules](https://github.com/CurryTang/memory-camera-ready/tree/6829a49f628e5c12398dd364dddf4f6f2877cc6b/agentmem/methods), with graph search off and no controller endpoint. Their automatic fallback lists were identical for all 672 queries. The [SoMem BM25 module](https://github.com/Qi202/SoMem/blob/8846a91616e55c382e91c2887ab402b4cfd5c6f6/code/src/retrieval/bm25.py) uses its native source-turn format with reranking on and off, without a persistent file index. Only this component and its immediate dependencies are imported. This leaves out their model-based planning, document writing and semantic retrieval. The results cannot rank complete systems.

The local scorer times start with parsed records. Upstream search times include the implementations' own corpus search, preparation of output text where applicable and extraction of ordered references. Their setup times exclude loading Python, Git extraction and dependency imports. Use the live CLI timings for actual project access. Clock variation on this shared machine was substantial.

## Replay

Use a full project checkout with Python 3.10 or later on POSIX. Run from this directory. Choose new output paths. The first command uses only the standard library. The second exercises the actual CLI. The last command remeasures local ordering with the records loaded.

On macOS, start the fixture with Python 3.13 or newer because the frozen historical writer calls [os.waitid](https://docs.python.org/3/library/os.html#os.waitid). Use `--reader-python /path/to/python3.11` on the fixture command to test an older live reader. The current engine also works on earlier macOS interpreters through [kqueue](https://docs.python.org/3.11/library/select.html#kqueue-objects).

```sh
python3 -IBS exposure.py --check
python3 -IBS fixture.py /tmp/xf-histories
python3 -IBS exposure.py --check --repeat /tmp/xf-histories
python3 -IBS local.py /tmp/xf-local.jsonl
```

To reproduce the upstream measurements, use Python 3.13 with NumPy (tested with 2.5.2) and local Git repositories containing the [pinned revisions](upstream.py). A bare repository is sufficient. The driver extracts and verifies [eleven file hashes](external.sha256) before import. It uses no network service. Review third-party code before running it. The optional token check needs tiktoken and local access to its vocabulary.

```sh
git clone --bare https://github.com/CurryTang/memory-camera-ready.git /tmp/xf-mem
git clone --bare https://github.com/Qi202/SoMem.git /tmp/xf-somem
git clone --bare https://github.com/dorianbrown/rank_bm25.git /tmp/xf-rank
VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3.13 -B upstream.py /tmp/xf-ext.jsonl \
  --auto /tmp/xf-mem --somem /tmp/xf-somem --rank /tmp/xf-rank
python3 -IBS exposure.py --check --upstream /tmp/xf-ext.jsonl
python3 -B exposure.py --retokenize --check
```
