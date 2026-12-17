"""Replay the new 113-vertex exclusion. Earlier exclusions are separate premises."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
PEER = HERE/"review"


def repeat(choice):
    with TemporaryDirectory() as temp:
        work = Path(temp).resolve()

        def run(*command, at=work):
            print(*(str(part) for part in command),flush=True)
            start = time.monotonic()
            subprocess.run(command,cwd=at,check=True)
            print(f"Completed in {time.monotonic()-start:.2f} seconds",flush=True)

        def build(path,extra=(),sanitize=False):
            target = work/path.stem
            flags = (["-O2","-fsanitize=undefined","-fno-sanitize-recover=all"] if sanitize else ["-O3"])
            run("c++","-std=c++17",*flags,*extra,path,"-o",target)
            return target

        run(sys.executable,"-IBS",HERE/"controls.py")
        if choice != "second":
            run(build(HERE/"differential.cpp",sanitize=True))
            if choice != "controls":
                run(build(HERE/"verify.cpp"))
        if choice != "first":
            run(build(PEER/"fast_stress.cpp",sanitize=True))
            run(build(PEER/"projection.cpp"))
            run(build(PEER/"more/diagnostic.cpp",sanitize=True))
            opposite=build(PEER/"fast_check.cpp")
            run(opposite)
            if choice != "controls":
                run(build(PEER/"generate.cpp",["-I",HERE.parent/"cube/review"]))
                run(build(PEER/"inspect_catalogue.cpp"))
                if sys.byteorder == "little":
                    # The original case hashes are machine byte order. This also
                    # checks complete intervals in the recorded second run.
                    run(sys.executable,"-IBS",PEER/"validate.py",work,at=PEER)
                run(opposite,"64","57")
        print("Replay completed",choice)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("choice",nargs="?",choices=("controls","first","second","both"),default="both")
    repeat(cli.parse_args().choice)
