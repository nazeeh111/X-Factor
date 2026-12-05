"""Evaluate one restricted numeric SQL observation in a fresh POSIX process."""

import hashlib
import itertools
import json
import signal
import sys

HEAP_BYTES = 8 * 1024 * 1024
SQL_BYTES = 8192
PARAMETERS = 16
WALL_SECONDS = 2
PROGRESS_INTERVAL = 100
PROGRESS_CALLS = 1000
FUNCTIONS = {"abs", "count", "min", "max", "sum"}
FALLBACK = "Read the source as data and recompute with a trusted checker."


class Unavailable(Exception):
    pass


def prepare(db, sqlite):
    for setting, value in (("DEFENSIVE", True), ("TRUSTED_SCHEMA", False),
                           ("ENABLE_LOAD_EXTENSION", False)):
        key = getattr(sqlite, "SQLITE_DBCONFIG_" + setting)
        db.setconfig(key, value)
        if db.getconfig(key) != value:
            raise Unavailable()
    db.execute("PRAGMA temp_store=MEMORY")
    db.execute("PRAGMA query_only=ON")
    if (db.execute("PRAGMA temp_store").fetchone() != (2,)
            or ("TEMP_STORE=0",) in db.execute("PRAGMA compile_options")
            or db.execute("PRAGMA query_only").fetchone() != (1,)
            or db.execute(f"PRAGMA hard_heap_limit={HEAP_BYTES}").fetchone() != (HEAP_BYTES,)):
        raise Unavailable()
    # SQLite documents builds with disabled heap accounting. Check enforcement
    # on this runtime before giving any source-supplied SQL to the compiler.
    try:
        db.execute("SELECT zeroblob(?)", (HEAP_BYTES + 1,)).fetchone()
    except MemoryError:
        pass
    else:
        raise Unavailable()
    for name, maximum in (("LENGTH", 65536), ("SQL_LENGTH", SQL_BYTES), ("COLUMN", 32),
                          ("EXPR_DEPTH", 16), ("COMPOUND_SELECT", 8), ("VDBE_OP", 8192),
                          ("FUNCTION_ARG", 8), ("ATTACHED", 0), ("VARIABLE_NUMBER", PARAMETERS),
                          ("WORKER_THREADS", 0)):
        key = getattr(sqlite, "SQLITE_LIMIT_" + name)
        db.setlimit(key, maximum)
        actual = db.getlimit(key)
        if not 0 <= actual <= maximum or (name == "EXPR_DEPTH" and actual == 0):
            raise Unavailable()

    def authorize(action, item, function, database, origin):
        if action in (sqlite.SQLITE_SELECT, sqlite.SQLITE_RECURSIVE):
            return sqlite.SQLITE_OK
        if action == sqlite.SQLITE_FUNCTION and function in FUNCTIONS:
            return sqlite.SQLITE_OK
        return sqlite.SQLITE_DENY

    db.set_authorizer(authorize)
    callbacks = itertools.count(1)
    db.set_progress_handler(lambda: next(callbacks) >= PROGRESS_CALLS, PROGRESS_INTERVAL)


def read_query():
    # The framework also sends the objective. Only the SQL and bound integers
    # enter SQLite, regardless of the contents of that surrounding packet.
    packet_limit = 1024 * 1024
    raw = sys.stdin.buffer.read(packet_limit + 1)
    if len(raw) > packet_limit:
        raise ValueError("The input packet exceeds 1 MiB.")
    try:
        packet = json.loads(raw)
    except (ValueError, RecursionError):
        raise ValueError("Expected a JSON capability packet.") from None
    query = packet.get("input") if isinstance(packet, dict) else None
    if not isinstance(query, dict) or set(query) != {"sql", "parameters"}:
        raise ValueError("input requires sql and parameters.")
    sql, parameters = query["sql"], query["parameters"]
    if not isinstance(sql, str) or not 0 < len(sql.encode("utf-8")) <= SQL_BYTES:
        raise ValueError(f"Supply a SQL statement of at most {SQL_BYTES} UTF-8 bytes.")
    if (not isinstance(parameters, list) or len(parameters) > PARAMETERS
            or any(type(x) is not int or not -(2**63) <= x < 2**63 for x in parameters)):
        raise ValueError(f"Supply up to {PARAMETERS} signed 64-bit integer parameters.")
    return sql, parameters


def evaluate(sql, parameters):
    try:
        import sqlite3
    except ImportError as exc:
        raise Unavailable() from exc
    try:
        db = sqlite3.connect(":memory:", cached_statements=0)
        prepare(db, sqlite3)
    except (AttributeError, MemoryError, sqlite3.Error, ValueError) as exc:
        raise Unavailable() from exc
    try:
        cursor = db.execute(sql, parameters)
        if cursor.description and len(cursor.description) == 1:
            row = cursor.fetchone()
            if row and type(row[0]) is int and cursor.fetchone() is None:
                return {
                    "integer": row[0], "sqlite_version": sqlite3.sqlite_version,
                    "sql_sha256": hashlib.sha256(sql.encode("utf-8")).hexdigest(),
                    "parameters": parameters,
                    "limits": {"sqlite_heap_bytes": HEAP_BYTES, "wall_seconds": WALL_SECONDS,
                               "sql_bytes": SQL_BYTES, "max_parameters": PARAMETERS,
                               "approximate_vm_steps": PROGRESS_CALLS * PROGRESS_INTERVAL},
                }
        raise ValueError("The query must return exactly one integer cell.")
    except sqlite3.Error as exc:
        code = getattr(exc, "sqlite_errorname", None)
        if code == "SQLITE_INTERRUPT":
            raise ValueError("SQLite interrupted the query at its VM work limit.") from None
        if code == "SQLITE_AUTH":
            raise ValueError("The query requested a prohibited SQL capability.") from None
        raise ValueError("SQLite rejected the query, its bindings or its resource requirements.") from None
    finally:
        db.close()


def main():
    try:
        if not (sys.flags.isolated and sys.flags.no_site and hasattr(signal, "setitimer")):
            raise Unavailable()
        # The kernel deadline also covers preparation and a blocked input pipe.
        # The host can stop this process directly. It creates no subprocesses.
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGALRM})
        signal.setitimer(signal.ITIMER_REAL, WALL_SECONDS)
        result = evaluate(*read_query())
    except (Unavailable, AttributeError, OSError):
        result = {"research_failure": "Numeric SQL requires POSIX, Python -I -S and working SQLite controls. " + FALLBACK}
    except MemoryError:
        result = {"research_failure": "The calculation exceeded the memory or program-size limit."}
    except ValueError as exc:
        result = {"research_failure": str(exc)}
    print(json.dumps(result))
    return int("research_failure" in result)


if __name__ == "__main__":
    sys.exit(main())
