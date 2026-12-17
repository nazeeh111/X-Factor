# Nine-cube prefix test on Linux

This is a **partial checkpoint**. Check the exact state with `status`. Every committed interval is unit stride. No interrupted attempt or sampled pilot counts. Jobs are immutable half-open ranges. A case whose necessary opposite-layer bound reaches 110 still needs a labelled continuation check.

Use Python 3.10 or newer and a C++17 compiler with unsigned 128-bit integers on a little-endian machine. No dependencies or network are needed. The package includes all sources. The mathematical premises from earlier forest calculations are listed in [METHODS.md](METHODS.md). The source hashes and 37 catalogue digests are pinned. Set `CXX` to choose the compiler executable.

## See exactly what is covered

```sh
python3 -B -S resume.py status --json
python3 -B -S resume.py check --work proof
```

The first command checks the archive, per-job digests, terminals and disjoint plan. It lists the exact missing ranges. The second reruns the exact continuation test and a separate matching calculation on every archived residual, even with incomplete coverage. The work directory retains the exact inputs and outputs of each such check. The matching calculation is a necessary test. The binary search in complete.py gives the exact answer.

## Reconstruct and continue

```sh
python3 -B -S resume.py prepare --work proof
python3 -B -S resume.py controls --work proof
python3 -B -S resume.py run --work proof --limit 1
python3 -B -S resume.py run --work proof
python3 -B -S resume.py verify --work proof
```

Preparation regenerates the numerical inputs, checking every digest before marking the build ready. A locally available, already generated input directory can be supplied using `--inputs /path/to/inputs`. It is copied only after all digests agree. The optional `--extra` on controls runs a second enumeration of the two balanced families and a six-cube check. The regular controls include the independent traversal of all 6,182,936 input masks.

To continue after interruption, repeat the same run command. Only validated records in `proof/records` or in the archive count. Attempts are saved separately. An interrupted interval is repeated from its stated start. If preparation itself was interrupted, repeat prepare. Use `--fresh` on status, run, check and verify to ignore all packaged interval credit when reproducing the entire search.

## Divide remaining jobs without overlap

A fixed job index determines each zero-based shard. The index never changes when other work finishes. Prepare a separate work directory on each host. Each invocation runs its children sequentially.

```sh
python3 -B -S resume.py run --work proof --shard 0/2
python3 -B -S resume.py run --work other --shard 1/2
python3 -B -S resume.py verify --work proof --add other/records
```

For allocation by input, apply a repeatable `--file m56-48.bin` filter to status or run. For an exact range, use `--job` with the name from status. To incorporate a later snapshot or work done elsewhere, pass one or more `--add /path/to/records` arguments to status, run or verify. A job may appear twice only if the solver, interval and stable counters agree. Duplicate evidence counts once.

Verification checks all intervals, reruns the exact and set-based residual checks, and exits with status 3 if any input range remains uncovered. A nonzero execution, contradictory duplicate, missing residual or witness prevents a successful exclusion. The proof still relies on the earlier forest bounds and integrity of the finite programs and executions. An independent fresh run is stronger evidence than checking an archived receipt.
