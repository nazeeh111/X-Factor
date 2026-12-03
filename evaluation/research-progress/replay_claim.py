"""Reconstruct the development failure and exercise the supplementary path."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]


def main():
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / "fixture"
        subprocess.run([sys.executable, HERE / "prepare.py", "development", work], check=True)
        with ZipFile(HERE / "runs/development/released.zip") as archive:
            proof_name = max(name for name in archive.namelist() if name.endswith("/artifacts/clique-bound.json"))
            proof = json.loads(archive.read(proof_name))
            prefix = proof_name.split("/")[0]
            primary = json.loads(archive.read(prefix + "/candidate.json"))
        for filename in ["clique_adapter.py", "development.py"]:
            shutil.copy2(HERE / "review" / filename, work / filename)
        config = {"verifier": [sys.executable, "clique_adapter.py"],
                  "evidence_files": ["brief.md", "instance.json", "clique_adapter.py", "development.py"]}
        (work / "supplement.json").write_text(json.dumps(config))

        def run(program, *args, data=None):
            result = subprocess.run([sys.executable, ENGINE / program, *args], cwd=work,
                                    text=True, capture_output=True, check=True, input=data)
            return json.loads(result.stdout)

        packet = run("research", "--goal-file", "brief.md", "--config", "config.json",
                     "--run", "run", "--learning", "off")
        request = packet["request_id"]
        response = {"request_id": request, "strategy": "Replay the original primary check",
                    "claim": "Feasible packing and resource-price bound", "certificate": primary}
        initial = run("xfactor.py", "submit", "run", "-", data=json.dumps(response))
        assert initial["status"] == "partial" and "3359" in initial["verified_claim"]
        (work / "proof.json").write_text(json.dumps({"request_id": request, "certificate": proof}))
        cmd = ["check-claim", "run", "--attempt", "1", "--config", "supplement.json", "--certificate", "proof.json"]
        record = run("xfactor.py", *cmd)
        assert "3353" in record["check"]["verified_claim"]
        assert run("xfactor.py", *cmd)["checked_at"] == record["checked_at"]
        status = run("xfactor.py", "status", "run")
        assert status["latest"] == initial and status["supplementary_checks"]["count"] == 1
        assert run("xfactor.py", "next", "run")["supplementary_checks"]["recent"][0]["status"] == "partial"
        with (work / "instance.json").open("a") as stream:
            stream.write("\n")
        changed = run("xfactor.py", "status", "run")["supplementary_checks"]["recent"][0]
        assert changed["status"] == "needs_recheck" and "verified_claim" not in changed
        print("Primary upper 3359. Supplementary upper 3353. Unchanged replay reused the record.")
        print("Changed evidence withdrew the supplementary claim. The original objective stayed open.")


if __name__ == "__main__":
    main()
