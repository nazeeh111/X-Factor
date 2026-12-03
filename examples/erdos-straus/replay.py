"""Regenerate both finite witness streams and check their exact scope."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
OBJECTIVE = "https://mathworld.wolfram.com/Erdos-StrausConjecture.html"


def main():
    certificate = json.loads((HERE / "candidate_extended.json").read_text())
    packet = {"objective": OBJECTIVE, "response": {"certificate": certificate}}
    with tempfile.TemporaryDirectory(dir=HERE, ignore_cleanup_errors=True) as directory:
        work = Path(directory)
        for name in ["check.py", "check_support.py"]:
            shutil.copyfile(HERE / name, work / name)
        for program, archive, args in [
            ("generate", "witnesses.csv.gz", ["100000000"]),
            ("support_one", "support-one.csv.gz", []),
        ]:
            exe = work / program
            subprocess.run(["c++", "-O3", "-std=c++17", str(HERE / (program + ".cpp")), "-o", str(exe)], check=True)
            with subprocess.Popen([str(exe), *args], stdout=subprocess.PIPE) as producer:
                with gzip.open(work / archive, "wb") as output:
                    shutil.copyfileobj(producer.stdout, output)
                if producer.wait():
                    raise RuntimeError(f"{program} did not finish the census")
        response = json.loads(subprocess.check_output(
            [sys.executable, "-B", "check_support.py"], cwd=work, text=True, input=json.dumps(packet)))
        if response["status"] != "partial":
            raise ValueError(response)
        print(response["detail"])


if __name__ == "__main__":
    main()
