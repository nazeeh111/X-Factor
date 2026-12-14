"""Supplementary, written from the mathematical envelope rule after freezing core checks."""
import argparse
import json
from pathlib import Path
import runpy
import time

core = runpy.run_path(str(Path(__file__).with_name("check.py")))
np, require, adj = (core[k] for k in ("np", "require", "adj"))


def compare(v, records):
    require(len(records) == 30, "guard count")
    errors = []
    for i, fields in enumerate(v):
        err = abs(fields["envelope"]-records[i]["envelope"])
        require(err <= 2e-12, "guard mean")
        require(fields["better_envelope"] == records[i]["better_envelope"], "guard wins")
        errors.append(err)
    return max(errors)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", type=Path, default=core["DEFAULT"])
    folder = parser.parse_args().logs
    G, W, mu, records, _ = core["read_files"](folder)
    # Unscaled row Gram, eigenbasis, and envelope candidates.
    n = mu.size
    A = G.reshape(n, 3, 3)
    s, U = np.linalg.eigh(A)
    s = np.maximum(0, s)
    rise = np.sum(abs(A), axis=2)
    beta = (1+np.sqrt(73))/36
    scale = 3*2.2

    def contrast(bound):
        # Clip below beta*scale/(1-beta) before reciprocation, including zero rows.
        return beta*(1+scale/np.maximum(bound, scale*beta/(1-beta)))

    row = contrast(rise)
    chord = contrast(s[:, -1:])
    use_row = (row.mean(1) > chord[:, 0])
    t = np.where(use_row[:, None], row, chord).clip(0., 1.)
    V = np.eye(3)*t[:, None, :] + (1-t[:, None, :])/3
    loss = 2/3*(1-t).mean(1)
    require(abs(loss - (1-V.trace(axis1=1, axis2=2)/3)) < 1e-14, "guard mass")
    require(loss <= 2/3*(1-chord[:, 0])+1e-14, "guard vs chord")
    # Check directly with the unnormalized physical Hessians of a Gram factor.
    X = U*np.sqrt(s)[:, None, :]
    B = 2.2*np.eye(3)+adj(X)[:, None]@(V[..., None]*X[:, None])
    L = np.sqrt(2.2+s/3)
    T = L[:, :, None]*np.linalg.inv(B).mean(1)*L[:, None, :]
    error = np.linalg.eigvalsh((T+adj(T))/2)[:, -1]-9/8
    require(error <= 2e-12, "guard feasibility")
    directed = 1-W.reshape(n, 3, 3).trace(axis1=1, axis2=2)/3
    differences = loss-directed
    require(differences >= -2e-12, "guard comparison")
    blocks = [dict(index=i, envelope=l.mean(), better_envelope=int((d>2e-12).sum()))
              for i, (l, d) in enumerate(zip(loss.reshape(30, 544), differences.reshape(30, 544)))]
    error_mean = compare(blocks, records)
    mutations = {}
    for key, delta in (("envelope", 1e-6), ("better_envelope", 1)):
        changed = [dict(r) for r in records]
        changed[0][key] += delta
        try:
            compare(blocks, changed)
        except ValueError as exc:
            mutations[key] = str(exc)
        else:
            raise AssertionError("undetected changed "+key)
    output = dict(beta=beta, guard_mean=loss.mean(), chord_mean=(2/3*(1-chord)).mean(),
                  min_positive_win=differences[differences > 2e-12].min(),
                  directed_wins=int((differences > 2e-12).sum()),
                  strict_row_improvements=int((row.mean(1)-chord[:, 0]>2e-12).sum()),
                  max_inverse_excess=error.max(), max_claim_error=error_mean,
                  mutations=mutations, cpu_s=time.process_time(), blocks=blocks)
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
