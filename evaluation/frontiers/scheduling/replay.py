"""Check strict-improvement exclusions against Ta32 and the posted 1783 orders."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import time

import plateau

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "field-research" / "ta32"
J, M = 30, 15
ALL = (1 << M) - 1
INSTANCE = "2f51a55a21922c37c643aaa3a78fa4910782b77c46d7ff81818c2ac47d4f3732"
WITNESS = "d054176be71e0d00f3ba4cd9d4ab3d91d0a133a8356bf446941625a2fcf37c84"
ORDERS = "4a14a2bfef896c2f8095a23f55f9664f0d3896c7ea1b7cd2eaf91d9b145c731f"


def require(test, message):
    if not test:
        raise ValueError(message)


def data():
    def read(file, digest):
        content = (DATA / file).read_bytes()
        require(sha256(content).hexdigest() == digest, f"changed input {file}")
        return content.decode()

    raw = list(map(int, read("ta32.txt", INSTANCE).split()))
    witness = json.loads(read("witness.json", WITNESS))
    require(raw[:2] == [J, M] and len(raw) == 2+2*J*M, "Ta32 dimensions")
    starts = sum(witness["starts"], [])
    require(witness["instance"] == "ta32js" and witness["makespan"] == 1783, "metadata")
    rows = list(zip(raw[2::2], raw[3::2], starts, strict=True))
    return rows


def validate(rows):
    for j in range(J):
        row = rows[j*M:(j+1)*M]
        require(sorted(m for m, _, _ in row) == list(range(M)), "machine routing")
        require(all(d > 0 and type(t) is int and t >= 0 for _, d, t in row), "operation")
        require(all(t+d <= u for (_, d, t), (_, _, u) in zip(row, row[1:])), "job order")
    require(max(t+d for _, d, t in rows) == 1783, "finish")
    orders = ""
    loads = []
    for m in range(M):
        row = sorted((t, d, i//M) for i, (machine, d, t) in enumerate(rows) if machine == m)
        require(len(row) == J, "machine size")
        require(all(t+d <= u for (t, d, _), (u, _, _) in combinations(row, 2)), "overlap")
        orders += " ".join(str(j) for _, _, j in row) + "\n"
        loads.append(sum(d for _, d, _ in row))
    require(loads[9] == max(loads) == 1774, "load")
    require(sha256(orders.encode()).hexdigest() == ORDERS, "posted orders")
    return "".join(f"{m} {d} {t}\n" for m, d, t in rows)


def read_proof(text, rows):
    # The certificate names operations by 30 * machine + job. Re-index
    # independently from the input into the checker's original job order.
    where = {J*m+i//M: i for i, (m, d, t) in enumerate(rows)}
    cases = {}
    for line in text.splitlines():
        width, mask, beam, rule, *tokens = line.split()
        w, fixed = int(width), int(mask)
        require(-1 <= w < J and 0 <= fixed <= ALL and (w, fixed) not in cases, "case key")
        require(1 <= int(beam) <= 1000 and int(rule) in (1, 15, 18), "search metadata")
        nodes = []
        for token in tokens:
            if token == ".":
                nodes.append((-1, -1))
            else:
                require(re.fullmatch(r"[0-9]+,[0-9]+", token), "split syntax")
                a, b = map(int, token.split(","))
                nodes.append((where[a], where[b]))
        require(nodes, "empty proof")
        cases[w, fixed] = nodes
    require(cases, "missing cases")
    return cases


def check(exe, payload, cases, horizon, reject=None):
    lines = [f"{horizon} {len(cases)}\n", payload]
    for (w, m), nodes in cases.items():
        seq = " ".join(f"{a} {b}" for a, b in nodes)
        lines.append(f"{w} {m} {len(nodes)} {seq}\n")
    result = subprocess.run([exe], input="".join(lines), text=True, capture_output=True)
    if reject:
        require(result.returncode != 0 and result.stderr.strip().endswith(reject),
                f"failed negative control for {reject!r} {result.stderr}")
    else:
        require(result.returncode == 0, result.stderr)
        print(result.stdout.strip(), flush=True)


def coverage(keys, w):
    # A tie's order can differ at the 81 eligible pairs. This is weaker
    # than fixing the original order, stronger than arbitrary disjoint swaps.
    masks = [mask for kind, mask in keys
             if w == 0 or (kind != 0 if w == -1 else kind >= w)]
    covered = bytearray(ALL+1)
    for mask in masks:
        other = ALL ^ mask
        extra = other
        while True:
            covered[mask | extra] = 1
            if not extra:
                break
            extra = (extra-1) & other
    remaining = [0]*(M+1)
    for mask, hit in enumerate(covered):
        if not hit:
            remaining[M-mask.bit_count()] += 1
    return remaining


def confirm(keys):
    floors = {}
    for w, need in [(0, 13), (-1, 12), (1, 8), (2, 3), (3, 1)]:
        remaining = coverage(keys, w)
        require(any(remaining), "unrestricted claim")
        floors[w] = next(i for i, n in enumerate(remaining) if n)
        require(floors[w] >= need, f"insufficient coverage at {w}")

        # A second calculation using plain sets, directly at the boundary.
        code = [0, -1, 1, 2, 3]
        sets = [{m for m in range(M) if bits & (1 << m)}
                for kind, bits in keys if kind in code[code.index(w):]]
        size = M+1-need
        total = 0
        for subset in combinations(range(M), size):
            require(any(s.issubset(subset) for s in sets), f"missed {w} {subset}")
            total += 1
        print(f"Width {w:2d} checked {total} sets of size {size}. Lower bound {floors[w]}.")
        if w == 0:
            print("Unexcluded masks by number of changed orders", remaining)
    require(coverage(set(keys) - {(0, 12320)}, 0)[12] > 0, "missing-mask control")
    print("Removing the proof for {5, 12, 13} loses twelve-change coverage.")
    print("Kendall distance lower bound from the posted orders", sum(floors[w] for w in range(4)))


def compile_cpp(source, folder):
    exe = Path(folder) / source
    subprocess.run(["c++", "-std=c++17", "-O3", HERE / (source+".cpp"), "-o", exe],
                   check=True)
    return exe


def main():
    tic = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerate", action="store_true", help="also reproduce all split choices")
    parser.add_argument("--count-only", action="store_true", help="run only the Python counting checks")
    options = parser.parse_args()
    require(not (options.count_only and options.regenerate), "choose one replay mode")
    rows = data()
    payload = validate(rows)
    print("Ta32 verified. Machine 9 load 1774, incumbent finish 1783.", flush=True)
    result = plateau.profile(rows)
    # A displaced swap, even at unchanged distance, must not pass as a witness.
    altered = [row.copy() for row in result["witness_swaps_by_machine"]]
    altered[0][1] = altered[0][0] + 1
    try:
        plateau.test_witness(rows, altered, 60)
    except ValueError as error:
        require(str(error) == "overlapping swaps", "different failure in swap control")
    else:
        raise ValueError("accepted overlapping swaps")
    require(result == json.loads((HERE / "profile.json").read_text()), "count or witness mismatch")
    flexible = [sum(1 << i for i in indices) for indices in result["possible_swaps_by_machine"]]
    require(flexible[10] == 0 and sum(bool(k) for k in result["witness_swaps_by_machine"]) == 14,
            "witness support")
    print("The sixty-swap witness changes 14 orders. Every tie in this family keeps machine 10.")
    print("Rejected an overlapping pair in the witness.", flush=True)
    if options.count_only:
        print(f"Elapsed {time.monotonic()-tic:.2f} s")
        return
    payload += " ".join(map(str, flexible))+"\n"
    certificate = (HERE / "certificate.txt").read_text()
    cases = read_proof(certificate, rows)
    with TemporaryDirectory() as folder:
        exe = compile_cpp("check", folder)
        check(exe, payload, cases, 1782)
        check(exe, payload, cases, 1783)
        key = max(cases, key=lambda k: len(cases[k]))
        leaf = (-1, -1)
        check(exe, payload, {key: [leaf]}, 1782, "unsupported leaf")
        check(exe, payload, {key: [(0, 1), leaf, leaf]}, 1782, "invalid split")
        check(exe, payload, {key: cases[key][:-1]}, 1782, "bad tree length")
        print("Rejected unsupported leaf, cross-machine split and truncated tree.", flush=True)
        if options.regenerate:
            exe = compile_cpp("search", folder)
            requests = "".join(" ".join(s.split()[:4])+"\n" for s in certificate.splitlines())
            result = subprocess.run([exe], input=payload+requests, text=True, stdout=subprocess.PIPE,
                                    check=True)
            require(result.stdout == certificate, "search diverged from certificate")
            print("All proof trees reproduced byte for byte.", flush=True)

    confirm(cases)
    print(f"Elapsed {time.monotonic()-tic:.2f} s")


if __name__ == "__main__":
    main()
