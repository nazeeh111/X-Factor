"""Reproduce the fresh reader's solver, scoring and shortcut controls."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent


def check(path,sha):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError(f"Changed file {path.name}")


def main():
    manifest=HERE.parent/"freeze.json"
    keys=json.loads(manifest.read_bytes())["artifacts_sha256"]
    prior=json.loads((HERE/"before-opening.json").read_bytes())["sha256"]
    with TemporaryDirectory() as name:
        base=Path(name)
        audit=base/".validation"/"audit2"
        public=audit.parent/"confirmation"
        reference=base/"evaluation"/"confirmation"
        for folder in (audit,public,reference):
            folder.mkdir(parents=True)
        shutil.copy2(manifest,reference/manifest.name)
        for path,sha in keys.items():
            check(HERE.parent/"cases"/path,sha)
            shutil.copy2(HERE.parent/"cases"/path,public/path)
        for f in HERE.iterdir():
            if f.is_file() and f.name!="run.py":
                shutil.copy2(f,audit/f.name)
        for path,sha in prior.items():
            if not path.endswith(".json"):
                check(audit/path,sha)
        for stem in ("fast04","derive05","check05","derive06"):
            out=subprocess.check_output([sys.executable,"-B","-S",stem+".py"],cwd=audit)
            (audit/(stem+".log")).write_bytes(out)
            if stem+".json" in prior:
                check(audit/(stem+".json"),prior[stem+".json"])
            print("Reproduced",stem,flush=True)
        for name in ("grading_checks.py","endpoint_checks.py","tray_checks.py"):
            subprocess.run([sys.executable,"-B","-S",name],cwd=audit,check=True)


if __name__=="__main__":
    main()
