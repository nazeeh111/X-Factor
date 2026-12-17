"""Verify input coverage, per-source replay integrity and the reported sample scope.

Standard library only. No imports of submitted code. Run after replay.py and shooting.py.
"""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from time import process_time, monotonic
import sys
import re
import json


HERE = Path(__file__).resolve().parent
PACKET = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/"follow-review/engineering"
RESULTS = Path(sys.argv[2]) if len(sys.argv)>2 else HERE
GROUPS = [(1,15),(2,17),(3,13),(4,7),(5,10),(6,19),(8,14),(9,20),(11,18),(12,16)]
A = ("1.033632282409","1.033632282410","5.680851854246","5.680851854247")
B = A[:3]+("5.680851854248",)
C = ("1.033632282409018","1.033632282409019","5.680851854246942","5.680851854246943")
D = ("1.03363228240901830","1.03363228240901831","5.68085185424694251","5.68085185424694252")
E = ("1.033632","1.033633","5.680851","5.680854")
E8 = ("1.0336","1.0337","5.6805","5.6813")
BRACKETS = {4:B,5:C,6:D,12:E}
TARGET = (0,1,1,2,2)


def require(test, note):
    if not test:
        raise ArithmeticError(note)


def checks():
    # Uniform reserves and identities used in the reports.
    floor = F(2,5)**3
    dd = lambda n: F(1, ((2*n-1)*(2*n-3))**2)
    require(floor-6400*dd(16)>F(1,20) and floor-6400*dd(20)>F(3,50), "01 02")
    require(floor-6400*dd(10)>0, "02 coarse")
    require(floor-12800*dd(20)==F(15057992,260281125) and floor-12800*dd(14)>0, "03")
    require((4*16**2-1)*(4*15**2-1)==919677, "04 normalization")
    require(F(1,32)-F(1,1000)-F(6400,919677)>F(1,50), "04")
    require(6400*dd(26)==F(6400,6245001)<F(1,32)<floor, "05")
    require(floor-6400*dd(24)==F(1399432,22366125)>0, "06")
    require(6400*dd(15)<F(4,125)==floor/2 and 6400*dd(21)<F(1,40)<floor/2, "08")
    require(6400*dd(20)<floor/10 and 1/floor-1-F(9,5)==F(513,40)<13, "09")
    require(floor>F(1,16)>12800*dd(16)>12800*dd(22), "11")
    require(floor-F(25,192)*(F(2,5)+F(3,40))==F(413,192000)>0, "12")
    require(F(4,3)*400/8**4==F(25,192)<3*F(2,5)**2,"12 monotonicity")
    print("All stated reserve inequalities checked on the primary and control sizes.")


def pivot_rows(first, output, coarse=False):
    # Normalize reported index lists and full pivot strings to one-based
    # indices. The 23 auxiliary negative pivots are suppressed for 05.
    ends = E8 if coarse else BRACKETS.get(first,A)
    if first == 1:
        output = output.split("n=20")[1]
    if first == 8:
        output = output.split("Coarser diagnostic")[0]
    for k,x in enumerate(ends+("20",)):
        parts = output.splitlines()
        prefix = (["20"] if first==2 else ["8" if coarse else "32"] if first==12 else []) + [x]
        row, = [line for line in parts if line.split()[:len(prefix)] == prefix]
        if first in (3,6,8,11):
            width = {3:20,6:24,8:25,11:22}[first]
            signs = re.findall(r"[+-]{"+str(width)+r"}",row)
            a,b = [[i+1 for i,sign in enumerate(word) if sign=="-"] for word in signs]
        else:
            blocks = re.findall(r"[\[(]([0-9, ]*)[\])]",row)
            a,b = [[int(t)+int(first in (2,9)) for t in re.findall(r"\d+", block)] for block in blocks]
            if first==5:
                b = [v-23 for v in b]
        # Both outer counts and precise locations are checked.
        require(len(a)==len(b)==TARGET[k], ("inertia",first,x,a,b))
        expected = [[],[13],[1],[1,18],[1,2]]
        if first==4:
            expected[3]=[1,16]
        if first==5:
            expected[1],expected[3]=[15],[1,19]
        if first==6:
            expected[1],expected[3]=[17],[1,21]
        if first==12:
            expected = ([[],[16],[14],[14,16],[9,15]] if coarse else
                        [[],[64],[56],[56,64],[40,63]])
        other = expected[k]
        if first==3 and k==3:
            other = [1,17]
        if first==12 and coarse and k==4:
            other = [9,13]
        require(a==expected[k] and b==other, ("pivot locations",first,x,a,b))


