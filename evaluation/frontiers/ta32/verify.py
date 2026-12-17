"""Offline replay of additional Ta32 refutations from the posted 1783 orders.

Uses the original checker. The search program does not decide coverage.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib
import itertools
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN = ROOT / "evaluation/frontiers/scheduling"
PAPER = FROZEN.parent / "continuations/results/E1/paper-01/evidence/trees.txt"

PINS = {
    HERE / "certificate.txt": "dbb607e3ac6f61a1bc4b087dd39d509b2b1dc5737071c14e4efa106c1a837a0c",
    HERE / "generate.cpp": "5a1c0588f05cc004f909e387f32eacb4ca2061ec98e7cd4cef2d22dbe073d81e",
    HERE / "requests.txt": "5182f25e669e8ff77c34226b13ba403c6229cd51ec04284ab11f6229bb98457a",
    HERE / "continuation.txt": "99e48293a7b0f48eee13c74fc731e6e838fc1656d6c8043304a5f6edb14c4afa",
    FROZEN / "plateau.py": "24a5c468f6b2f3d463ec5b7f10d4ee07fd961564e059de3fb8c842fde77850a9",
    FROZEN / "review/bounds.cpp": "50841d85fddaf540efffeff177bc169450e54bccd2fde5dd9a0a12e2c6a69664",
    FROZEN / "check.cpp": "f0de1892243d280a018a6904828d347f9025ba41a30e8f8b319bf1b423430f89",
    FROZEN / "replay.py": "03f01ffeb5f683381862065ce05aa32db24084e60c1dc1ef1ace7a572e827f08",
    FROZEN / "certificate.txt": "78876c4af5e94cc321d6b04629505e49319d3c6d21ede065731475071a864a04",
    FROZEN / "profile.json": "b893c0c7d64806c6bdc87c59a0ab28d3317ab6166841e43b4a5284f482b4d705",
    PAPER: "e2cb3f3460aa5052cc85b54b9d88b68cc741fa544c71c649b721cde887d80dba",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


@contextlib.contextmanager
def timed_step(label):
    t, cpu = time.monotonic(), child_cpu()
    yield
    print(f"{label} took {time.monotonic()-t:.2f} wall s and {child_cpu()-cpu:.2f} child CPU s.",
          flush=True)


def problem():
    for path, digest in PINS.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "changed file " + str(path))
    sys.path.insert(0, str(FROZEN))
    replay = importlib.import_module("replay")
    rows = replay.data()
    raw = replay.validate(rows)
    # Earliest releases ignoring all shared-machine competition.
    earliest = [{} for _ in range(15)]
    for j in range(30):
        t = 0
        for m, d, _ in rows[15*j:15*(j + 1)]:
            earliest[m][j] = (t, d)
            t += d
    loads = sorted((sum(p for r, p in row.values()), m) for m, row in enumerate(earliest))
    require(loads[:2] == [(1222, 5), (1391, 13)], "two lightest machines")
    require(sum(p for r, p in earliest[4].values()) == 1692, "machine 4 load")
    require(earliest[4][27] == (82, 54) and earliest[14][27] == (0, 82), "job 27 prefix")
    require(min(r+p for j, (r, p) in earliest[14].items() if j != 27) == 28,
            "other machine 14 tasks")
    for machine, cutoff, jobs in ((4, 90, {27}), (4, 144, {5, 9, 27}), (9, 8, {14, 17, 28})):
        observed = {j for j, (r, p) in earliest[machine].items() if r <= cutoff}
        require(observed == jobs, "early choices")
    groups = json.loads((FROZEN / "profile.json").read_text())["possible_swaps_by_machine"]
    masks = [sum(1 << i for i in ranks) for ranks in groups]
    require(len(masks) == 15 and sum(m.bit_count() for m in masks) == 81, "swap masks")
    windows = replay.plateau.windows(rows, 1783)
    require(windows is not None and windows[2] == masks, "disjoint-swap support")
    for machine, expected in ((1, 96), (3, 16), (6, 36)):
        row = groups[machine]
        options = [sum(1 << j for j in group) for n in range(len(row) + 1)
                   for group in itertools.combinations(row, n)]
        require(sum(not (a & (a << 1)) for a in options) == expected, "local orders")
    payload = raw + " ".join(map(str, masks)) + "\n"
    return replay, rows, payload


def read(replay, rows, path):
    cases = replay.read_proof(path.read_text(), rows)
    for key, nodes in cases.items():
        # Check complete binary syntax independently of any early contradiction.
        pending = 1
        for u, v in nodes:
            require(pending > 0, f"surplus subtree {key}")
            if (u, v) == (-1, -1):
                pending -= 1
            else:
                require(u != v and rows[u][0] == rows[v][0], f"off-machine split {key}")
                pending += 1
        require(pending == 0, f"missing child {key}")
    return cases


def machine_ids(mask):
    return tuple(i for i in range(15) if mask & (1 << i))


def covered(cases):
    # Keeping a posted order implies every supplied width condition on it,
    # including the special -1 rule. No other machine is constrained by a pair.
    candidates = itertools.combinations(range(15), 2)
    return {
        p for p in candidates
        if any(set(machine_ids(m)).issubset(p) for w, m in cases)
    }


def build(source, stack):
    handle, name = tempfile.mkstemp(prefix=source.stem + "-")
    os.close(handle)
    exe = Path(name)
    stack.callback(exe.unlink, missing_ok=True)
    subprocess.run(["c++", "-std=c++17", "-O3", source, "-o", exe], check=True)
    return exe


def independent(checker, stack, rows, payload, lines):
    # The second checker uses operation rank in the posted machine order.
    where = {}
    for m in range(15):
        tasks = [i for i, (machine, _, _) in enumerate(rows) if machine == m]
        for rank, i in enumerate(sorted(tasks, key=lambda i: rows[i][2])):
            where[i] = 30*m + rank
    ranked = "".join(f"{where[i]} {p} {t}\n" for i, (_, p, t) in enumerate(rows))
    ranked += payload.splitlines()[-1] + "\n"
    inp = Path(stack.enter_context(tempfile.NamedTemporaryFile()).name)
    evidence = Path(stack.enter_context(tempfile.NamedTemporaryFile()).name)
    inp.write_text(ranked)
    # Check one tree at a time to keep the original per-process sweep bound.
    totals = {1782: {}, 1783: {}}
    for line in lines:
        evidence.write_text(line + "\n")
        result = subprocess.run([checker, inp, evidence], text=True,
                                stdout=subprocess.PIPE, check=True)
        for report in result.stdout.splitlines():
            if not report.startswith("H "):
                continue
            tokens = report.split()
            tally = totals[int(tokens[1])]
            for k, v in zip(tokens[2::2], tokens[3::2], strict=True):
                tally[k] = tally.get(k, 0) + int(v)
    for horizon, tally in totals.items():
        require(tally["roots"] == len(lines), "missing secondary root")
        require(tally["controls"] == (len(lines) if horizon == 1783 else 0),
                "secondary control count")
        require(tally["closed"] == (0 if horizon == 1783 else len(lines) + tally["splits"]),
                "secondary closure count")
        print("Rank-based checker", horizon, tally, flush=True)
    proof = max(lines, key=len).split()
    for tokens, expected in (
        (proof[:4] + ["."], "unjustified contradiction"),
        (proof[:4] + ["0,30", ".", "."], "illegal split"),
        (proof[:-1], "missing child"),
    ):
        evidence.write_text(" ".join(tokens) + "\n")
        result = subprocess.run([checker, inp, evidence], text=True, capture_output=True)
        require(result.returncode != 0 and expected in result.stderr, "missed control " + expected)
        print("Second checker rejected", expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerate", action="store_true", help="also regenerate the split trees")
    parser.add_argument("--prior", action="store_true", help="also replay the timed comparison")
    parser.add_argument("--secondary", action="store_true", help="also run the rank-based checker")
    args = parser.parse_args()
    start = time.monotonic()
    replay, rows, payload = problem()
    old = read(replay, rows, FROZEN / "certificate.txt")
    timed = read(replay, rows, PAPER)
    path = HERE / "certificate.txt"
    fresh = read(replay, rows, path)
    a, b, c = covered(old), covered(timed), covered(fresh)
    require(len(old) == 265 and len(a) == 56, "frozen coverage")
    require(len(timed) == 9 and len(b - a) == 9, "timed coverage")
    require(all(1 <= m.bit_count() <= 2 for _, m in fresh), "unsupported root cardinality")
    singletons = {key for key in fresh if key[1].bit_count() == 1}
    require(singletons == {(0, 2), (-1, 8), (-1, 64)}, "changed one-machine exclusions")
    require(len(fresh) == 44 and all(w == 0 or (w, m) in singletons for w, m in fresh),
            "changed pair proof family")
    require(b <= c, "missing standalone refutation of a timed addition")
    all_pairs = set(itertools.combinations(range(15), 2))
    require(a | c == all_pairs, "incomplete pair coverage")
    require(len(c) == 80 and len(a & c) == 31, "changed overlap")
    for root in fresh:
        require(all_pairs - a - covered(set(fresh) - {root}), f"redundant root {root}")
    reduced = {key: value for key, value in fresh.items() if key != (0, 8224)}
    require(all_pairs - a - covered(reduced) == {(5, 13)}, "last-pair removal control")
    # Together with the positive-width premises, the pair result gives
    # 14 + 8 + 3 + 1 inverted pairs as a necessary condition.
    counts = [next(i for i, n in enumerate(replay.coverage(set(old) | set(fresh), 0)) if n)]
    require(counts == [14], "changed machine floor")
    for width, need in ((1, 8), (2, 3), (3, 1)):
        floor = next(i for i, n in enumerate(replay.coverage(old, width)) if n)
        require(floor == need, f"changed width-{width} premise")
        # Cross-check every boundary set directly against the original proof masks.
        masks = [m for w, m in old if w >= width]
        for subset in itertools.combinations(range(15), 16 - need):
            bits = sum(1 << m for m in subset)
            require(any(m & bits == m for m in masks), f"uncovered width {width}: {subset}")
        counts.append(floor)
    recipes = (HERE / "requests.txt").read_text().splitlines()
    require(len(recipes) == len(fresh), "request count")
    for request, line in zip(recipes, path.read_text().splitlines(), strict=True):
        require(request.split()[:3] == line.split()[:3], "mismatched generation request")
    prior = a | b
    added = c - prior
    singles = sorted({i for _, m in fresh if m.bit_count() == 1 for i in machine_ids(m)})
    remaining = set(itertools.combinations(range(15), 2)) - prior - added
    print("Supplemental proof SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
    print("Loaded 450 operations, machine 9 load 1774, verified incumbent 1783.", flush=True)
    with contextlib.ExitStack() as folder:
        if args.regenerate:
            print("Regenerating the supplemental trees.", flush=True)
            with timed_step("Build generator"):
                generator = build(HERE / "generate.cpp", folder)
            requests = (HERE / "requests.txt").read_text()
            with timed_step("Search and simplification"):
                command = [generator, FROZEN / "certificate.txt", HERE / "continuation.txt"]
                run = subprocess.run(command, input=payload + requests, text=True,
                                     stdout=subprocess.PIPE, check=True)
            require(run.stdout.encode() == path.read_bytes(), "different regeneration")
            print("Regeneration identical byte for byte.", flush=True)

        with timed_step("Build original checker"):
            checker = build(FROZEN / "check.cpp", folder)
        groups = [("All frozen proofs", old)]
        if args.prior:
            groups.append(("Timed proofs", timed))
        for label, cases in groups:
            print(label, flush=True)
            with timed_step(label):
                for horizon in (1782, 1783):
                    replay.check(checker, payload, cases, horizon)
        print("Additional proofs", flush=True)
        with timed_step("Supplemental proofs"):
            for horizon in (1782, 1783):
                replay.check(checker, payload, fresh, horizon)
        key = max(fresh, key=lambda k: len(fresh[k]))
        dot = (-1, -1)
        for nodes, error in (
            ([dot], "unsupported leaf"),
            ([(0, 1), dot, dot], "invalid split"),
            (fresh[key][:-1], "bad tree length"),
        ):
            replay.check(checker, payload, {key: nodes}, 1782, error)
            print("Rejected", error, flush=True)
        if args.secondary:
            with timed_step("Rank-based checker including build and controls"):
                secondary = build(FROZEN / "review/bounds.cpp", folder)
                sources = [("Frozen", FROZEN / "certificate.txt")]
                if args.prior:
                    sources.append(("Timed", PAPER))
                sources.append(("Supplemental", path))
                for label, source in sources:
                    print(label, flush=True)
                    independent(secondary, folder, rows, payload, source.read_text().splitlines())

    print(f"Frozen {len(a)}. Added by paper-01 {len(b - a)}. Further {len(added)}.")
    print("Further pairs", sorted(added))
    print("Each of these machines must be reordered", singles)
    for machine, count in ((1, 96), (3, 16), (6, 36)):
        if (-1, 1 << machine) in fresh:
            print(f"Machine {machine} differs from all {count} local orders supported by the swap filter.")
    print("Removing the final root reopens only (5, 13).")
    print("Covered", len(prior | c), "of 105")
    print("Unresolved", len(remaining), sorted(remaining))
    print("Width floors for 0, 1, 2, 3:", counts)
    print("Required machine changes", counts[0], "and inversions", sum(counts),
          "including the frozen width premises.")
    print("Global interval [1774, 1783].")
    print(f"Elapsed {time.monotonic() - start:.2f} s. Child CPU {child_cpu():.2f} s.")


if __name__ == "__main__":
    main()
