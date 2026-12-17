"""Regenerate the independent reconstructions and exercise the shortcut controls."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("cases","review"):
            for f in (HERE.parent/name).iterdir():
                if f.is_file() and f.suffix in {".txt",".json",".py"} and f.name != "run.py":
                    shutil.copy2(f,folder/f.name)
        shutil.copy2(HERE.parent/"freeze.json",folder/"freeze.json")
        for script,expected in (("reconstruct_ab","before_ab.txt"), ("reconstruct_c","before_c.txt"),
                                ("shortcuts","shortcuts.json"), ("challenge","challenge.log"),
                                ("diagnostics","diagnostics.log")):
            output=subprocess.check_output([sys.executable,"-B","-S",script+".py"],cwd=folder)
            ref=(HERE/expected).read_bytes()
            if (json.loads(output)!=json.loads(ref) if expected.endswith(".json") else output.strip()!=ref.strip()):
                raise ValueError(f"Control changed for {script}")
            if expected.endswith((".txt",".json")):
                (folder/expected).write_bytes(output)
            print("Repeated",script,flush=True)


if __name__=="__main__":
    main()