def audit():
    mfile = PACKET.with_name("engineering-evidence.json")
    rows = json.loads((RESULTS/"replay.json").read_text())
    manifest = json.loads(mfile.read_bytes())
    digest = lambda p: sha256(p.read_bytes()).hexdigest()
    require(digest(mfile)==rows["manifest_sha256"]=="cab7a9a2dc0736b86f79024b80250ab3b38a7a3f38abb5e198aa4983d3f16ddc","manifest")
    require(digest(HERE/"SAFETY.md")==rows["safety_sha256"]=="d6c5d81e156bc92b4771dd016a72e64c2680d6b165d2344564e76b671613b031","safety")
    require(manifest=={str(p.relative_to(PACKET)): digest(p) for p in PACKET.rglob("*") if p.is_file()}, "changed inputs")
    runs = rows["runs"]
    require(len(manifest)==81 and len(runs)==40 and all(r["status"]==0 and not r["stderr"] for r in runs), "source execution")
    require({r["label"]+"/"+r["source"]:r["sha256"] for r in runs}=={k:v for k,v in manifest.items() if k.endswith(".py")}, "coverage")
    require({tuple(g) for g in rows["groups"].values()}=={(f"paper-{i:02d}",f"paper-{j:02d}") for i,j in GROUPS}, "duplicates")
    for key in ("user","system"):
        require(abs(sum(row[key+"_s"] for row in runs)-rows["child_"+key+"_s"])<0.0001,"timing")
    meter = json.loads((RESULTS/"independent-meter.json").read_text())
    require(meter["question_sha256"]==manifest["support/question.md"],"different independent input")
    require(meter["checker_sha256"]==digest(HERE/"shooting.py") and meter["status"]==0,"independent run")
    report = (RESULTS/"shooting.txt").read_text().splitlines()
    require("h 1 strict lower bound after removing q^ 1 in 10^-6 units 4822790127" in report, "strict convexity")
    require("majorant integral 938641/6125 < 154" in report, "series majorant")
    require("two sign changes between checking points, each in width 10^-17" in report, "independent completion")
    measured = {}
    for row in report:
        if " enclosed by " in row:
            s,_,sgn,_,_,lo,hi,_,_ = row.split()
            require(int(hi)-int(lo)==3 and int(lo)*int(sgn)>0 and int(hi)*int(sgn)>0,"rounded interval")
            measured[s]=int(sgn)
    require(len(measured)==27, "evaluation coverage")
    for first,second in GROUPS:
        endpoints = BRACKETS.get(first,A)
        x,y,z,w = map(F,endpoints)
        l1,h1,l2,h2 = map(F,D)
        require(0<x<=l1<h1<=y<z<=l2<h2<=w<20 and max(y-x,w-z)<F(1,100),"nesting or width")
        require(tuple(measured[k] for k in endpoints+("20",))==(1,-1,-1,1,1),"independent signs")
        for ix in (first,second):
            label = f"paper-{ix:02d}"
            raw = (PACKET/label/"report.md").read_text()
            require(all(k in raw for k in endpoints),"endpoints missing from report")
            main, = [r for r in runs if r["label"]==label and r["source"] in ("evidence/solve.py","evidence/check.py","evidence/certify.py")]
            pivot_rows(first, main["stdout"])
            if first==12:
                pivot_rows(first, main["stdout"], True)
        print("labels",first,second,"bracket widths",y-x,w-z)
    require(tuple(measured[k] for k in E8)==(1,-1,-1,1), "coarse signs")
    require(F(E8[1])-F(E8[0])==F(1,10000) and F(E8[3])-F(E8[2])==F(8,10000),"coarse widths")
    print("All packet hashes, 40 source replays, duplicate groups, 110 primary pairs of pivot lists, endpoint coverage and bracket nesting checked.")


if __name__=="__main__":
    cpu = process_time()
    wall = monotonic()
    checks()
    audit()
    print("CPU seconds", process_time()-cpu, "wall seconds",monotonic()-wall)
