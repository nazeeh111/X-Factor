"""Replay the frozen calculation and interval proof, plus adverse and source checks."""
import hashlib
import json
import sys
from decimal import Decimal as D
from decimal import localcontext
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "frozen"
SEAL = "11478b9c4892aca2961e927dca1265269e3480b3ba9a1a098c8fa1d61de8f612"


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_snapshot():
    manifest = FROZEN / "SHA256SUMS"
    ensure(digest(manifest) == SEAL, "changed snapshot manifest")
    for line in manifest.read_text().splitlines():
        expected, name = line.split()
        ensure(digest(FROZEN / name) == expected, f"changed snapshot member {name}")


def compare_project(data, result, certificate):
    owner = HERE.parents[1] / "field-research/three-state-relaxation/work"

    def pinned(name, expected):
        ensure(digest(owner / name) == expected, "project comparison changed: " + name)
        return json.loads((owner / name).read_text())

    inputs = pinned("lu_raz_fig2.json",
                    "6863ce59b65ac6d5b68fa6c2dfa4104c885f8e1f3a223d75673900b74ae577aa")
    t = pinned("lu-raz-turning-point-90.json",
               "ed414b2c95c2a248a76145657b70d4892f346a6f44706a7bf8170d0b5e39ad52")
    kl = pinned("lu-raz-result-90.json",
                "49376e8aa028f88b45335f10993c1ac8434ec56367b95946179d98fa7f3d826a")
    ensure({"E": inputs["energies"], "B": [inputs["barriers"][i] for i in ("12", "13", "23")],
            **inputs["temperatures"]} == data["cooling"], "source mismatch")
    low, high = map(D, t["printed_model_turning_point_bracket"])
    ensure(low < result["cooling"]["T_extremum"] < high, "prior temperature bracket")
    a, b = [D(x["time"]) for x in kl["crossing_bracket"]]
    lo, hi = map(D, certificate["cooling"]["time"])
    ensure(a < lo < hi < b, "prior KL bracket")
    print("Project comparison passed for the three pinned cooling records.")


def controls(source, raw, calculated, proof):
    # A different time solver uses symmetric conductances and stochastic matrix powers.
    def poisson_gap(case, time):
        E, B = [[D(x) for x in case[k]] for k in ("E", "B")]
        tb, c, h = [D(case[k]) for k in ("bath", "cold", "hot")]
        pi = source.gibbs(E, tb)

        def divergence(T):
            p = source.uniformize(E, B, tb, source.gibbs(E, T), time)
            return sum(x * (x / y).ln() for x, y in zip(p, pi))
        return divergence(h) - divergence(c)

    def crossing(case, bounds):
        x, y = [poisson_gap(case, D(t)) for t in bounds["time"]]
        ensure(x > 0 > y if D(case["bath"]) < D(case["cold"]) else x < 0 < y,
               "independent sign check")

    crossing(raw["cooling"], proof["cooling"])
    alternate = {**raw["heating"], "cold": ".1"}
    crossing(alternate, proof["controls"]["heating_cold_0.1"])
    for fit in proof["controls"]["alternative_cooling_fits"]:
        trial = {**raw["cooling"], "bath": fit["bath"], "E": ["0", fit["E2"], ".7"],
                 "B": [D(x) + D(fit["common_B_shift"]) for x in raw["cooling"]["B"]]}
        crossing(trial, fit)

    for name in ("cooling", "heating"):
        case = raw[name]
        actual = calculated[name]
        lo, hi = map(D, proof[name]["temperature"])
        ensure(lo < actual["T_extremum"] < hi, "replicated temperature outside proof")
        R = actual["R_over_Gamma"]
        pi = actual["pi_bath"]
        # Multiplying every rate by 7 preserves equilibrium and rescales both rates.
        scaled = [[7*x for x in row] for row in R]
        ensure(max(abs(x-7*y) for x, y in zip(source.spectrum(scaled), source.spectrum(R)))
               < D("1e-60"), "common prefactor")
        # Replace the source energy with destination energy, then repair column sums.
        wrong = [[R[j][i] for j in range(3)] for i in range(3)]
        for j in range(3):
            wrong[j][j] = -sum(wrong[i][j] for i in range(3) if i != j)
        ensure(max(abs(sum(col)) for col in zip(*wrong)) < D("1e-60"), "control mass")
        ensure(max(map(abs, source.apply(wrong, pi))) > D("1e-5"), "wrong index accepted")
        # At tau=.77 and 9 the two assignments give ordinary and reversed order.
        t = D(".77") if name == "heating" else D(9)
        ensure(poisson_gap(case, t) < 0, "time-slice check")
    print("Independent Poisson signs and rate-convention controls passed.")


def main():
    ensure(sys.argv[1:] in ([], ["--compare-project"]), "optional flag --compare-project")
    verify_snapshot()
    import certify
    from frozen import replicate
    raw = json.loads((FROZEN / "inputs.json").read_text())
    calculated = replicate.run()
    replayed = json.dumps(calculated, indent=2, default=lambda x: format(x, ".23g")) + "\n"
    ensure(replayed == (FROZEN / "results.json").read_text(), "changed first calculation")
    certificate = certify.certify()
    ensure(certificate == json.loads((HERE / "certificate.json").read_text()), "certificate mismatch")
    print("Six snapshot hashes, numerical replication and interval certificate passed.")
    with localcontext() as ctx:
        ctx.prec = 72
        controls(replicate, raw, calculated, certificate)
        if sys.argv[1:]:
            compare_project(raw, calculated, certificate)
    print("Cooling KL crossing in", certificate["cooling"]["time"])
    print("Heating KL ratio exceeds 1.24218 for all finite times.")


if __name__ == "__main__":
    main()
