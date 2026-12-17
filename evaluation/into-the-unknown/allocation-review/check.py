"""Independent directed allocation review. Run from the repository root."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sys
import time

for key in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np


BASE = Path(__file__).resolve().parent
DEFAULT = Path("evaluation/into-the-unknown/proposal/logs/directed")
PIN = {
    "data.json": "10710c91f101f0d52345f2ad0de2ddc26957fff80daf0221df96610210ac4b88",
    "grams.npz": "1eb8627b5a27179bd4192a46ce843d3799dae89f9364a36659998dc25ae1ee77",
    "results/design.jsonl": "91a9f53e664b0e42cd20d241e2702f8d3266466637a4183a4c06ffb049b192c3",
    "results/witness.npz": "da9e64f3aeded1cfe67d76b8b7fe7558e79824bbe7acb2a068eba4c130a2b23b",
}
I = np.eye(3)
K = 9/8
SIGMA = 2.2
HP = (19 + np.sqrt(73))/18
FIELDS = {"bins": 0, "index": 0, "identity": 0, "better_common": 0,
          "upper": 2e-12, "symmetric": 2e-12, "lower": 1e-9,
          "mean_width": 1e-9, "max_width": 1e-9}


def require(condition, message):
    if not np.all(condition):
        raise ValueError(message)


def read_files(folder):
    for path, digest in PIN.items():
        require(sha256((folder/path).read_bytes()).hexdigest() == digest, path)
    with np.load(folder/"grams.npz", allow_pickle=False) as z:
        require(z.files == ["grams"], "Gram file")
        grams = z["grams"]
    with np.load(folder/"results/witness.npz", allow_pickle=False) as z:
        require(sorted(z.files) == ["mass", "mu"], "witness file")
        mass, mu = z["mass"], z["mu"]
    require(grams.shape == mass.shape == (30, 32, 17, 3, 3) and
            mu.shape == (30, 32, 17), "archive shapes")
    require(grams.dtype == np.complex128 and mass.dtype == mu.dtype == np.float64,
            "archive dtypes")
    metadata = json.loads((folder/"data.json").read_text())
    require(len(metadata) == len({run["run"] for run in metadata}) == 3, "runs")
    for i, run in enumerate(metadata):
        require(len(run["probes"]) == 10, "probe count")
        for j, probe in enumerate(run["probes"]):
            require(probe["step"] == (1, 10, 50, 100, 250)[j//2] and
                    probe["group"] == list(range(j % 2, 6, 2)), "probe labels")
            gram = grams[10*i+j]
            require(sha256(gram.tobytes()).hexdigest() == probe["gram"], "probe Gram")
    records = [json.loads(line) for line in (folder/"results/design.jsonl").read_text().splitlines()]
    return grams, mass, mu, records, metadata


def read_sources(path, metadata, G):
    with np.load(path, allow_pickle=False) as z:
        require(z.files == ["rows"], "source file")
        X = z["rows"]
    require(X.shape == (30, 32, 17, 3, 8) and X.dtype == np.dtype("<c16") and
            np.isfinite(X).all(), "source rows")
    probes = [p for run in metadata for p in run["probes"]]
    for rows, probe in zip(X, probes):
        require(sha256(rows.tobytes()).hexdigest() == probe["code"], "source hash")
    require(abs(X@adj(X)-G) <= 1e-12*np.maximum(1, abs(G)), "source Gram")
    return X


def adj(A):
    return A.swapaxes(-1, -2).conj()


def inv(A):
    B = np.linalg.inv(A)
    return (B + adj(B))/2


def bd(H):
    return np.einsum("nbij,bk->nbikj", H, I).reshape(-1, 9, 9)


def dual_gap(W, P, D, Y, scale=False):
    require(np.linalg.eigvalsh(Y)[:, 0] >= -2e-11, "dual PSD")
    blocks = np.einsum("nbibj->nbij", Y.reshape(-1, 3, 3, 3, 3))
    a = 3*np.einsum("nbij,nkji->nbk", blocks, P).real
    slack = np.einsum("nij,nji->n", D, Y).real
    choices = [np.ones(len(W))]
    if scale:
        gains = (np.where(I == 0, a, -np.inf).max(1)
                 - a.diagonal(axis1=1, axis2=2))
        choices += [np.zeros(len(W)), *(1/np.where(gains > 0, gains, 1)).T]
    gaps = []
    for c in choices:
        scores = I + c[:, None, None]*a
        gaps.append(((scores.max(1) - (W*scores).sum(1)).sum(1) + c*slack)/3)
    return np.min(gaps, axis=0)


def check_numeric(G, raw, mu):
    """Each leading index is one labelled frequency and group."""
    n = len(G)
    require(G.shape == raw.shape == (n, 3, 3) and mu.shape == (n,), "bin shapes")
    require(np.isfinite(G).all() and np.isfinite(mu).all() and
            np.isfinite(raw).all(), "nonfinite")
    require(G == adj(G), "non-Hermitian")
    require(raw >= 0, "negative mass")
    totals = raw.sum(1)
    require(abs(totals-1) <= 2e-13, "column sums")
    require(mu >= 0, "negative multiplier")
    active = mu > 0
    require((raw == I).all((1, 2)) == ~active, "identity dispatch")
    W = raw/totals[:, None, :]
    values, U = np.linalg.eigh(G)
    require(values[:, 0] >= -1e-13*np.maximum(1, values[:, -1]), "indefinite Gram")
    s = values.clip(min=0)
    X = U*np.sqrt(s)[:, None, :]
    R = U*np.sqrt(s/(s+3*SIGMA))[:, None, :]
    P = R.conj()[:, :, :, None]*R[:, :, None, :]
    H0 = I + 3*P - P.sum(1, keepdims=True)
    T0 = inv(H0).mean(1)
    eig0 = np.linalg.eigvalsh(T0)[:, -1]
    require((eig0 > K) == active, "identity feasibility")
    H = I + np.einsum("nbi,nijk->nbjk", 3*W-1, P)
    Hinv = inv(H)
    T = Hinv.mean(1)
    ev = np.linalg.eigvalsh(T)
    require(ev[:, -1] <= K+2e-12, "directed feasibility")
    require(ev[:, 0] >= 1-2e-12, "harmonic lower bound")
    # Physical-coordinate inverse check before and after column normalization.
    L = np.sqrt(SIGMA + s/3)
    physical = []
    for weights in (raw, W):
        B = SIGMA*I + adj(X)[:, None] @ (weights[..., None]*X[:, None])
        response = L[:, :, None]*inv(B).mean(1)*L[:, None, :]
        physical.append(float(abs(response - T).max()))
        require(np.linalg.eigvalsh(response)[:, -1] <= K+2e-12, "physical inverse")
    require(max(physical) <= 2e-12, "physical mismatch")

    # The common-contrast SDP is a one-parameter Hermitian pencil.
    J = np.tile(I, (3, 3))/3
    C = np.eye(9) + (np.sqrt(K/(K-1))-1)*J
    t = np.ones(n)
    pencil = C @ bd(H0[active]-I) @ C
    t[active] = -1/np.linalg.eigvalsh(pencil)[:, 0]
    require((0 < t) & (t <= 1), "contrast interval")
    common = 2*(1-t)/3
    test = inv(I + t[active, None, None, None]*(H0[active]-I)).mean(1)
    require(abs(np.linalg.eigvalsh(test)[:, -1]-K) < 2e-11, "common boundary")

    ell = 1-W.trace(axis1=1, axis2=2)/3
    require(abs(ell - (W*(1-I)).sum((1, 2))/3) <= 2e-14, "objective convention")
    cap = 3*np.einsum("nia,na->ni", abs(U)**2, s/(HP*s + (HP-1)*3*SIGMA))
    keep = 1/np.maximum(1, cap)
    require(W.diagonal(axis1=1, axis2=2) <= keep + 1e-11, "column cap")
    low = 1-keep.mean(1)

    D = bd(H[active])-np.tile(I, (3, 3))/(3*K)
    dmin = np.linalg.eigvalsh(D)[:, 0]
    require(dmin > 0, "active cone interior")
    m = mu[active, None, None]
    Y = m*inv(D)
    S = Hinv[active].reshape(-1, 9, 3)/np.sqrt(3)
    Y1 = m*S@inv(K*I-T[active])@adj(S)
    require(abs(Y1 + m*bd(Hinv[active]) - Y).max() < 2e-7, "Woodbury")
    full, lift, ray = (np.zeros(n) for _ in range(3))
    args = (W[active], P[active], D)
    full[active] = dual_gap(*args, Y)
    require((full >= -2e-12) & (full <= 1e-5), "full width")
    lift[active] = dual_gap(*args, Y1)
    ray[active] = dual_gap(*args, Y1, scale=True)
    require((ray >= -2e-12) & (ray <= lift+2e-12), "scaled width")
    require((full-lift) >= mu*(3/HP-1)-2e-10, "dual improvement")
    require(low <= ell+2e-12, "cheap lower bound")
    details = dict(gram_min_eigenvalue=float(values.min()),
                   active_gram_min_eigenvalue=float(values[active].min()),
                   active_cone_min_eigenvalue=float(dmin.min()),
                   least_inverse_margin=float(K-ev[:, -1].max()),
                   nearest_identity_boundary=float(abs(K-eig0).min()),
                   physical_max_error_raw_normalized=physical,
                   mass_max_column_error=float(abs(totals-1).max()),
                   row_sum_extremes=[float(raw.sum(2).min()), float(raw.sum(2).max())],
                   min_active_entry=float(raw[active].min()),
                   globally_zero_columns=int((G.diagonal(axis1=1, axis2=2)==0).sum()),
                   active_complex=int(np.any(G[active].imag != 0, axis=(1, 2)).sum()))
    return dict(loss=ell, full=full, lift=lift, ray=ray, common=common,
                cap=low, t=t, active=active), details


def compare_claims(results, claims):
    require(len(claims) == 30, "claim count")
    discrepancies = dict.fromkeys(FIELDS, 0.)
    blocks = []
    for i, record in enumerate(claims):
        subset = slice(i*544, (i+1)*544)
        v = {k:x[subset] for k, x in results.items()}
        fields = dict(index=i, bins=len(v["loss"]), identity=int((~v["active"]).sum()),
                      upper=v["loss"].mean(), lower=(v["loss"]-v["full"]).mean(),
                      mean_width=v["full"].mean(), max_width=v["full"].max(),
                      symmetric=v["common"].mean(),
                      better_common=int((v["loss"] < v["common"]).sum()))
        for key, tol in FIELDS.items():
            diff = abs(fields[key]-record[key])
            require(diff <= tol, f"claim {key}")
            discrepancies[key] = max(discrepancies[key], diff)
        fields.update(ray_lower=(v["loss"]-v["ray"]).mean(),
                      ray_max_width=v["ray"].max(), column_lower=v["cap"].mean())
        blocks.append(fields)
    return blocks, discrepancies


def mutations(G, W, mu, results, claims):
    """Bypass immutable file hashes to measure semantic checks in isolation."""
    detected = {}
    def reject(label, expected, call):
        try:
            call()
        except ValueError as exc:
            if str(exc) == expected:
                detected[label] = expected
                return
            raise
        raise AssertionError("undetected " + label)

    j = np.nonzero(mu > 0)[0][0]
    for label, reason in [
        ("omit a matrix", "bin shapes"), ("nonfinite Gram", "nonfinite"),
        ("nonfinite multiplier", "nonfinite"), ("skew", "non-Hermitian"),
        ("negative curvature", "indefinite Gram"), ("transpose", "column sums"),
        ("negative conserved mass", "negative mass"), ("negative mu", "negative multiplier"),
        ("suppress multiplier", "identity dispatch"), ("false identity", "identity feasibility"),
        ("swap recipients", "directed feasibility"), ("double mu", "full width"),
        ("feasible inefficient", "full width"),
    ]:
        a, b, c = (x[[0, j]].copy() for x in (G, W, mu))
        if label == "omit a matrix":
            a = a[:1]
        elif label == "nonfinite Gram":
            a[0, 0, 0] = np.nan
        elif label == "nonfinite multiplier":
            c[0] = np.inf
        elif label == "skew":
            a[0, 1, 0] += .1j
        elif label == "negative curvature":
            a[0, 0, 0] = -1
        elif label == "transpose":
            b[1] = b[1].T.copy()
        elif label == "negative conserved mass":
            b[0, :, 0] = [1.1, -.1, 0]
        elif label == "negative mu":
            c[1] *= -1
        elif label == "suppress multiplier":
            c[1] = 0
        elif label == "false identity":
            b[1], c[1] = I, 0
        elif label == "swap recipients":
            b[1, [1, 2], 0] = b[1, [2, 1], 0]
            require(b[1].trace() == W[j].trace(), "mutation trace")
        elif label == "double mu":
            c[1] *= 2
        else:
            b[1] = .99*b[1]+.01/3
        reject(label, reason, lambda: check_numeric(a, b, c))
    for key in FIELDS:
        records = [dict(v) for v in claims]
        records[j//544][key] += 1 if FIELDS[key] == 0 else 1e-6
        reject("forged "+key, "claim "+key, lambda: compare_claims(results, records))
    reject("omitted block", "claim count", lambda: compare_claims(results, claims[:-1]))
    return detected


def source_8d(X, W):
    """Direct unscaled solves on the original dimension, in bounded batches."""
    eye = np.eye(8)
    margin = K
    for i in range(0, len(X), 128):
        A = X[i:i+128]
        weights = W[i:i+128]
        L = SIGMA*eye + adj(A) @ A/3
        root = np.linalg.cholesky(L)
        B = SIGMA*eye + adj(A)[:, None] @ (weights[..., None]*A[:, None])
        T = adj(root) @ inv(B).mean(1) @ root
        eig = np.linalg.eigvalsh(T)
        require(eig[:, 0] >= 1-2e-11, "physical lower")
        margin = min(margin, K - eig[:, -1].max())
    require(margin > 0, "physical upper")
    return margin


def summarize(v):
    mask = v["active"]
    common, ell = v["common"], v["loss"]
    return dict(bins=len(mask), active=int(mask.sum()), identity=int((~mask).sum()),
                loss_upper=ell.mean(), common=common.mean(),
                relative_reduction=1-ell.mean()/common.mean(),
                active_loss=ell[mask].mean(), active_common=common[mask].mean(),
                min_active_win=(common[mask]-ell[mask]).min(),
                cheap_bound=v["cap"].mean(), cheap_positive=int((v["cap"]>0).sum()),
                min_active_cheap_slack=(ell[mask]-v["cap"][mask]).min(),
                max_active_cheap_slack=(ell[mask]-v["cap"][mask]).max(),
                intervals={key:dict(lower=(ell-v[key]).mean(), max_width=v[key].max(),
                                    mean_width=v[key].mean()) for key in ("full", "lift", "ray")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, default=DEFAULT)
    parser.add_argument("--rows", type=Path, help="optional coefficients.npz")
    parser.add_argument("--exact", choices=("gram", "source"),
                        help="add a separate rational verification pass")
    args = parser.parse_args()
    G, W, mu, claims, runs = read_files(args.logs)
    g, w, m = G.reshape(-1, 3, 3), W.reshape(-1, 3, 3), mu.ravel()
    v, details = check_numeric(g, w, m)
    blocks, differences = compare_claims(v, claims)
    controls = mutations(g, w, m, v, claims)
    data = dict(python=sys.version.split()[0], numpy=np.__version__, hashes=PIN,
                floating=summarize(v), diagnostics=details, claim_errors=differences,
                mutations=controls, blocks=blocks)
    # The first and Nyquist columns contain pairs nested inside the retained FFT.
    for label, x in (("Gram", G), ("mass", W), ("mu", mu)):
        z = x[:, :, [0, 16]]
        err = abs(z-z[:, (-np.arange(32)) % 32].conj()).max()
        require(err < 1e-11, "FFT pairing")
        details["pair_error_"+label] = err
    X = None
    if args.rows:
        rows = read_sources(args.rows, runs, G)
        product = rows @ adj(rows)
        X = rows.reshape(-1, 3, 8)
        data["source"] = dict(source_sha256=sha256(args.rows.read_bytes()).hexdigest(),
                              row_hashes_matched=30, max_gram_error=abs(product-G).max(),
                              identical_bytes=product.tobytes()==G.tobytes(),
                              physical_8d_margin=source_8d(X, w))
    # A simultaneous permutation changes labels consistently. Entrywise
    # row phases are another representation of exactly the same test.
    indices = np.flatnonzero(m > 0)
    order = [2, 0, 1]
    phase = np.array([1., 1j, -1.])
    gp = g[indices][:, order][:, :, order]*phase[:, None]*phase.conj()[None, :]
    wp = w[indices][:, order][:, :, order]
    alt, _ = check_numeric(gp, wp, m[indices])
    details["permuted_phase_max_error"] = {}
    for key in ("loss", "common", "cap", "full", "lift", "ray"):
        err = abs(alt[key]-v[key][indices]).max()
        require(err < 2e-8, "representation "+key)
        details["permuted_phase_max_error"][key] = err
    if args.exact:
        if args.exact == "source" and X is None:
            parser.error("--exact source requires --rows")
        exact = runpy.run_path(str(BASE/"exact.py"))["exact"]
        start = time.process_time()
        result = exact(g, w, m, v["t"], X if args.exact=="source" else None)
        result["cpu_s"] = time.process_time()-start
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        data["cpu_s"] = time.process_time()
        print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
