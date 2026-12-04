"""Check a compiled Rust verifier against four post-deadline reference counts."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess


def fields(line):
    return dict(token.split("=", 1) for token in line.split() if "=" in token)


def check_report(report, expected):
    by_size = {}
    witnesses = {}
    baseline = None
    controls = None
    for line in report.splitlines():
        if line.startswith("triples="):
            baseline = fields(line)
        elif line.startswith("all\t"):
            _, swap_size, attempted, excluded, legal, minimum, _, improved, _ = line.split("\t")
            by_size[swap_size] = (int(attempted), int(excluded), int(legal), minimum, int(improved))
        elif line.startswith("witness "):
            witness = fields(line)
            witnesses[witness["swap_size"]] = witness
        elif line.startswith("control_label_reversal="):
            controls = fields(line)
    if baseline is None or baseline.get("baseline_uncovered") != expected["baseline_uncovered"] or baseline.get("baseline_recount") != "pass":
        raise ValueError(f"unexpected uncovered baseline or recount: {baseline}")
    if controls != {"control_label_reversal": "pass", "control_row_reversal": "pass", "control_scope": "full_row_histograms_and_counts"}:
        raise ValueError(f"missing or incomplete permutation controls: {controls}")
    for size, prefix in [("1", "one"), ("2", "two")]:
        legal = int(expected[f"{prefix}_admissible"])
        minimum = expected[f"{prefix}_minimum"]
        if by_size.get(size) != (legal, 0, legal, minimum, 0):
            raise ValueError(f"unexpected exact size {size} summary: {by_size.get(size)}")
        witness = witnesses.get(size, {})
        if witness.get("uncovered") != minimum or witness.get("recount") != "pass":
            raise ValueError(f"unexpected exact size {size} witness: {witness}")
    combined_legal = int(expected["one_admissible"]) + int(expected["two_admissible"])
    combined_minimum = str(min(int(expected["one_minimum"]), int(expected["two_minimum"])))
    if by_size.get("1-or-2") != (combined_legal, 0, combined_legal, combined_minimum, 0):
        raise ValueError(f"unexpected combined summary: {by_size.get('1-or-2')}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verifier", type=Path)
    parser.add_argument("inputs", type=Path, nargs="?", default=Path(__file__).resolve().parents[1] / "serial/families")
    parser.add_argument("--expected", type=Path, default=Path(__file__).resolve().with_name("expected-neighborhood.tsv"))
    args = parser.parse_args()
    verifier = args.verifier.resolve()
    subprocess.run([verifier, "--self-test"], check=True)
    with args.expected.open(newline="") as table:
        expected = list(csv.DictReader(table, delimiter="\t"))
    if len(expected) != 4 or len({row["sha256"] for row in expected}) != 4:
        raise ValueError("require four distinct expected input records")
    indexed = {hashlib.sha256(path.read_bytes()).hexdigest(): path for path in args.inputs.glob("*.txt")}
    for record in expected:
        digest = record["sha256"]
        if digest not in indexed:
            raise ValueError(f"missing pinned family with SHA-256 {digest}")
        path = indexed[digest]
        report = subprocess.check_output([verifier, "85", "24", path, "--controls"], text=True)
        try:
            check_report(report, record)
        except ValueError as error:
            raise ValueError(f"{digest}: {error}") from error
        print(f"{digest}: exact minima, admissible counts, witness recounts and both controls passed", flush=True)


if __name__ == "__main__":
    main()
