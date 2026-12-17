"""Check the differences between byte hashes, numerical zero and ill-conditioned row Grams."""
import argparse
import gzip
import json
from pathlib import Path
from time import perf_counter,process_time

import numpy as np

from experiment import DEFAULT, LOSS, LAMBDA, checked, coder, reference
from operators import Update, initial, capped_share
from samples import digest, problem
from zero_test import adjoint


def conditioning():
    rng = np.random.default_rng(5304)
    results = []
    # Pairs of unit phase times the same row have exactly equal row Grams.
    # Use an exactly representable 90 degree phase, plus a scaled copy
    # with analytic discrepancy (rank one difference).
    for precision in ("complex64","complex128"):
        for strength in (1., 10., 1e3, 1e5, 1e6):
            p = (rng.standard_normal((64,8)) + 1j*rng.standard_normal((64,8))).astype(precision)
            p *= strength
            for multiplier in (1j, 1., -0.5j):
                y = np.stack((p,multiplier*p),axis=1).reshape(-1,1,1,2,p.shape[1])
                v = np.sum(abs(p.astype(np.complex128))**2,axis=-1,keepdims=True)
                expected = abs(1-abs(multiplier)**2)*v/(2+(1+abs(multiplier)**2)*v)
                details = {}
                for name in ("original","guarded"):
                    a,j = capped_share(y,1.,stable=name=="guarded")
                    formula = (1-2*a)*expected
                    gap = formula**2/(1-formula**2)
                    deviation = float(np.max(abs(j-expected)))
                    details[name] = dict(error=deviation, positive_shares=int(np.count_nonzero(a)),
                                         max_gap=float(gap.max()))
                    if name == "guarded":
                        checked(deviation < 1e-7 and gap.max() <= .12500001, "Guarded numerical error")
                results.append(dict(dtype=precision, scale=strength, multiplier=str(multiplier), **details))
    return results


def recover():
    path = DEFAULT/"mix-vector"
    old = json.loads(gzip.decompress((path/"records.json.gz").read_bytes()))
    meta = old["data"]
    s,d0,data = problem("vector",meta["k"],meta["size"],meta["filters"],meta["seed"],source=meta["source"])
    checked(meta==data,"Different images or filters")
    d = initial(d0,s.shape[:2])
    value = adjoint(d,s)
    index = np.unravel_index(np.argmax(abs(value)),value.shape)
    maximum = float(abs(value[index]))
    checked(maximum < LAMBDA,"Zero certificate")
    # A direct one-coordinate solution for a fixed atom of norm one on scaled data.
    # Evaluate the perturbation in pixels independently of the adjoint.
    scale = 2*LAMBDA/maximum
    h,w,k,m = index
    atom = np.zeros_like(s[...,k])
    atom[:d.shape[0],:d.shape[1],:] = d[:,:,:,0,m]
    atom = np.roll(atom,(h,w),(0,1))
    step = np.sign(value[index])*(scale*maximum-LAMBDA)
    y = scale*s[...,k]
    delta = float(0.5*np.sum((y-step*atom)**2-y**2) + LAMBDA*abs(step))
    checked(delta < 0 and abs(delta + 0.5*step**2) < 1e-12, "Scaling intervention")
    records = {}
    # Verify bit identities and signed zeros, including both upstream checkpoints.
    for name,entry in old["records"].items():
        spec = entry["spec"]
        if spec["engine"] == "SPORCO":
            # The reference records the actual algorithm, not the name of the comparison arm.
            z,x = reference(d0,s,spec["method"],spec["rho"],spec["parameter"],spec["iterations"],
                            lambda driver: False)
        else:
            solver = coder(d.reshape(d0.shape),s,spec["rho"],0.)
            update = Update(d0,s,LOSS[spec["method"]],spec["parameter"])
            for _ in range(spec["iterations"]):
                solver.solve()
                x = solver.getcoef()
                z = update(x)
                solver.setdict(z)
        zeros = int(np.count_nonzero(x))
        signs = int(np.count_nonzero(np.signbit(x)))
        matches = digest(x)==entry["summary"]["coefficient_sha256"]
        checked(zeros == 0 and matches and digest(z)==entry["summary"]["dictionary_sha256"],
                f"Trajectory endpoint differs for {name}")
        records[name] = dict(nonzero=zeros, size=x.size, negative_zero=signs, digest_match=matches)
    return dict(index=[int(i) for i in index], max_abs=maximum, margin=LAMBDA-maximum,
                scale=scale, objective_change=delta, records=records)


def main(target):
    start = perf_counter(), process_time()
    diagnoses = conditioning()
    print("Original maximum error",max(t["original"]["error"] for t in diagnoses),flush=True)
    result = dict(stress=diagnoses, seed=5304, rows_per_condition=64, plateau=recover())
    result.update(cpu_s=process_time()-start[1], wall_s=perf_counter()-start[0])
    with target.open("x") as f:
        json.dump(result,f,allow_nan=False,indent=2)
        f.write("\n")
    print("Checked", len(result["plateau"]["records"]), "signed-zero endpoints")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    main(cli.parse_args().output)
