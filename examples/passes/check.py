"""Lean verifier for a fixed proposition and a restricted vocabulary of terms."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

DIRECTORY = Path(__file__).resolve().parent
TOKENS = {"nonzero", "Eq.trans", "Eq.symm", "Eq.subst", "perm_balance",
          "covers", "tiled_balance", "ds", "(", ")", "▸"}


def check(packet):
    objective = (DIRECTORY / "objective.txt").read_text(encoding="utf-8")
    if packet["objective"] != objective:
        return {"status": "unresolved", "detail": "The objective differs from the fixed proposition."}
    term = packet["response"].get("certificate")
    if not isinstance(term, str) or len(term) > 512:
        return {"status": "unresolved", "detail": "Expected a bounded proof term."}
    tokens = re.findall(r"[^\s()]+|[()]", term)
    body = tokens[2:] if tokens[:2] == ["by", "exact"] else tokens
    if not body or set(body) - TOKENS:
        return {"status": "unresolved", "detail": "Proof term uses syntax outside the fixed proof vocabulary."}

    lean = lean_command()
    version = subprocess.run(lean + ["--version"], capture_output=True, text=True,
                             timeout=15, check=True, cwd=DIRECTORY).stdout
    if not version.startswith("Lean (version 4.19.0,"):
        return {"status": "unresolved", "detail": "This example requires Lean 4.19.0."}
    template = (DIRECTORY / "Board.lean.in").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as directory:
        proof = Path(directory) / "Proof.lean"
        proof.write_text(template.replace("PROOF_TERM", " ".join(tokens)), encoding="utf-8")
        checked = subprocess.run(lean + [str(proof)], capture_output=True, text=True, timeout=30, cwd=DIRECTORY)
    axiom_report = re.fullmatch(
        r"'Chessboard.no_tiling' depends on axioms: \[([^\]]*)\]", checked.stdout.strip()
    )
    if checked.returncode or not axiom_report or checked.stderr:
        detail = "Lean did not accept the proof with the expected axiom report."
        if checked.returncode:
            # Return the argument and types, omitting Lean's location and other output.
            mismatch = re.search(
                r"\n  ([^\n]+)\nhas type\n  ([^\n]+)\nbut is expected to have type\n  ([^\n]+)",
                checked.stdout,
            )
            if mismatch and "/" not in mismatch[0] and "\\" not in mismatch[0]:
                detail = (f"Lean did not accept the proof. {mismatch[1]} has type "
                          f"{mismatch[2]}, expected {mismatch[3]}.")[:400]
        return {"status": "unresolved", "detail": detail}
    axioms = set(axiom_report[1].split(", "))
    if axioms - {"propext", "Quot.sound"}:
        return {"status": "unresolved", "detail": "The proof requires axioms outside the fixed policy."}
    return {
        "status": "verified",
        "detail": "Lean 4.19.0 checked Chessboard.no_tiling. Axioms: " + ", ".join(sorted(axioms)) + ".",
        "verified_claim": (
            "Deleting either diagonally opposite pair of corners from an 8 × 8 chessboard "
            "leaves no exact tiling by horizontally or vertically adjacent dominoes."
        ),
        "proof_complexity": {"unit": "tokens in the final Lean proof term", "value": len(tokens)},
    }


def lean_command():
    if override := os.environ.get("XFACTOR_EXAMPLE_LEAN"):
        return [override]
    if shutil.which("lean"):
        return ["lean"]
    return ["stackplus-extra", "lean"]


if __name__ == "__main__":
    try:
        result = check(json.load(sys.stdin))
    except (OSError, subprocess.SubprocessError):
        result = {"status": "unresolved", "detail": "Lean 4.19.0 could not be run."}
    print(json.dumps(result))
