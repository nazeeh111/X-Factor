"""Build all six source files and test the table boundary with Lean 4.19.0."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
import re
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
SOURCES = ("Cube244", "Accept244", "FourFace", "AcceptSeven", "Table", "AcceptTable")
EXPECTED = ("Cube244.four_face", "Cube244.edge_ceiling_seven", "CheckSeven.accepted_links",
            "CheckSeven.sharp", "CheckSeven.chord_matters", "CheckTable.initial",
            "CheckTable.recovered", "CheckTable.revised", "CheckTable.weakened")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def verify_log(body):
    proofs = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", body, flags=re.M)
    names = set(re.findall(r"^'([^']+)' does not depend on any axioms$", body, flags=re.M))
    for theorem, axioms in proofs:
        check(set(axioms.split(", ")) <= {"propext", "Quot.sound"}, f"Unexpected axioms in {theorem}")
        names.add(theorem)
    check(set(EXPECTED) <= names, "Missing axiom report")
    check("sorry" not in body and "warning:" not in body and "error:" not in body, "Unclean proof log")


def sources():
    expected = {"lean-toolchain", *(f"{m}.lean" for m in SOURCES), "pairs.py"}
    rows = [row.split("  ") for row in (HERE / "sources.sha256").read_text().splitlines()]
    check(len(rows) == len(expected) and {p for _, p in rows} == expected, "File list")
    for digest, name in rows:
        check(sha256((HERE / name).read_bytes()).hexdigest() == digest, "Changed source " + name)
    return expected


def clock():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.monotonic(), usage.ru_utime + usage.ru_stime


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lean", help="Lean executable, default lean or the configured Stack+ launcher")
    args = parser.parse_args()
    lean = [args.lean] if args.lean else (["lean"] if shutil.which("lean") else ["stack+", "extra", "lean"])
    start, cpu = clock()
    with TemporaryDirectory() as temp:
        work = Path(temp).resolve()
        for name in sorted(sources()):
            shutil.copyfile(HERE / name, work / name)
        env = dict(os.environ, LEAN_PATH=str(work))
        version = subprocess.check_output([*lean, "--version"], env=env, cwd=work, text=True)
        check("version 4.19.0," in version and "commit 6caaee842e94" in version, "Wrong Lean release")
        print(version.strip(), flush=True)
        command = [*lean, "-DwarningAsError=true"]
        log = ""
        for name in SOURCES:
            result = subprocess.run([*command, "-o", name + ".olean", name + ".lean"],
                                    cwd=work, env=env, text=True, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
            print(result.stdout, end="", flush=True)
            result.check_returncode()
            log += result.stdout
        verify_log(log)
        for bad in (log.replace("CheckTable.initial", "Missing"), log + "'Bad' depends on axioms: [sorryAx]\n"):
            try:
                verify_log(bad)
            except ValueError:
                continue
            raise ValueError("Incomplete or untrusted axiom list accepted")

        original = (work / "AcceptTable.lean").read_text()
        check(original.count("51,50,49,48,48") == 1, "Changed table representation")
        (work / "Altered.lean").write_text(original.replace("51,50,49,48,48", "51,50,49,49,48"))
        bad = subprocess.run([*command, "Altered.lean"], env=env, cwd=work, capture_output=True, text=True)
        diagnostic = bad.stdout + bad.stderr
        check(bad.returncode != 0 and "tactic 'decide' proved" in diagnostic
              and "is false" in diagnostic and "published 8" in diagnostic,
              "The changed table was not rejected for the expected reason")
        print("The changed eighth row was rejected. Missing and untrusted axiom reports rejected.", flush=True)
        subprocess.run([sys.executable, "-IBS", "pairs.py"], cwd=work, env=env, check=True)
    end, spent = clock()
    print(f"Checked 255, 247, 244. Child CPU {spent-cpu:.3f} s. Elapsed {end-start:.3f} s.")


if __name__ == "__main__":
    main()
