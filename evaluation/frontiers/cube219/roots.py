"""Export the primary 6-face representatives and independently check their orbit totals."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import runpy
import subprocess

ROOT = Path(__file__).resolve().parent
GENERATOR = "25cf4336cad89e2cf6d82b242d8029d01a6f30665eacb3f21bbdec8c0e8ab1f7"
EXPORT = r"""
int main(){
    init();
    face_table();
    catalog();
    collect::extend();
    for(int n=28;n<=32;n++)for(U mask:six[n])cout<<"Mask "<<n<<" "<<mask<<"\n";
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=ROOT.parent / "cube221")
    parser.add_argument("--prior", type=Path, default=ROOT.parent / "cube220")
    args = parser.parse_args()
    job = runpy.run_path(str(ROOT / "replay.py"))
    require = job["require"]
    base, prior = args.base.resolve(), args.prior.resolve()
    job["headers"](base, prior)
    generator = ROOT / "catalogue.cpp"
    require(job["digest"](generator) == GENERATOR, "unexpected primary generator")
    parts = generator.read_text().split("\nint main(int argc,char**argv){")
    require(len(parts) == 2, "missing primary entry point")
    source = parts[0] + EXPORT
    compiler = os.environ.get("CXX", "c++")
    with ExitStack() as cleanup:
        exporter = job["temporary"](cleanup, "export")
        source = source.replace('#include "small.hpp"', '#include <small.hpp>')
        subprocess.run([compiler, "-std=c++17", "-O3", "-I", base, "-x", "c++", "-", "-o", exporter],
                       input=source.encode(), check=True)
        out = subprocess.run([exporter], check=True, stdout=subprocess.PIPE).stdout
        rows = [x[5:] for x in out.splitlines(keepends=True) if x.startswith(b"Mask ")]
        require(len(rows) == 21935, "incorrect exported representative count")
        checker = job["temporary"](cleanup, "orbits")
        subprocess.run([compiler, "-std=c++17", "-O3", "-Wall", "-Wextra", ROOT / "roots.cpp",
                        "-o", checker], check=True)
        subprocess.run([checker], input=b"".join(rows), check=True)
        n, mask = map(int, rows[0].split())
        labels = [i for i in range(64) if mask >> i & 1]
        translated = max(sum(1 << (x ^ shift) for x in labels) for shift in range(64))
        require(translated > mask, "inactive translation control")
        for bad, reason in [(rows[0] * 2, b"duplicate or low Q6 class"),
                            (f"{n} {translated}\n".encode(), b"Q6 representative is not minimal")]:
            child = subprocess.run([checker], input=bad, capture_output=True)
            require(child.returncode == 1 and reason in child.stderr, "damaged class list accepted")
        print("Duplicate and nonminimal representatives rejected.")


if __name__ == "__main__":
    main()
