"""Create a fresh participant directory without exposing archived submissions."""
import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("development", "transfer", "frontier", "sorting"))
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    case = ROOT / args.case
    required = {
        "frontier": ["TASK.md", "verify_q8.py", "q8-incumbent.json", "SHA256SUMS", "INCUMBENT-LICENSE"],
        "sorting": ["TASK.md", "verify.py", "baseline.json", "SHA256SUMS", "LICENSE-SorterHunter", "SOURCES.md"],
    }.get(args.case, ["brief.md", "verify.py", "instance.json", "incumbent.json", "baseline-bound.json"])
    adapter = case / "adapter.py" if (case / "adapter.py").is_file() else ROOT / "adapter.py"
    evidence = [*required[:3], "adapter.py"]
    args.destination.mkdir(parents=True, exist_ok=False)
    for path in [*(case / name for name in required), adapter, ROOT / "trial.py"]:
        shutil.copy2(path, args.destination / path.name)
    config = {"verifier": ["python3", "adapter.py"], "evidence_files": sorted(evidence), "memory": False}
    (args.destination / "config.json").write_text(json.dumps(config, indent=2) + "\n")


if __name__ == "__main__":
    main()
