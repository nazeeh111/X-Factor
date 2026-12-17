"""Paired SPORCO and template runs, with logged inputs, checks and exposed failures."""
import argparse
from dataclasses import asdict
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import platform
import resource
from time import perf_counter, process_time
import traceback

import numpy as np
import scipy
import sporco
from sporco import cnvrep as cr, fft
from sporco.admm import cbpdn
from sporco.dictlrn import cbpdndl

from samples import digest, problem
from operators import Scheme, Update, SPACE, initial, freq, norm_per_filter


LAMBDA = 0.1
LOSS = {
    "ism": Scheme("all", True),
    "cg": Scheme("all", True, "cg"),
    "cns": Scheme("singleton", True),
    "pgm": Scheme("all", False, "gradient"),
    "per-channel": Scheme("all", False, "gradient", measure="separate"),
    "pooled": Scheme("pairs", True),
    **{"channel-"+s: Scheme("channel",True,share=s) for s in ("matrix","chord","pooled","singleton","envelope","directed")},
    **{s: Scheme("doubled", True, share=s) for s in ("spectrum", "constant", "zero", "half", "capped", "stable", "permuted", "minimal")},
}
BASE = Path(__file__).resolve().parent
DEFAULT = BASE.parent / "logs"


def checked(v, message):
    if not v:
        raise ArithmeticError(message)


def settings(method, k, c):
    if method in ("pgm", "per-channel"):
        return 2.2, 14*k*c
    if method in ("ism", "cg"):
        return 2.2, 0.5*k+7
    return 3.0, 2.2


def check_norm(d, separate=False):
    axes = SPACE if separate else (0, 1, 2, 3)
    row = np.sqrt((d.astype(np.float64)**2).sum(axis=axes))
    tolerance = 3e-5 if d.dtype == np.float32 else 1e-10
    checked(np.all(np.abs(row-1) <= tolerance), "Lost a normalized atom")
    return row.reshape(-1)


def criterion(d, x, s, mu=0.0):
    """Independent spatial-domain loss including the optional group term once."""
    shape = s.shape[:2]
    df = np.fft.rfftn(d, s=shape, axes=SPACE)
    xf = np.fft.rfftn(x, axes=SPACE)
    pred = np.fft.irfftn(np.einsum("...m,...m->...", df, xf), s=shape, axes=SPACE)
    residual = pred - s.reshape(pred.shape)
    fit = float(np.sum(residual**2, dtype=np.float64) / 2)
    penalty = LAMBDA * float(np.abs(x).sum(dtype=np.float64))
    if mu:
        penalty += mu * float(np.linalg.norm(x, axis=2).sum(dtype=np.float64))
    return fit + penalty, fit


def csc_options(rho):
    return dict(MaxMainIter=1, rho=rho, RelaxParam=1.0, AutoRho=dict(Enabled=False), ReturnX=False)


def coder(d, s, rho, mu):
    if mu:
        return cbpdn.ConvBPDNJoint(d, s, LAMBDA, mu, cbpdn.ConvBPDNJoint.Options(csc_options(rho)),
                                   dimK=1)
    return cbpdn.ConvBPDN(d, s, LAMBDA, cbpdn.ConvBPDN.Options(csc_options(rho)), dimK=1)


def reference(d0, s, method, rho, parameter, iterations, callback):
    """Run the upstream outer driver and its own subproblem implementations."""
    opts = dict(Verbose=False, MaxMainIter=iterations, AccurateDFid=True, Callback=callback,
                CBPDN=csc_options(rho), CCMOD=dict(MaxMainIter=1, ZeroMean=False))
    if method == "pgm":
        opts["CCMOD"].update(L=parameter, Backtrack=None, Monotone=False)
    else:
        opts["CCMOD"].update(rho=parameter, RelaxParam=1.0, AutoRho=dict(Enabled=False))
        if method == "cg":
            opts["CCMOD"]["CG"] = dict(StopTol=0.001, MaxIter=1000)
    learn = cbpdndl.ConvBPDNDictLearn
    options = learn.Options(opts, xmethod="admm", dmethod=method)
    driver = learn(d0.copy(), s, LAMBDA, options, dimK=1)
    checked(driver.xstep.opt["MaxMainIter"] == driver.dstep.opt["MaxMainIter"] == 1, "Extra inner steps")
    checked(driver.xstep.rho == rho and not driver.xstep.opt["ReturnX"], "Code settings")
    scale = driver.dstep.L if method == "pgm" else driver.dstep.rho
    checked(np.isclose(scale, parameter, rtol=1e-7), "Dictionary parameter")
    driver.solve()
    checked(len(driver.itstat) == iterations, "Reference stopped early")
    return driver.getdict(), driver.getcoef()


