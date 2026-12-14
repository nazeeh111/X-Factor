"""Rebuild and run with unique temporary executables in the caller's working directory."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def build(cleanup, name, sanitize=False):
    fd, filename = tempfile.mkstemp(prefix=".cube-" + name + "-", dir=Path.cwd())
    os.close(fd)
    output = Path(filename)
    cleanup.callback(output.unlink, missing_ok=True)
    flags = ["-std=c++17", "-Wall", "-Wextra", "-O3"]
    if sanitize:
        flags += ["-O2", "-fsanitize=undefined", "-fno-sanitize-recover=undefined"]
    subprocess.run([os.environ.get("CXX", "c++"), *flags, ROOT / (name + ".cpp"), "-o", output],
                   check=True)
    return output


def proof(exe, section, start=None, stop=None):
    cmd = [exe, section]
    if start is not None:
        cmd.append(str(start))
    if stop is not None:
        require(start is not None, "specify the interval start before its end")
        cmd.append(str(stop))
    seen, status, active = {}, None, None
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as child:
        for line in child.stdout:
            print(line, end="", flush=True)
            match = re.fullmatch(r"(FULL|PARTIAL) section=(balanced|large) range=\[(\d+),(\d+)\) "
                                 r"total=(\d+) entered=(\d+) cpu=\S+\n", line)
            if match:
                require(status is None and match[2] == section, "wrong section or duplicate summary")
                status = match[1]
                first, last, total, active = map(int, match.groups()[2:])
                require(first == (start or 0) and last == (total if stop is None else min(total, stop))
                        and 0 <= first < last <= total, "coverage mismatch")
                require((status == "FULL") == (first == 0 and last == total), "coverage label")
            match = re.fullmatch(r"v=(111|112) exterior=(\d+) survivors 220\.\.222 (\d+) (\d+) (\d+)\n", line)
            if match:
                v, count, *survivors = map(int, match.groups())
                require(status and v not in seen, "duplicate or premature verdict")
                require(count >= survivors[0] >= survivors[1] >= survivors[2], "inconsistent survivors")
                seen[v] = (count, survivors)
        require(child.wait() == 0, "exclusion search failed")
    require(set(seen) == ({112} if section == "balanced" else {111, 112}), "missing verdict")
    if status == "PARTIAL":
        print("Partial interval complete. No full-section conclusion.")
        return
    require(status == "FULL" and active, "empty full search")
    require(seen[112][1][-1] == 0, "unresolved at 222 edges")
    print("Complete 112-vertex section", section)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["small", "controls", "balanced", "large", "proof", "all"])
    parser.add_argument("start", type=int, nargs="?")
    parser.add_argument("stop", type=int, nargs="?")
    args = parser.parse_args()
    if args.start is not None and args.task not in ("balanced", "large"):
        parser.error("intervals are available only for a single section")
    with ExitStack() as cleanup:
        if args.task in ("small", "controls", "all"):
            subprocess.run([sys.executable, "-IBS", ROOT / "reductions.py"], check=True)
            exe = build(cleanup, "controls", sanitize=True)
            subprocess.run([exe, "small"], check=True)
            if args.task != "small":
                exe = build(cleanup, "controls")
                subprocess.run([exe], check=True)
        if args.task in ("proof", "all", "balanced", "large"):
            exe = build(cleanup, "verify")
            if args.task in ("proof", "all"):
                for section in ("balanced", "large"):
                    proof(exe, section)
                print("Both 112-vertex exclusions complete. The earlier size bounds are separate premises.")
            else:
                proof(exe, args.task, args.start, args.stop)


if __name__ == "__main__":
    main()
