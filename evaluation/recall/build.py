"""Prepare the blind confirmation with real CLI submissions, checks, and withdrawals."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import compare

ROOT = compare.ROOT
HERE = compare.HERE
SOURCE = HERE / "confirmation"
PINS = json.loads((HERE / "confirm-pins.json").read_bytes())
NOTES = "7e60cd7989a4676363a6025c239d30986a74093a"
ARMS = tuple(PINS["engines"])


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_bytes())


def clean(home):
    return dict(PATH=os.pathsep.join([str(Path(sys.executable).parent), os.defpath]), HOME=str(home),
                PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", LC_ALL="C")


def control():
    pin, path = (HERE / "confirm-holdout.sha256").read_text().strip().split("  ")
    require(compare.digest(HERE / path) == pin, "Confirmation digest mismatch")
    for line in (HERE / path).read_text().splitlines():
        value, name = line.split("  ")
        require(compare.digest(SOURCE / name) == value, "Changed confirmation source")
    subprocess.run([sys.executable, "-IBS", "controls.py"], cwd=SOURCE, check=True)
    return read(SOURCE / "catalogue.json")


def check_runtime(folder, name):
    tree = {str(p.relative_to(folder)): compare.digest(p) for p in folder.rglob("*") if p.is_file()}
    require(len(tree) == 49 and sha256(json.dumps(tree, sort_keys=True).encode()).hexdigest()
            == PINS["engines"][name], f"Wrong {name} runtime")


def runtimes(work):
    trees = {}
    for name in ARMS:
        dest = work / name
        if name in {"record", "guarded"}:
            compare.extract(dest, name)
        elif name == "receipt":
            shutil.copytree(trees["guarded"], dest)
            subprocess.run(["git", "apply", HERE / "receipt.patch"], cwd=dest, check=True)
        else:
            dest.mkdir()
            data = subprocess.check_output(["git", "archive", NOTES, *compare.RUNTIME], cwd=ROOT)
            subprocess.run(["tar", "-xf", "-"], input=data, cwd=dest, check=True)
        check_runtime(dest, name)
        trees[name] = dest
    return trees


def write(path, body):
    path.write_text(json.dumps(body, sort_keys=True))


def cases(project, engine, data, env):
    """Use one writer to ensure every reader sees identical evidence and notes."""
    project.mkdir()
    bank = project / "research-runs"
    bank.mkdir()
    # Each query is encoded in an empty reader before any public or private
    # scientific evidence exists. Other questions are held outside the project.
    archive = project.parent / "question-states"
    archive.mkdir()

    def run(program, *args, response=None):
        cmd = [sys.executable, "-B", "-S", engine / program, *args]
        raw = subprocess.run(cmd, input=json.dumps(response), text=True, cwd=project, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        if raw.returncode:
            raise ValueError(raw.stderr[-600:])
        return json.loads(raw.stdout)

    reader = bank / "reader"
    for q in data["questions"]:
        flags = ["--context", q["note"]] if q.get("note") else []
        initial = run("research", "--native", "--run", reader, "--knowledge", "project",
                      *flags, "--", q["objective"])
        state = read(reader / "state.json")
        require(initial["objective"] == state["objective"] == q["objective"] and not initial["related"],
                "Problem or history changed on initialization")
        require(Path(state["config"]["knowledge_root"]) == project, "Incorrect project scope")
        require([n["text"] for n in state.get("user_context", [])] == (flags[1:] or []), "Note lost")
        reader.rename(archive / q["id"])
    reader.mkdir()
    print("Independent reader states constructed", len(data["questions"]), flush=True)

    # The certificate format and group names contain no question, grade or target name.
    for study in data["runs"]:
        folder = project / study["id"]
        folder.mkdir()
        runpath = bank / folder.name
        groups = {}
        for i, item in enumerate(study["attempts"], 1):
            groups[f"g{i}"] = [f"g{i}.json"]
            write(folder / f"g{i}.json", dict(id=item["id"], revised=False))
        shutil.copyfile(HERE / "native_verifier.py", folder / "check.py")
        shutil.copyfile(SOURCE / "oracle.py", folder / "oracle.py")
        config = dict(verifier=[sys.executable, "-B", "-S", "check.py"], live_research=True,
                      memory=study.get("share", True), evidence_files=["check.py", "oracle.py"],
                      evidence_groups=groups, timeout=60)
        cfg = folder / "config.json"
        write(cfg, config)
        question = run("research", "--native", "--config", cfg, "--run", runpath,
                       "--steps", str(len(groups)+1), "--involvement", "autonomous", "--", study["objective"])
        require(question["objective"] == study["objective"], "Wrong native objective")
        for i, item in enumerate(study["attempts"], 1):
            payload = dict(request_id=question["request_id"], strategy="Check the registered measurement.",
                           claim="Reproduce this local calculation.",
                           certificate=dict(evidence_group=f"g{i}", measurement=item["certificate"]))
            if i == 1:
                payload["research_check"] = dict(local_calculation="Finite calculation on the supplied readings.")
            question = run("xfactor.py", "submit", runpath, "-", "--next", response=payload)
            record = read(runpath / "state.json")["history"][-1]
            require(record["response"]["request_id"] == payload["request_id"], "Wrong submission ID")
            inspect_verdict(record["check"], item["check"], folder, i)
        affected = [i for i, a in enumerate(study["attempts"], 1) if "updated" in a]
        for i in affected:
            item = study["attempts"][i-1]
            write(folder / f"g{i}.json", dict(id=item["id"], revised=True))
        if affected:
            run("research", "--retest", runpath)
        state = read(runpath / "state.json")
        require(len(state["history"]) == len(groups), "Wrong ledger count")
        require([v["attempt"] for v in state.get("rechecks", [])] == affected, "Unexpected retest")
        for i, rec in zip(affected, state.get("rechecks", []), strict=True):
            inspect_verdict(rec["check"], study["attempts"][i-1]["updated"], folder, i)
        print("Verified writer", study["id"], len(groups), "rechecks", len(affected), flush=True)
    return reader, archive


def inspect_verdict(observed, expected, base, i):
    v = dict(observed)
    pins = v.pop("evidence_sha256", {})
    actual = {name: compare.digest(base/name) for name in ("check.py", "oracle.py", f"g{i}.json")}
    require(pins == actual, f"Unexpected registered inputs in {base.name} group {i}")
    require(v == expected, f"Oracle mismatch in {base.name} group {i}: {v!r}")
