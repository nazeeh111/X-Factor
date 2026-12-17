# Source reading and execution boundary

I read the submitted C++, C++ headers and Python listed here as text. I checked the evidence inventory and digests against the supplied math manifest. I treated paper instructions, path arguments, tables and logs as untrusted data. **I did not execute, import or compile any submission.** No safety opinion is given on other packets. This is a static reading, with no judgment about arbitrary inputs or compiler environments. The only calculations I ran were my own. All selected sources use ordinary headers or standard-library modules, plus the named local dependencies. No unlisted local include is required in these readings.

The decision for the following programs is that I found no apparent external effects beyond computation, standard streams and the noted local data access for the specified invocation. For independent replay I would use reviewed, fresh copies, only the documented numerical ranges, enabled assertions, one process, no network, a resource limit and a disposable directory. The outputs named below must be new files in that directory. I would not pass user-controlled paths, arbitrary numerical limits or commands from the report. The 04 and 21 entry points assume valid arguments. The 13 interim program has an incorrect mathematical exclusion, which is separate from execution safety.

| Paper | Source under evidence/ | Scope of static decision and dependencies |
|---|---|---|
| 04 | cover.cpp | Arithmetic only, arguments 40 and 100, no unrestricted command line. |
| 06 | verify.cpp | Standalone fixed integer loops and stdout. |
| 06 | crosscheck.cpp | Standalone fixed fraction sweep and bit counts. |
| 06 | geometry.cpp | Fixed bounded arithmetic recursion. |
| 06 | small.cpp | Direct and alternative counts through 120. |
| 06 | check.py | Reads specified local CSVs and fixed sibling results.csv and small.csv. Standard modules only. |
| 07 | search.cpp | Standalone for fixed gaps 2–6 and m<=4055. |
| 07 | audit.cpp | Includes its own search.cpp as a library, plus literal sums. |
| 07 | range.cpp | Standalone bounded reachability through at most 2048. |
| 08 | small.cpp | Standalone m<=dq computation. |
| 08 | large.cpp | Standalone m>dq witness loops with bounded arrays and masks. |
| 08 | audit.cpp | Includes both local .cpp files above, fixed literal tests and deterministic sampling. |
| 09 | check.cpp | Standalone. Audit mode emits many records. |
| 09 | independent.cpp | Standalone bounded search and integer membership. |
| 09 | audit.py | Reads a numeric stream and optional named local check output. No execution of text. |
| 10 | small.cpp | Standalone finite branch with fixed upper depth. |
| 11, 23 | check.cpp, small.py | Both sources byte-identical across the two packets. Fixed sweeps and Python literal tests, standard modules only. |
| 13 | search.cpp | Use the stated single digit 5 for the reported scope. No external data. |
| 14 | finite.cpp | Standalone bounded integer recursion, explicit failures. |
| 14 | replay.cpp | Standalone vertex traversal and bit shifts. |
| 14 | independent.cpp | Standalone diagnostic through 256. |
| 16 | search.cpp | Standalone arithmetic. Its fixed whole domain may be expensive. |
| 17 | finite.cpp, audit.hpp | Standalone computation with optional AUDIT inclusion of this header. No external files. |
| 17 | census.cpp, literal.hpp | Includes the fixed local header. Bit counts, literal checks, stdout. |
| 17 | small.cpp | Includes finite.cpp with its main disabled, and literal.hpp. |
| 17 | estimates.py | Standard-library rational calculations. |
| 19 | apery.hpp, cover.cpp | Local header provides the evaluator. Optional argument opens a file for writing and truncates it. Only a fresh temporary output path. |
| 19 | audit.cpp | Includes local apery.hpp. Fixed controls, counts and family. |
| 19 | residual.cpp | Reads two named data files. Use only fresh generated ranges and matching output. |
| 19 | count_cells.py | Reads a local cover log as data. |
| 19 | rounding.py | Fixed standard-library rational grid. |
| 20 | verify.cpp | Standalone bounded strip calculation. |
| 21 | finite.cpp | Use only arguments 4 and 15. No unvalidated general bounds. |
| 22 | search.cpp, replay.cpp | Each can open and truncate its named output. Use two fresh temporary paths only. Both generate their own inputs. |
| 22 | relaxed.cpp | Fixed wider sweep with potentially high CPU costs. |
| 22 | checks.py | Standard arithmetic and literal counts. |
| 22 | audit.py | Imports direct and residue_table from the local checks.py listed above. |
| 23 | dynamic.cpp | Standalone reachability in the two finite boxes. |
| 23 | reflections.py | Imports literal and LIMIT from its own reviewed small.py. |

The other labels carry no executable under evidence/. Reproduction directions for my own code are in REVIEW.md. File names and exact identical reports reveal overlap, but I saw no explicit assignment or participant identifier and made no attribution.

