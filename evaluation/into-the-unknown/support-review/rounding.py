#!/usr/bin/env python3
"""Check rounding provenance against the recorded Gram hashes, if possible."""
import time
START = time.process_time(), time.perf_counter()

import check as c
import json
import struct
import sys
from pathlib import Path
from hashlib import sha256
from collections import Counter


def portable_fma(a, b, c):
    # Finite inputs in this packet. Compute the rational sum, then round once.
    x, u = a.as_integer_ratio()
    y, v = b.as_integer_ratio()
    z, w = c.as_integer_ratio()
    return (x*y*w + z*u*v) / (u*v*w)


fma = portable_fma if "--portable" in sys.argv else getattr(c.math, "fma", portable_fma)


def rounded(row):
    G, d = c.gram(row)
    scale = 5 * (d//11)
    return [(x/scale, y/scale) for r in G for x, y in r]


def serial(row):
    X = list(zip(row[::2], row[1::2]))
    M = []
    for i in c.I:
        for j in c.I:
            re, im = 0., 0.
            for k in range(8):
                a, b = X[8*i+k]
                x, y = X[8*j+k]
                re += a*x + b*y
                im += b*x - a*y
            M.append((re, im))
    return M


def fused(row):
    # Four independent length-eight binary64 dot products per Gram entry.
    # The 30 block hashes validate the output, not a unique operation order.
    X = list(zip(row[::2], row[1::2]))
    M = []
    for i in c.I:
        for j in c.I:
            rr = ii = ir = ri = 0.
            for k in range(8):
                a, b = X[8*i+k]
                x, y = X[8*j+k]
                rr = fma(a, x, rr)
                ii = fma(b, y, ii)
                ir = fma(b, x, ir)
                ri = fma(-a, y, ri)
            M.append((rr+ii, ir+ri))
    return M


def stats(f, rows, hashes, certs):
    out = Counter()
    for block, digest in enumerate(hashes):
        H = sha256()
        for offset in range(544):
            j = block*544 + offset
            raw = struct.unpack_from("<48d", rows, j * 384)
            M = f(raw)
            flat = [v for z in M for v in z]
            H.update(struct.pack("<18d", *flat))
            scaled, _ = c.scaled(flat)
            pairs = list(zip(scaled[::2], scaled[1::2]))
            A = [pairs[3*i:3*i+3] for i in c.I]
            c.require(all(A[i][k] == c.conj(A[k][i]) for i in c.I for k in c.I), "Hermitian")
            indefinite = min(c.minors(A)) < 0
            out["indefinite"] += indefinite
            out["indefinite_active"] += indefinite and str(j) in certs
        out["hash_matches"] += H.hexdigest() == digest
    return out


if __name__ == "__main__":
    status = "failure"
    try:
        rows, _, certs = c.read_data()
        groups = json.loads((c.ROOT / "proposal/logs/directed/data.json").read_bytes())
        hashes = [p["gram"] for g in groups for p in g["probes"]]
        out = {f.__name__: stats(f, rows, hashes, certs) for f in (fused, serial, rounded)}
        c.require(out["fused"]["hash_matches"] == 30, "archived Gram hashes")
        c.require(out["fused"]["indefinite"] == 480 and
                  out["fused"]["indefinite_active"] == 0, "archived indefinite count")
        print(json.dumps(out, indent=2))
        status = "ok"
    finally:
        print(json.dumps({"status": status, "cpu_s": time.process_time() - START[0],
                          "wall_s": time.perf_counter() - START[1], "python": sys.version.split()[0],
                          "fma": fma.__name__,
                          "rounding_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                          "checker_sha256": sha256(Path(c.__file__).read_bytes()).hexdigest()}),
              file=sys.stderr)
