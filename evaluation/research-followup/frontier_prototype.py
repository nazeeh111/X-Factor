"""Resume a finite exhaustive proof by keeping its checked work and pending subproblems."""

import contextlib
import json
import sqlite3


def encoded(value):
    return json.dumps(value, allow_nan=False, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def node(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2 or type(value[0]) is not int or value[0] < 0:
        raise ValueError("each node must be [nonnegative rank, JSON state]")
    return encoded(value)


def initialize(db, binding, root):
    db.execute(
        "CREATE TABLE IF NOT EXISTS scope (id INTEGER PRIMARY KEY CHECK (id=1), binding TEXT, root TEXT)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS nodes (id INTEGER PRIMARY KEY, state TEXT UNIQUE, kind TEXT, evidence TEXT)"
    )
    db.execute("CREATE INDEX IF NOT EXISTS pending ON nodes(id) WHERE kind IS NULL")
    db.execute("CREATE INDEX IF NOT EXISTS outcomes ON nodes(kind)")
    scope = (encoded(binding), node(root))
    row = db.execute("SELECT binding, root FROM scope WHERE id=1").fetchone()
    if row is None:
        db.execute("INSERT INTO scope VALUES(1,?,?)", scope)
        db.execute("INSERT INTO nodes(state) VALUES(?)", (scope[1],))
    elif row != scope:
        raise ValueError("checkpoint belongs to different inputs, adapter, or root")


def advance(db, expand):
    if db.execute("SELECT 1 FROM nodes WHERE kind='witness' LIMIT 1").fetchone():
        return False
    item = db.execute("SELECT id, state FROM nodes WHERE kind IS NULL ORDER BY id DESC LIMIT 1").fetchone()
    if item is None:
        return False
    number, raw = item
    rank, state = json.loads(raw)
    result = expand(state)
    if not isinstance(result, dict) or len(result) != 1:
        raise ValueError("expand must return one of split, closed, witness, or unknown")
    kind, evidence = next(iter(result.items()))
    if kind == "split":
        if not isinstance(evidence, (tuple, list)) or len(evidence) != 2:
            raise ValueError("a partition requires two exhaustive branches")
        children = [node(child) for child in evidence]
        if any(child[0] >= rank for child in evidence):
            raise ValueError("each child rank must be smaller than its parent's")
        for child in reversed(children):
            db.execute("INSERT OR IGNORE INTO nodes(state) VALUES(?)", (child,))
    elif kind not in ("closed", "witness", "unknown"):
        raise ValueError("unsupported node verdict")
    db.execute("UPDATE nodes SET kind=?, evidence=? WHERE id=?", (kind, encoded(evidence), number))
    return True


def report(db, calls, include_proof):
    counts = dict(db.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind"))
    pending = counts.pop(None, 0)
    status = (
        "witness"
        if counts.get("witness")
        else "incomplete"
        if pending or counts.get("unknown")
        else "tree_closed"
    )
    result = {"status": status, "calls": calls, "pending": pending, "counts": counts}
    if status == "witness":
        result["witness"] = json.loads(
            db.execute("SELECT evidence FROM nodes WHERE kind='witness' LIMIT 1").fetchone()[0]
        )
    if include_proof:
        binding, root = db.execute("SELECT binding, root FROM scope WHERE id=1").fetchone()
        result.update(
            binding=json.loads(binding),
            root=json.loads(root),
            nodes=[
                [json.loads(raw), {kind: json.loads(evidence)} if kind else None]
                for raw, kind, evidence in db.execute("SELECT state,kind,evidence FROM nodes ORDER BY id")
            ],
        )
    return result


def run(checkpoint, binding, root, expand, budget, include_proof=False):
    """Commit each expansion atomically. Same logical state must determine the same subproblem."""
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative node count")
    with contextlib.closing(sqlite3.connect(checkpoint, isolation_level="IMMEDIATE")) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            initialize(db, binding, root)
        calls = 0
        while calls < budget:
            with db:
                db.execute("BEGIN IMMEDIATE")
                if not advance(db, expand):
                    break
            calls += 1
        with db:
            db.execute("BEGIN")
            return report(db, calls, include_proof)
