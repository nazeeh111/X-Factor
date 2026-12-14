"""Check the pinned Lean proof, register it in X Factor and test a changed hypothesis."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
MODULES = ("Representatives", "Counts", "Carries", "Reflection", "Semigroup", "Families", "Check")
STATEMENTS = ("Apery.eliahou", "Apery.Window.spaced", "four_left")
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
PIN = "5d1dbcdeb5f990615238678ddbaecf9f4a995e1b3570eed75162ab24906a59eb"
CLAIM = ("The Eliahou number is nonnegative under the small-residue condition, including exactly four "
         "left primitives m, m+1, m+k, b with 2 ≤ k ≤ 4 and m+k < b, for every conductor.")
GOAL = ("Prove E ≥ 0 for the residue criterion of Representatives.lean and prove its four-primitive "
        "consequence as stated in Check.lean. Use inclusive bounds and count zero on the left.")
CERTIFICATE = {"manifest": PIN, "theorems": list(STATEMENTS)}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked_inputs():
    path = HERE / "inputs.sha256"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "Changed input manifest")
    required = {*(name+".lean" for name in MODULES), "lean-toolchain", "lakefile.toml", "lake-manifest.json"}
    for line in path.read_text().splitlines():
        expected, name = line.split("  ")
        require(name in required and sha256((HERE / name).read_bytes()).hexdigest() == expected,
                "Proof or toolchain declaration changed")
        required.remove(name)
    require(not required, "Incomplete proof bundle")


def compile_proof(home):
    checked_inputs()
    lean = shutil.which("lean")
    require(lean and os.environ.get("LEAN_PATH"), "Use lake env python3 -IBS replay.py")
    tool = subprocess.check_output([lean, "--version"], cwd=HERE, text=True, timeout=60).strip()
    require(tool.startswith("Lean (version 4.36.0,"), "Wrong Lean version")
    # Build every local module from reviewed source in an empty first search path.
    env = dict(os.environ, LEAN_PATH=str(home)+os.pathsep+os.environ["LEAN_PATH"])
    for name in MODULES:
        path = name+".lean"
        shutil.copyfile(HERE / path, home / path)
        result = subprocess.run([lean, "-j1", "-DwarningAsError=true", "-o", name+".olean", path],
                                cwd=home, env=env, capture_output=True, text=True, timeout=900)
        require(not result.returncode and not result.stderr, "Elaboration failed for " + name + "\n"
                + (result.stdout+result.stderr)[-900:])
        if name != "Check":
            require(not result.stdout.strip(), "Unexpected compiler output")
    reports = result.stdout.strip().splitlines()
    require(len(reports) == len(STATEMENTS), "Wrong axiom reports")
    for key, line in zip(STATEMENTS, reports, strict=True):
        found = re.fullmatch("'" + re.escape(key) + r"' depends on axioms: \[([^\]]*)\]", line)
        require(found and set(found[1].split(", ")) == AXIOMS, "Unexpected dependency in " + key)

    # This changes the independently stated theorem. Failure shows only that
    # the saved proof does not establish this strengthened statement.
    original = (home / "Check.lean").read_text()
    changed = original.replace("close : k ≤ 4", "close : k ≤ 5")
    require(original != changed, "Missing boundary control")
    (home / "Changed.lean").write_text(changed)
    result = subprocess.run([lean, "-j1", "-DwarningAsError=true", "Changed.lean"], cwd=home, env=env,
                            capture_output=True, text=True, timeout=900)
    require(result.returncode != 0 and "omega could not prove" in result.stdout
            and "Changed.lean:" in result.stdout, "Unexpected changed-statement result")
    checked_inputs()
    return tool


def check(packet):
    if packet.get("objective") != GOAL or packet["response"].get("certificate") != CERTIFICATE:
        return dict(status="unresolved", detail="The question or theorem list does not match.")
    try:
        with TemporaryDirectory() as tmp:
            tool = compile_proof(Path(tmp).resolve())
    except ValueError as error:
        return dict(status="unresolved", detail=str(error))
    return dict(status="verified", verified_claim=CLAIM,
                detail="Seven sources elaborated and the altered statement failed. " + tool,
                axioms=sorted(AXIOMS))


def replay(home):
    # Only the driver lives in a checkout. The verifier also runs under /tmp/<run>.
    launcher = HERE.parents[2] / "research"

    def execute(*args):
        result = subprocess.run([sys.executable, "-BS", launcher, *args], cwd=home,
                                text=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=4000)
        require(not result.returncode, result.stderr[-900:])
        return json.loads(result.stdout)

    checked_inputs()
    files = ["replay.py", "inputs.sha256", *(r.split("  ")[1] for r in
              (HERE / "inputs.sha256").read_text().splitlines())]
    for name in files:
        shutil.copyfile(HERE / name, home / name)
    settings = dict(verifier=[sys.executable, "-IBS", "replay.py", "--check"],
                    evidence_files=files, memory=False, timeout=3600)
    (home / "config.json").write_text(json.dumps(settings))
    result = dict(strategy="Reflect the selected exponent vectors and count distinct threshold residues.",
                  claim=CLAIM, certificate=CERTIFICATE)
    (home / "answer.json").write_text(json.dumps(result))
    require(check({"objective": GOAL, "response": {"certificate": {}}})["status"] == "unresolved",
            "An absent proof passed")
    execute("--record", "answer.json", "--run", "record", "--config", "config.json", GOAL)
    trace = execute("--trace", "record")
    state = home / "record/state.json"
    original = json.loads(state.read_bytes())["history"]
    require(len(trace["findings"]) == 1, "Missing theorem. " + str(original[-1]["check"].get("detail", ""))[:900])
    row, = trace["findings"]
    require(row["state"] == "current" and row["statement"] == CLAIM and row["status"] == "verified"
            and set(row["evidence_sha256"]) == set(files), "The proof was not registered: " + str(row)[:600])
    print("Verified", row["statement"])
    print(original[0]["check"]["detail"])
    print("Checked axiom reports", STATEMENTS, sorted(AXIOMS))
    require(execute("--retest", "record")["rechecked"] == [], "Repeated unchanged work")
    altered = home / "Check.lean"
    altered.write_text(altered.read_text().replace("close : k ≤ 4", "close : k ≤ 5"))
    require(execute("--trace", "record")["findings"][0]["state"] == "stale", "Undetected source drift")
    update = execute("--retest", "record")
    require(update["rechecked"] == [1] and update["findings"][0]["state"] == "unresolved"
            and json.loads(state.read_bytes())["history"] == original, "Incorrect response to altered evidence")
    print("Source drift detected. The unsupported change withdrew current credit without changing history.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        print(json.dumps(check(json.load(sys.stdin))))
    else:
        start = time.monotonic()
        with TemporaryDirectory() as td:
            try:
                replay(Path(td).resolve())
            except (ValueError, subprocess.SubprocessError) as error:
                if os.getenv("GITHUB_ACTIONS") == "true":
                    diagnostic = str(error)[:900].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
                    print("::error title=Lean proof replay::" + diagnostic)
                raise
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(f"Replay used {time.monotonic()-start:.3f} elapsed seconds and "
              f"{r.ru_utime+r.ru_stime:.3f} reported child CPU seconds.")
