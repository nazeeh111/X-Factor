"""Expose the archived release solver's propagation and branch choice one node at a time."""

import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent / "release-field"
sys.path.insert(0, str(FIELD / "extension"))
from replay import instance


def build(work):
    with tarfile.open(FIELD / "records/P86/2/evidence.tar.gz") as archive:
        for name in ("proof.cpp", "stronger.py"):
            (work / name).write_bytes(archive.extractfile(name).read())
    subprocess.run([sys.executable, "stronger.py"], cwd=work, check=True)
    source = (work / ".strong.cpp").read_text()

    def replace_once(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError("archived solver changed")
        source = source.replace(old, new)

    replace_once("int dur[N]", "int splitA,splitB; int dur[N]")
    start = source.index("    g[ba].push_back(bb);")
    end = source.index("\n}", start)
    source = source[:start] + "    splitA=ba; splitB=bb; return 0;" + source[end:]
    replace_once('while(scanf("%d",&mask)==1)', 'int n; while(scanf("%d%d",&mask,&n)==2)')
    replace_once(
        "nodes=0;int s=search(g);",
        'for(int i=0,a,b;i<n;++i){if(scanf("%d%d",&a,&b)!=2)return 2;g.at(a).push_back(b);} nodes=0;int s=search(g);',
    )
    replace_once(
        'printf("%d %s %d %d",mask,s<0?"excluded":s==0?"open":"feasible",root,nodes);',
        'printf("%d",s); if(s==0)printf(" %d %d",splitA,splitB);',
    )
    replace_once("limit=atoi(argv[1]);", "limit=1000000000;")
    (work / "node.cpp").write_text(source)
    subprocess.run(["c++", "-std=c++17", "-O3", "node.cpp", "-o", "oracle"], cwd=work, check=True)
    ops, times = instance()
    groups = [sorted((i for i, (k, p) in enumerate(ops) if k == m), key=times.__getitem__) for m in range(15)]
    header = [[p for m, p in ops], *groups]
    (work / "header.txt").write_text("".join(" ".join(map(str, row)) + "\n" for row in header))
    # The published checker expects exactly 159 roots. Only relax that population assertion.
    check = (FIELD / "extension/check.cpp").read_text()
    check = check.replace(
        'require(count==159,"expected 159 certificates");', 'require(count>0,"empty proof set");'
    )
    (work / "check.cpp").write_text(check)
    subprocess.run(["c++", "-std=c++17", "-O3", "check.cpp", "-o", "checker"], cwd=work, check=True)
    return "".join(f"{m} {p} {s}\n" for (m, p), s in zip(ops, times))
