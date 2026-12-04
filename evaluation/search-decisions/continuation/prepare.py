"""Rebuild the three investigators' desks from the frozen candidate and public data."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
CANDIDATE = "7a07e9c4acb6995159c75523b8e28d93c2623480"
SOURCE_GOAL = "Order-23 Toeplitz sign matrix construction and same-witness radius-seven exclusion."


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def prepare_history(root, engine):
    science = root / "science"
    archive = ROOT / "inputs.zip"
    if digest(archive) != 'b60b2938ef2caf726e97575a205f5d34cb6603a85a9d4bdbe8605637be2aff58':
        raise ValueError("Public input archive differs")
    with zipfile.ZipFile(archive) as inputs:
        inputs.extractall(science)
    budget = science / "budget.py"
    budget.rename(root / budget.name)
    (science / "window.py").rename(root / "window.py")
    write(science / "config.json", dict(verifier=[sys.executable, "-B", "native.py"], verifier_scope="claim",
          evidence_files=["exact.py", "native.py", "check.py", "incumbent.json", "objective.txt"], live_research=True))
    write(science / "archive-config.json", dict(verifier=[sys.executable, "-B", "archive.py"], verifier_scope="claim",
          evidence_files=["exact.py", "archive.py", "incumbent.json", "shells.json", "native-through-four.json", "native-five-through-seven.json"]))
    prior = root / "control/collection/prior"
    prior.parent.mkdir(parents=True)

    def cli(*args, payload=None):
        output = subprocess.check_output([sys.executable, "-B", str(engine), *args],
                                         cwd=science, input=json.dumps(payload) if payload else None, text=True)
        return json.loads(output)

    cli("start", SOURCE_GOAL, "--run", prior, "--config", "archive-config.json", "--steps", "2")
    request = cli("next", prior)["request_id"]
    witness = json.loads((science / "incumbent.json").read_bytes())["certificate"]
    cli("submit", prior, "-", payload=dict(request_id=request, strategy="Recheck the public order-23 construction.",
        claim="An explicit order-23 Toeplitz sign construction.", certificate=witness))
    extra = root / "control/supplement.json"
    write(extra, dict(request_id=request, certificate={"center_sha256": digest(science / "incumbent.json")}))
    cli("check-claim", prior, "--config", "archive-config.json", "--attempt", "1", "--certificate", extra)
    return science, prior


def prepare(root, checkout):
    revision = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", CANDIDATE + "^{tree}"], text=True).strip()
    if revision != "2f99fe0d200fdd13f99865149af3a6c9062a1636":
        raise ValueError("Frozen candidate tree differs")
    root.mkdir(parents=True, exist_ok=False)
    for arm in ("cue-on", "cue-off"):
        kit = root / "kits" / arm
        kit.mkdir(parents=True)
        raw = subprocess.check_output(["git", "-C", str(checkout), "archive", "--format=tar", CANDIDATE])
        subprocess.run(["tar", "-xf", "-", "-C", str(kit)], input=raw, check=True)
    ablated = root / "kits/cue-off"
    for path, phrase in {
        "xfactor.py": '    if (live or native) and (not history or history[-1]["check"].get("research_checkpoint")):\n        scoped["opportunity_test"] = research_policy.OPPORTUNITY_TEST\n',
        ".agents/skills/x-factor/SKILL.md": "Use the packet’s opportunity test before committing to an expensive search. ",
    }.items():
        source = ablated / path
        original = source.read_text()
        if original.count(phrase) != 1:
            raise ValueError(f"Unexpected frozen source in {path}")
        source.write_text(original.replace(phrase, ""))
    science, prior = prepare_history(root, root / "kits/cue-on/xfactor.py")
    shutil.copytree(root / "kits/cue-on/evaluation", root / "control/public-studies")
    for key in ("north", "east", "west"):
        desk = root / "workers" / key
        shutil.copytree(science, desk)
        shutil.copytree(prior, desk / "collection/prior")
        shutil.copyfile(root / "budget.py", desk / "budget.py")
    print(f"Prepared three fresh desks in {root / 'workers'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--checkout", type=Path, default=ROOT.parents[2])
    args = parser.parse_args()
    prepare(args.destination.resolve(), args.checkout.resolve())
