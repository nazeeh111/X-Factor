"""Recreate the tested Ta32 programs and run controlled experiments in a fresh directory."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PROOF = HERE.parent / "inversions/splits"
TREES = {
    28: "9678c8a41df7ff977f60bc480b8da25dabedccd99a886c8418580c1f8877a422",
    30: "aea01305419b5f268b06b768ef555dd9e7b82613060e2c8cb6f3ee9f2585838e",
    32: "5478620184df134346d03ecce324bc26a30c43c02412a4c6227a6b42c247c248",
}
REDUCED = "76e0d2550f07b0a90a72b6d7bf052e5a6f2cf5891ee7db11b522f06e4799b672"
SOURCES = {
    "gen0.cpp": "d176449abef2e3330a1fe4f1f52e80327a26a97c086cf891d21c3c50b18fba20",
    "ver0.cpp": "2b55d685e603bfc8f8becaf42c3f95f3e4247ca6d884360140417d379fc40dd7",
    "gen1.cpp": "9ff4587ef5a05d773dbb8e8c272af7dcad263b58dd7f7e44faf3a9a9598b5c34",
    "gen2.cpp": "504610956513512d0ee424d57ed35271d5da9aa2eb9b418f4755e0e0f4552eae",
    "ver1.cpp": "5bc9545e29a0544c52f1550055af43992151d01ffe2b7b03920e03c45bf8035c",
    "ver2.cpp": "23a8b625473080d52c7c71079389c0885070e9a3fc7d60517d8758bfd5cd973a",
    "cut.cpp": "2c4b00d8a2978465d1a5e09d20a7f546ce19d6a46bd01c309bc61a10b4d3152f",
    "tests-all.cpp": "f7fcffeefd39d40e79c912c2050438b2d6e8ab7518384976d1c92f5d23fdf19c",
    "roots.txt": "f8ef6cefd456c8f8cd26822629c549f8bd72b141e82e51a0520ded5c0d019de4",
    "input.txt": "43d24cd53512be6b0c575b98a655fa2a7410b80474bcd308b56e5e412208cd36",
}
CACHE = {
    **{k: SOURCES[k] for k in ("gen0.cpp", "ver0.cpp", "input.txt")},
    "gen1.cpp": "a8507deb7e8c540d08f94cc6f28b00aecec680558910cae8aaf9904501c56e70",
    "ver1.cpp": "f5f60e4001c14c146225ef07ad005cf26a2f8c74aa6b1805ee3be08fc2161892",
    "test37.cpp": "3bb9149df7d5cc0f88853c8a8b1219ac914d761c1f4adf67637cc3352467b732"
}


def check(path, digest):
    if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Changed " + str(path))


def stage(root):
    """Build two distinct source trees. Never execute commands read from a timing file."""
    a, b = root / "cache", root / "sets"
    for dest in (a, b):
        dest.mkdir()
        for src in ("bound.cpp", "check.cpp", "tests.cpp", "input.txt"):
            shutil.copyfile(PROOF / src, dest / src)
        for n, digest in TREES.items():
            path = PROOF / f"{n}.tree"
            check(path, digest)
            shutil.copyfile(path, dest / path.name)
    for part, dest in (("cache", a), ("sets", b), ("window", b)):
        for src in (HERE / part).iterdir():
            if src.suffix in {".py", ".cpp", ".hpp", ".inc"}:
                shutil.copyfile(src, dest / src.name)
    # Extract the root pairs in the two original certificate orders.
    rows = []
    for case in ("scheduling", "ta32"):
        lines = (HERE.parent / case / "certificate.txt").read_text().splitlines()
        rows.extend(" ".join(line.split()[:2]) + "\n" for line in lines)
    (b / "roots.txt").write_text("".join(rows))
    python(a, "cache.py")
    code = (a / "tests.cpp").read_text().replace('#include "bound.cpp"', '#include "gen0.cpp"')
    (a / "test37.cpp").write_text(code)
    for name, digest in CACHE.items():
        check(a / name, digest)
    for name in ("gen0.cpp", "ver0.cpp"):
        shutil.copyfile(a / name, b / name)
    python(b, "-c", """from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
import build, cut
for n in (1, 2):
    Path(f'gen{n}.cpp').write_text(build.generate(n==2))
    Path(f'ver{n}.cpp').write_text(build.verify(n==2))
Path('tests-all.cpp').write_text(build.controls())
Path('cut.cpp').write_text(cut.assemble())
""")
    for name, digest in SOURCES.items():
        check(b / name, digest)
    print("Restored both source trees, 309 premises and all reference trees", flush=True)
    return a, b


def python(cwd, *args):
    subprocess.run([sys.executable, "-IBS", *args], cwd=cwd, check=True)


def controls(folder):
    python(folder, "-c", """import sys
sys.path.insert(0, ".")
from run import call
for source, target in (("tests-all.cpp","tests-all"), ("ver0.cpp","ver0")):
    call("build-"+target,["c++","-O3","-std=c++17",source,"-o",target])
call("run-tests",["./tests-all","input.txt"])""")
    python(folder, "cut.py")
    python(folder, "test_parts.py", "28.tree", "controls28")
    lines = (folder / "run-tests.log").read_text()
    print(lines, end="")
    if "600 local order comparisons passed" not in lines or "10000 admissible profiles preserved" not in lines:
        raise ValueError("Insufficient local coverage")


def compare(a, b, mode):
    if mode == "cache":
        for arg in ("build", "30", "32"):
            python(a, "measure.py", arg)
    elif mode == "sets":
        python(b, "run.py", "gen", "ver", "gen:30:012210", "ver:30:012210")
        for i, method in enumerate("012210"):
            check(b / f"b30-{i}-{method}.tree", TREES[30] if method == "0" else REDUCED)
    elif mode == "controls":
        controls(b)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("stage", "controls", "cache", "sets"))
    cli.add_argument("--out", type=Path, help="Keep every file, including partial work, in a new directory")
    options = cli.parse_args()
    if options.out:
        options.out.mkdir()
        compare(*stage(options.out.resolve()), options.mode)
    else:
        with TemporaryDirectory() as folder:
            compare(*stage(Path(folder).resolve()), options.mode)


if __name__ == "__main__":
    main()