def lipschitz(x):
    z = freq(x)
    rows = z.reshape(*z.shape[:2], -1, z.shape[-1])
    # The nonzero eigenvalues can be computed on the smaller side.
    if rows.shape[-2] > rows.shape[-1]:
        rows = rows.swapaxes(-2, -1)
    gram = rows @ rows.conj().swapaxes(-1, -2)
    return float(np.linalg.eigvalsh(gram)[..., -1].max())


def elapsed(start):
    return dict(wall_s=perf_counter()-start[0], cpu_s=process_time()-start[1])


def one(s, d0, method, rho, parameter, length, upstream, mu=0.0, *, inverse_tolerance=None):
    initial_loss = float(np.sum(s**2, dtype=np.float64)/2)
    rows = []
    norms = []
    stats = []
    scheme = LOSS[method]
    tic = perf_counter(), process_time()

    def append(d, x, official=None):
        norms.append(check_norm(d, scheme.measure == "separate"))
        obj, df = criterion(d, x, s, mu)
        checked(math.isfinite(obj) and obj > 0, "Nonfinite or zero functional")
        if official is not None:
            checked(abs(official-obj)/obj < (1e-4 if s.dtype == np.float32 else 1e-10),
                    "SPORCO functional differs from spatial evaluation")
        rows.append([float(obj), float(df), float(official) if official is not None else None])

    if upstream:
        if method not in ("ism", "cg", "cns", "pgm") or mu != 0 or inverse_tolerance is not None:
            raise ValueError("No official dispatch for this specification")

        def callback(driver):
            append(driver.getdict(), driver.getcoef(), driver.itstat[-1].ObjFun)
            return False

        d, x = reference(d0, s, method, rho, parameter, length, callback)
    else:
        update = Update(d0, s, scheme, parameter, inverse_tolerance=inverse_tolerance)
        norm = initial(d0, s.shape[:2])
        if scheme.measure == "separate":
            update.g = update.project(update.g)
            update.v = freq(update.g)
            norm = update.getdict()
        sparse = coder(norm.reshape(d0.shape), s, rho, mu)
        for i in range(length):
            sparse.solve()
            x = sparse.getcoef()
            d = update(x)
            sparse.setdict(d)
            info = dict(update.stats) if update.stats.get("pairs") or update.stats.get("images") else {}
            if not scheme.implicit and x.size <= 1000000 and (i == 0 or i+1 == length):
                info["curvature"] = lipschitz(x)
            stats.append(info)
            append(d, x)
    measured = elapsed(tic)
    series = np.asarray([r[0] for r in rows])
    summary = dict(**measured, peak_process_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   initial=initial_loss, last=float(series[-1]), ratio=float(series[-1]/initial_loss),
                   relative_to_first=float(series[-1]/series[0]),
                   span=float(np.ptp(series[-10:])/series[-1]), upward=int(np.sum(np.diff(series) > 0)),
                   dictionary_sha256=digest(d), coefficient_sha256=digest(x),
                   max_norm_error=float(np.max(np.abs(np.stack(norms)-1))))
    descriptor = dict(engine="SPORCO" if upstream else "template", method=method, layout=asdict(scheme),
                      rho=rho, parameter=parameter, lambda_l1=LAMBDA, mu=mu, iterations=length,
                      relaxation=1, zero_mean=False, adaptive_penalty=False, backtracking=False)
    if inverse_tolerance is not None:
        descriptor["inverse_tolerance"] = inverse_tolerance
    log = dict(spec=descriptor, summary=summary, trajectory=rows, norms=np.stack(norms).tolist(),
               group_stats=stats if any(stats) else [])
    return log, d


def deviations(log, baseline, d, base):
    vals = np.array([r[0] for r in log["trajectory"]])
    other = np.array([r[0] for r in baseline["trajectory"]])
    checked(vals.shape == other.shape and d.shape == base.shape, "Mismatched arrays")
    return dict(relative_path=float(np.max(np.abs(vals-other)/other)),
                relative_last=float(abs(vals[-1]-other[-1])/other[-1]),
                relative_dictionary=float(np.linalg.norm(d-base)/np.linalg.norm(base)))


