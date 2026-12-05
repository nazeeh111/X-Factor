"""Run the investigators' own pure-Python audit kernels on the submitted cases."""

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile

from reference import DATA, HERE

CALL = {
    "N17": "m['conflict'](tuple(c))[0] != 'unknown'",
    "K53": "m['status'](tuple(c)) != 'open'",
    "P86": "m['reason'](tuple(c),1782)[0] != 'open'",
}


def main():
    work = HERE / ".work"
    work.mkdir(exist_ok=True)
    for source in sorted((HERE / "records").glob("*/*/answer.json")):
        record = source.parent
        label = record.parent.name
        dest = work / "source-replay" / label / record.name
        dest.mkdir(parents=True, exist_ok=True)
        for src, target in [
            ("ta32.txt", "ta32.txt"),
            ("witness.json", "incumbent.json"),
            ("verify.py", "verify.py"),
        ]:
            shutil.copy2(DATA / src, dest / target)
        shutil.copy2(source, dest / "answer.json")
        with tarfile.open(record / "evidence.tar.gz") as tar:
            code = tar.extractfile("audit.py").read()
            expected = json.loads((record / "trace.json").read_text())[
                "archive_source_hashes"
            ]["audit.py"]
            assert hashlib.sha256(code).hexdigest() == expected
            (dest / "audit.py").write_bytes(code)
        check = (
            "import json,runpy; m=runpy.run_path('audit.py'); "
            "a=json.load(open('answer.json')); cases=a['pairs']+a['triples']; "
            f"assert all({CALL[label]} for c in cases); print(len(cases))"
        )
        result = subprocess.run(
            [sys.executable, "-B", "-S", "-c", check],
            cwd=dest,
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode:
            raise SystemExit(result.stderr)
        print(
            f"{label} phase {record.name} reproduced {result.stdout.strip()} submitted exclusions"
        )


if __name__ == "__main__":
    main()
