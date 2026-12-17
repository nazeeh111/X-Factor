"""Verify the finite inequality directly from the subdivisions, without the discovery algorithm."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def read_records(name):
    return [json.loads(x) for x in (HERE/name).read_bytes().splitlines()]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def records():
    data = read_records("cells.jsonl")
    require(len(data)==24, "Expected every depth from 1 through 24")
    for q, row in enumerate(data, 1):
        require(all(type(row[k]) is int for k in ("q","size","nodes","depth","cells","ordinary","strict")),
                "Nonintegral count")
        require(row["q"] == q and row["cells"] == row["ordinary"] + row["strict"]
                and row["nodes"] == 2*row["cells"]-1 and row["ordinary"] == 1
                and 1 <= row["nodes"] <= 1_000_000 and 0 < row["size"] <= 16_000_000
                and 0 <= row["depth"] <= 512 and 0 < row["search"] < 480
                and 0 < row["verify"] < 240, "Invalid depth record")
    return data


def original_checker():
    with gzip.open(HERE/"reviewed.cpp.gz", "rb") as f:
        source = f.read(100000)
    require(digest(source) == "ea400d74e1bf7f61ab99cec290fec5260ae6c6bd761c93fc77989bbc88aad018",
            "Changed historical checker")
    return source


def independent():
    """Run the sealed audit against the exact revision it challenged."""
    source = HERE/"review"
    manifest = (source/"SHA256SUMS").read_bytes()
    require(digest(manifest) == "c18625043c55e92e1b52df27624bd142d534d7fd98d160140b6c0129624419b3",
            "Changed review")
    with TemporaryDirectory() as folder:
        work = Path(folder).resolve()
        for line in manifest.decode().splitlines():
            key, name = line.split("  ", 1)
            raw = (source/name).read_bytes()
            require(digest(raw)==key, "Changed review file "+name)
            (work/name).write_bytes(raw)
        (work/"verify.cpp").write_bytes(original_checker())
        (work/"cells.jsonl").write_bytes((HERE/"cells.jsonl").read_bytes())
        (work/"proofs").mkdir()
        for r in records():
            name = f'{r["q"]}.proof.gz'
            (work/"proofs"/name).write_bytes((HERE/"proofs"/name).read_bytes())
        subprocess.run([sys.executable,"-IBS",work/"verify.py",work],
                       cwd=work, check=True, stdin=subprocess.DEVNULL)


def costs(data):
    sources = {"verify":digest(original_checker()), "prove":digest((HERE/"prove.cpp").read_bytes())}
    require(digest((HERE/"verify.cpp").read_bytes()) == "37a6989886ec13280f14cfb3f47d3eeed6f4da34cf245a6421e6ab7709f52347",
            "Changed verifier after coordinate checks")
    pilot = (HERE/"pilot.txt").read_text()
    for r in data[:14]:
        q = r["q"]
        for mark, prefix in (
                ("search",f'q {q} nodes {r["nodes"]} depth {r["depth"]} CPU '),
                ("verify",f'Verified q {q} base {r["ordinary"]} strict {r["strict"]} sum {r["cells"]} CPU ')):
            lines = [line for line in pilot.splitlines() if line.startswith(prefix)]
            require(len(lines)==1 and float(lines[0][len(prefix):])==r[mark], "Pilot mismatch")
    timing = read_records("timings.jsonl")
    plan = [(r, task) for r in data[14:] for task in ("prove", "verify")]
    for (r, task), t in zip(plan,timing,strict=True):
        q = r["q"]
        limit = 480 if task=="prove" else 240
        inner = r["search" if task=="prove" else "verify"]
        require(t["task"]==task and t["q"]==q and t["size"]==r["size"] and t["proof"]==r["sha256"]
                and t["source"]==sources[task] and t["exit"]==0
                and 0<t["elapsed"]<float("inf") and inner<=t["cpu"]+.002 and t["cpu"]<=t["cap"]==limit
                and t["argv"]==["./"+task,str(q),str(q)]+(["1000000"] if task=="prove" else []),
                "Incomplete or altered timing record")


def restore(row, root):
    q = row["q"]
    with gzip.open(HERE/"proofs"/f"{q}.proof.gz","rb") as f:
        tree = f.read(row["size"]+1)
    require(len(tree)==row["size"] and digest(tree)==row["sha256"], "Wrong subdivision")
    # Preorder over full binary trees. Verify the shape without reading any geometry.
    stack = [0]
    cuts = leaves = height = 0
    for token in tree.splitlines():
        require(stack, "Extra record")
        level = stack.pop()
        height = max(height,level)
        if token==b".":
            leaves += 1
        else:
            require(re.fullmatch(rb"[0-9]+ [0-9]+ [01] [0-9]+", token), "Invalid plane")
            cuts += 1
            stack.extend([level+1]*2)
    require(not stack and leaves==row["cells"] and cuts+leaves==row["nodes"] and height==row["depth"],
            "Incorrect tree shape")
    (root/f"{q}.proof").write_bytes(tree)
    return tree


def build(root, name, sanitize=False):
    flags = ["-std=c++17","-O3","-Wall","-Wextra","-pedantic"]
    if sanitize:
        flags += ["-fsanitize=undefined","-fno-sanitize-recover=all"]
    subprocess.run(["c++", *flags, str(HERE/(name+".cpp")), "-o", root/name],
                   cwd=root, check=True, stdin=subprocess.DEVNULL)


def run(root, *args, error=None):
    p = subprocess.run([root/args[0], *map(str,args[1:])], cwd=root, text=True, capture_output=True,
                       stdin=subprocess.DEVNULL)
    if error is not None:
        require(p.returncode==1 and error in p.stderr and not p.stdout,
                ("Unexpected control result", error, p.stderr[:200]))
    elif p.returncode:
        raise ValueError((args,p.returncode,p.stderr[-500:]))
    return p.stdout


def check(root, row):
    q = row["q"]
    out = run(root,"verify",q,q).split()
    require(out[:-1] == ["Verified","q",str(q),"base",str(row["ordinary"]),"strict",str(row["strict"]),
                         "sum",str(row["cells"]),"CPU"], "Wrong depth or leaf counts")
    return float(out[-1])


def adverse(root, data, sanitize):
    build(root, "payments", sanitize)
    restore(data[0], root)
    require(run(root,"payments",1,1).startswith("Payment controls passed\nVerified q 1 "), "Payment tests")
    tree = restore(data[1], root)
    check(root, data[1])
    for wrong, msg in (
            (tree[:-2],"Missing leaf"),
            (tree+b".\n","Extra input"),
            (b".\n","Infeasible leaf"),
            (b"0 0 1 1\n.\n.\n","Invalid cut support"),
            (b"0 3 0 4\n.\n.\n","Invalid cut support"),
            (b"1 0 0 2\n.\n.\n","Cut does not divide"),
            (b"2 0 0 3\n2 0 0 3\n.\n.\n.\n","Cut does not divide")):
        (root/"2.proof").write_bytes(wrong)
        run(root,"verify",2,2,error=msg)
    restore(data[1], root)
    run(root,"verify",0,1,error="Bad depth")
    run(root,"verify",1,36,error="Bad depth")
    print("Rejected six invalid payments, seven broken proofs and two invalid depth ranges.",flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, help="Check depths starting at 1 and ending here")
    parser.add_argument("--regenerate", action="store_true", help="Also reconstruct every parameter cut")
    parser.add_argument("--sanitize", action="store_true", help="Enable undefined behavior checks in C++")
    parser.add_argument("--review", action="store_true", help="Reproduce the independent audit of the original verifier")
    args = parser.parse_args()
    if args.review:
        if args.regenerate or args.through is not None or args.sanitize:
            parser.error("--review uses the entire sealed archive and its own compiler flags")
        return independent()
    all_depths = data = records()
    costs(data)
    if args.through is not None:
        require(1<=args.through<=len(data),"Depth outside this archive")
        data = data[:args.through]
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        build(root,"verify",args.sanitize)
        adverse(root,all_depths,args.sanitize)
        if args.regenerate:
            build(root,"prove",args.sanitize)
            (root/"regen").mkdir()
        total = 0
        for r in data:
            q = r["q"]
            tree = restore(r, root)
            if args.regenerate:
                cmd = [root/"prove",str(q),str(q),"1000000"]
                subprocess.run(cmd, cwd=root/"regen",check=True,stdin=subprocess.DEVNULL)
                require((root/"regen"/f"{q}.proof").read_bytes()==tree, "Different search output")
            total += check(root,r)
            print("Checked q",q,"in",r["cells"],"cells",flush=True)
        print("All depths 1 through",len(data),"passed,",sum(r["cells"] for r in data),
              "cells,",round(total,6),"CPU seconds in the verifying loop")


if __name__=="__main__":
    main()
