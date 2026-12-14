"""Diagnose the observed colour plateau with a spatial KKT test and a corrupt input control."""
import gzip
import json
from pathlib import Path

import numpy as np

from experiment import DEFAULT, LAMBDA, checked
from samples import problem, digest


def adjoint(d, s):
    # A literal circular adjoint, independent of the FFT and the reference loss.
    q = d.shape[2]
    y = s.reshape(*s.shape[:2], q, -1)
    z = np.zeros((*s.shape[:2], y.shape[-1], d.shape[-1]))
    for i, j in np.ndindex(d.shape[:2]):
        z += np.einsum("cm,xyck->xykm", d[i, j, :, 0, :], np.roll(y, (-i, -j), (0, 1)))
    return z


def test(name):
    path = DEFAULT / name
    record = json.loads(gzip.decompress((path/"records.json.gz").read_bytes()))
    d = record["data"]
    s, _, inputs = problem(d["layout"], d["k"], d["size"], d["filters"], d["seed"], source=d["source"])
    checked(d == inputs, "Different patch")
    with np.load(path/"dictionaries.npz", allow_pickle=False) as npz:
        initial = npz["initial"]
    maximum = float(np.max(np.abs(adjoint(initial, s))))
    n = inputs["size"]
    zeros = np.zeros((n, n, 1 if d["layout"] == "vector" else d["channels"], d["k"], d["filters"]))
    zero = {key: digest(zeros) == item["summary"]["coefficient_sha256"]
            for key, item in record["records"].items()}
    # Negative control: if the adjoint has a coefficient over lambda,
    # a small one-coordinate perturbation lowers the zero-state objective.
    scale = 2*LAMBDA/maximum
    slope = LAMBDA - float(np.max(np.abs(adjoint(initial, scale*s))))
    checked(slope < 0, "Negative control failed")
    return dict(run=name, max_correlation=maximum, margin=LAMBDA-maximum, terminal_code_zero=zero,
                scaled_control_slope=slope, scale=scale)


if __name__ == "__main__":
    import sys

    observations = [test(name) for name in sys.argv[2:]]
    with Path(sys.argv[1]).open("x") as out:
        json.dump(observations, out, indent=2)
        out.write("\n")
    print(json.dumps(observations))
