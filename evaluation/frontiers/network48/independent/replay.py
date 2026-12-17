"""Independent 48-vertex checks and the archived 41-vertex construction."""
from collections import Counter, deque
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def require(value, message):
    if not value:
        raise ValueError(message)


def witness():
    links = (HERE.parents[1]/"limits/engineering/ports.txt").read_text().splitlines()
    adj = [set() for _ in range(41)]
    for row in links:
        a, b = map(int, row.split())
        require(0 <= a < b < 41 and b not in adj[a], "Not a simple edge list")
        adj[a].add(b)
        adj[b].add(a)
    require(all(len(x) == 4 for x in adj), "Wrong degree")
    pairs = Counter()
    for start in range(41):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        pairs.update(distance[v] for v in range(start+1, 41))
    require(pairs == {1: 82, 2: 243, 3: 495}, "41-vertex distances changed")
    print("41 vertices, unordered pairs by distance", dict(pairs), flush=True)


def compute(exe, *args):
    result = subprocess.run([exe, *args], check=True, text=True, stdout=subprocess.PIPE)
    print(result.stdout, end="", flush=True)
    return result.stdout.splitlines()


def main(temp):
    witness()
    python = [sys.executable, "-IBS"]
    subprocess.run([*python, HERE/"symmetry.py"], check=True)

    def build(name):
        exe = temp/name
        subprocess.run(["c++", "-std=c++17", "-O3", "-UNDEBUG", HERE/(name+".cpp"), "-o", exe], check=True)
        return exe

    repeats = build("certify")
    for mode in ([], ["--labelled"]):
        control = subprocess.run([repeats, "--relax", *mode], check=True, stdout=subprocess.PIPE)
        subprocess.run([*python, HERE/"control.py"], check=True, input=control.stdout)
    rows = compute(repeats)
    require([list(map(int, row.split())) for row in rows[1:]] == [
        [2, 272, 225, 215, 3208, 9024, 808, 0, 0],
        [3, 2566, 2067, 454, 3074, 3344, 136, 0, 0],
        [4, 3976, 2200, 4, 8, 16, 0, 0, 0],
    ], "Repeat search incomplete")
    five, = compute(build("five"))
    require(five.endswith("visited 8942400 capacity 3697476 local 579 survivors 0"),
            "Five-mark search incomplete")
    rows = compute(build("four"))
    require(len(rows) == 9, "Missing four-mark families")
    for i, line in enumerate(rows):
        label, results = line.split(" counts ")
        require(label.startswith(f"kind {i} idx 1296 cpu "), "Partial four-mark family")
        counts = list(map(int, results.split()))
        require(len(counts) == 9 and counts[0] == 864+i*1296 and
                counts[1] == 10929600+i*13771296 and counts[-1] == 0,
                "Four-mark search incomplete")
    print("All three exclusions passed under the written reductions.")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        main(Path(temp))