def environment():
    module = Path(sporco.__file__).resolve().parent
    sources = {"sporco/" + f: sha256((module/f).read_bytes()).hexdigest() for f in [
        "cnvrep.py", "linalg.py", "fft.py", "admm/ccmod.py", "admm/cbpdn.py",
        "pgm/ccmod.py", "pgm/pgm.py", "dictlrn/cbpdndl.py", "dictlrn/dictlrn.py", "signal.py"]}
    return dict(python=platform.python_version(), machine=platform.machine(), system=platform.system(),
                scipy=scipy.__version__, numpy=np.__version__, sporco=sporco.__version__,
                pyfftw=bool(fft.have_pyfftw), sources=sources)


def log_json(path, value):
    content = (json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))+"\n").encode()
    path.write_bytes(gzip.compress(content, mtime=0))


def perform(name, layout, methods, k=4, n=32, m=8, seed=345, length=100, *, channels=3,
            correlation="natural", destination=DEFAULT, dtype=np.float64, source=None, exchange=False):
    """Each method is (label, settings override, optional upstream comparator)."""
    out = destination/name
    out.mkdir(parents=True, exist_ok=False)
    s, d0, inputs = problem(layout, k, n, m, seed, channels=channels, source=source,
                            dtype=dtype, correlation=correlation)
    archive = dict(run=name, data=inputs, software=environment(), records={}, comparisons={},
                   definitions=["J", "data_fidelity", "official_if_available"])
    if exchange:
        axis=2 if layout=="scalar" else 3
        checked(s.shape[axis]==2 and layout in ("scalar","vector"), "Expected one exchangeable pair")
        s=np.take(s,[1,0],axis=axis)
        archive["exchange_axis"]=axis
        archive["exchanged_sha256"]=digest(s)
    arrays = {"initial": initial(d0, s.shape[:2])}
    for label, overrides, comparator in methods:
        rho, parameter = settings(label, k, inputs["channels"])
        mu = 0.01 if layout == "joint" else 0
        rho = overrides.get("rho", rho)
        parameter = overrides.get("parameter", parameter)
        tests = [(label, False, parameter)]
        if comparator:
            tests.insert(0, (comparator, True, overrides.get("reference", parameter)))
        try:
            for method, official, param in tests:
                key = "reference_" + label if official else label
                print(name, key, "started", flush=True)
                log, d = one(s, d0, method, rho, param, length, official, mu=mu)
                arrays[key] = d.copy()
                archive["records"][key] = log
                print(name, key, log["summary"], flush=True)
            if comparator:
                dev = deviations(log, archive["records"]["reference_"+label],
                                 d, arrays["reference_"+label])
                archive["comparisons"][label] = dev
                print(name, label, "relative errors", dev, flush=True)
        except Exception as exc:
            failure = {"label": label, "type": type(exc).__name__, "message": str(exc)[:350]}
            archive.setdefault("errors", []).append(failure)
            traceback.print_exc()
        finally:
            np.savez_compressed(out/"dictionaries.npz", **arrays)
            log_json(out/"records.json.gz", archive)
    if archive.get("errors"):
        raise ArithmeticError(f"One or more cases failed in {name}")
    return archive


def series(kind):
    cases = []
    if kind == "gray":
        for seed in (345, 346):
            methods = [(method, {}, method) for method in ("ism", "cg", "cns", "pgm")]
            cases.append(dict(name=f"gray-{seed}", layout="gray", methods=methods, seed=seed))
    if kind == "color":
        for layout in ("vector", "scalar"):
            options = [("pgm", {}, "pgm")]
            cases.append(dict(name=f"color-{layout}", layout=layout, methods=options, m=64))
    if kind == "split":
        for layout in ("vector", "scalar"):
            opts = [("cns", {}, "cns"), ("zero", {}, "cns"),
                    ("spectrum", {}, None), ("constant", {}, None),
                    ("capped", {}, None), ("half", {}, None),
                    ("pooled", {"parameter": 4.4}, None)]
            cases.append(dict(name=f"mix-{layout}", layout=layout, methods=opts, k=2))
        cases += [dict(name="collapse", layout="vector", methods=[
            ("zero", {"parameter": 1}, "cns"),
            ("half", {"parameter": 1, "reference": 2}, "ism")], k=2)]
    return cases


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("which", choices=("gray", "color", "split"))
    cli.add_argument("--output", type=Path, default=DEFAULT)
    args = cli.parse_args()
    for case in series(args.which):
        perform(**case, destination=args.output)
