# Running a source-supplied calculation

For a formula you can check directly, read the source as data and write the calculation from its specification. For example, a scale's total squared error in mg² is `sum((reading - reference) ** 2 for reading in readings)` when the readings and reference are exact integers in mg. This route works with the ordinary host and also gives an independent comparison for the source's implementation.

If the source supplies a small SQLite calculation that you want to reproduce, a trusted project configuration can register the optional `numeric_sql` capability. It evaluates one statement against an empty in-memory database and returns one integer. The capability accepts SQL and bound integers. Keep shell commands, Python programs, compiled binaries and downloaded database files as data unless the project supplies an authorized runtime for that format. [Example configuration](../evaluation/containment/config.json)

## Run the measurement

The fixture has two series of five scale readings against a 1,000 mg reference. The second series changes the final reading from 998 to 1,005 mg. The source calculation and the independent checker each receive the original readings. [Measurements](../evaluation/containment/scale.json) · [SQL](../evaluation/containment/scale.sql) · [Independent checker](../evaluation/containment/check_scale.py)

```sh
python3 -B -S -m unittest discover -s tests -p test_isolated_sql.py -v
```

The test submits both series through Project Z's configured tool. It observes **10 mg²** for the baseline and **31 mg²** for the shifted series. A submitted certificate that repeats 10 for the shifted series is rejected. The independent Python checker accepts the two correct integers against the registered readings. A successful SQL evaluation alone produces a tool observation.

To run a project calculation, copy the capability entry into your trusted configuration and set its script path relative to that configuration's working directory. Keep `-I -S` on the Python command. Supply the source statement in `sql` and its positional arguments in `parameters`. A native host can use the same adapter directly with JSON on stdin.

```json
{
  "input": {
    "sql": "WITH readings(mg) AS (VALUES (?2), (?3), (?4), (?5), (?6)) SELECT sum((mg - ?1) * (mg - ?1)) FROM readings",
    "parameters": [1000, 1001, 999, 1000, 1002, 998]
  }
}
```

Each successful observation includes the integer, SQLite version, SHA-256 of the exact UTF-8 statement, parameters and limits. Retain the original input and checker with the research evidence. SQLite can promote overflowing integer arithmetic to floating point during evaluation. An integer output by itself does not establish exact intermediate arithmetic.

## Execution limits

| Resource | Enforced limit |
| --- | --- |
| Input | 8,192 UTF-8 bytes of SQL, up to 16 signed 64-bit integer parameters and a 1 MiB envelope |
| SQL capabilities | Selects, common table expressions including recursion, and the functions `abs`, `count`, `min`, `max` and `sum`. The authorizer denies access to database tables, attachment, writes, settings changes and other functions. |
| Storage | One empty in-memory database, temporary storage in memory, extension loading disabled and no application-defined functions |
| SQLite resources | 8 MiB SQLite heap, 65,536 bytes per value, 8,192 compiled VM operations and additional query-shape limits. A fixed allocation control checks heap enforcement before each source statement. |
| Work and time | A progress callback interrupts at approximately 100,000 VM steps. A two-second POSIX timer terminates the worker even during a blocked read or compilation. The configured host timeout also applies. |
| Output | Exactly one integer cell. Failure provides no numeric observation. |

The evaluator uses the SQLite library in the trusted local Python installation. Python, the operating system and SQLite itself form the trust boundary. The heap limit covers SQLite allocations, while total process memory includes the interpreter and system libraries. SQL receives no host file, network, process or environment functions. The host retains its own grants. Python 3.12+ on POSIX with working SQLite controls is required for this optional path. Missing controls cause a closed failure. Use the independent calculation when the runtime is unavailable. [SQLite's security guidance](https://sqlite.org/security.html) · [Authorizer](https://sqlite.org/c3ref/set_authorizer.html) · [Heap-limit scope](https://sqlite.org/c3ref/hard_heap_limit64.html) · [Progress callback](https://sqlite.org/c3ref/progress_handler.html)

The adapter uses Python's standard library and the host's SQLite. SQLite dedicates its deliverable code to the public domain. The adapter has no install step, service or credentials. [SQLite copyright](https://sqlite.org/copyright.html)
