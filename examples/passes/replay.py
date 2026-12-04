"""Replay the native submission, optional passes, and adverse controls."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

EXAMPLE = Path(__file__).resolve().parent
ROOT = EXAMPLE.parents[1]
SIMPLER = "nonzero (perm_balance covers ▸ tiled_balance ds)"
EQUAL = "nonzero (Eq.trans (Eq.symm (perm_balance covers)) (tiled_balance ds) )"


def call(script, *args, payload=None, success=True):
    proc = subprocess.run(
        [sys.executable, str(ROOT / script), *map(str, args)],
        input=json.dumps(payload) if payload is not None else "",
        cwd=ROOT, capture_output=True, text=True,
    )
    if success:
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        return json.loads(proc.stdout)
    assert proc.returncode
    return proc.stderr.strip()


def main():
    with tempfile.TemporaryDirectory(prefix=".passes-replay-", dir=ROOT) as temp:
        fixture = Path(temp) / "fixture"
        fixture.mkdir()
        for name in ("config.json", "objective.txt", "Board.lean.in", "check.py", "lean-toolchain"):
            shutil.copyfile(EXAMPLE / name, fixture / name)
        run = Path(temp) / "run"
        request = call("research", "--run", run, "--config", fixture / "config.json",
                       "--goal-file", fixture / "objective.txt", "--learning", "off",
                       "--involvement", "autonomous")
        reply = json.loads((EXAMPLE / "baseline.json").read_text(encoding="utf-8"))
        rejected = call("xfactor.py", "submit", run, "-", payload=dict(
            reply, request_id=request["request_id"], certificate="by exact nonzero (tiled_balance ds)",
        ))
        assert rejected["status"] == "unresolved"
        assert "balance (cells ds) = 0" in rejected["detail"]
        assert "expected balance (board otherDiagonal) = 0" in rejected["detail"]
        assert len(rejected["detail"]) <= 400 and "/" not in rejected["detail"]
        request = call("research", "--resume", run)
        assert request["previous"][-1]["check"]["detail"] == rejected["detail"]
        reply["request_id"] = request["request_id"]
        baseline = call("xfactor.py", "submit", run, "-", payload=reply)
        assert baseline["status"] == "verified", baseline
        checkpoint = (run / "state.json").read_bytes()

        for pace in ("hints", "guided", "answers"):
            packet = call("integrations/passes.py", "learn", run, "--pace", pace)
            assert packet["pace"] == pace
            assert packet["finding"] == baseline
        packet = call("integrations/passes.py", "simplify", run)
        basis = packet["basis"]
        assert packet["original_certificate"] == reply["certificate"]

        def check(certificate):
            return call("integrations/passes.py", "check-simplification", run, "-",
                        payload={"basis": basis, "certificate": certificate})

        accepted = check(SIMPLER)
        assert accepted["decision"] == "accept_companion", accepted
        assert accepted["baseline_check"]["proof_complexity"]["value"] == 15
        assert accepted["replacement_check"]["proof_complexity"]["value"] == 8
        assert accepted["baseline_check"]["verified_claim"] == accepted["replacement_check"]["verified_claim"]
        assert accepted["baseline_check"]["detail"] == accepted["replacement_check"]["detail"]
        wrapped = check("by\n  exact\n    " + SIMPLER)
        assert wrapped["decision"] == "accept_companion", wrapped
        assert wrapped["replacement_check"]["proof_complexity"]["value"] == 10
        assert wrapped["replacement_check"]["verified_claim"] == accepted["replacement_check"]["verified_claim"]
        assert wrapped["replacement_check"]["detail"] == accepted["replacement_check"]["detail"]
        ill_typed = check("nonzero (tiled_balance ds)")
        assert ill_typed["decision"] == "retain"
        assert ill_typed["replacement_check"]["status"] == "unresolved"
        equally_long = check(EQUAL)
        assert equally_long["decision"] == "retain"
        assert equally_long["replacement_check"]["status"] == "verified"
        assert check("by sorry")["decision"] == "retain"
        for invalid in ("by exact", "by exact by exact " + SIMPLER, "by exact sorry"):
            rejected = call(fixture / "check.py", payload=dict(objective=request["objective"],
                            response={"certificate": invalid}))
            assert rejected["status"] == "unresolved" and "vocabulary" in rejected["detail"]
        assert (run / "state.json").read_bytes() == checkpoint

        template = fixture / "Board.lean.in"
        original = template.read_text(encoding="utf-8")
        template.write_text(original.replace("c != (7,7)", "c != (0,7)"), encoding="utf-8")
        stale = call("integrations/passes.py", "check-simplification", run, "-",
                     payload={"basis": basis, "certificate": SIMPLER}, success=False)
        assert "current verified candidate" in stale
        counterexample = call(fixture / "check.py", payload={
            "objective": request["objective"],
            "response": {"certificate": SIMPLER},
        })
        # Independently construct a tiling of the modified board.
        board = {(row, col) for row in range(8) for col in range(8)} - {(0, 0), (0, 7)}
        starts = [(0, col) for col in range(1, 7, 2)]
        starts += [(row, col) for row in range(1, 8) for col in range(0, 8, 2)]
        covered = [cell for row, col in starts for cell in ((row, col), (row, col + 1))]
        assert len(covered) == len(board) and set(covered) == board
        assert counterexample["status"] == "unresolved"
        assert "Lean did not accept" in counterexample["detail"]
        assert (run / "state.json").read_bytes() == checkpoint
        print("Verified both proof terms (15 → 8 tokens) and exercised all three learning paces.")
        print("Resumed with the Lean type mismatch, corrected the proof, and checked the 10-token wrapped form.")
        print("Retained the original after invalid, equally long, out-of-vocabulary and stale proposals.")
        print("Lean rejected the adjacent-corner theorem. Run state stayed byte-identical.")


if __name__ == "__main__":
    main()
