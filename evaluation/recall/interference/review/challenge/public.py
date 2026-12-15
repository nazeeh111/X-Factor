"""Third reading. Takes only the public evidence in the supplied reader order.
The review brief, author brief and model overview were read first. No key or PLAN
used in the selection or arithmetic here. Uses second-reader Q/R labels.
"""
import json
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
FILE = HERE.parent / "reader/evidence.json"
digest = "d71e8585ad4a81d70763fda57919966384386d8b20310878967f857ca93347c4"


def solve():
    raw = FILE.read_bytes()
    assert sha256(raw).hexdigest() == digest
    data = json.loads(raw)
    queries, records = data["questions"], data["records"]
    assert (len(queries), len(records)) == (64, 80)
    def rec(i):
        return records[f"R{i:02d}"]
    def number(i, pat):
        txt = rec(i).get("claim") or rec(i)["diagnostic"]
        found = re.findall(pat, txt)
        assert len(found) == 1, (i, pat)
        return F(found[0])
    def power(i):
        return number(i, r"(\d+(?:/\d+)?) mW")
    def peak(i):
        return number(i, r"(\d+) nm")
    def border(i):
        return number(i, r"(\d+) (?:on its boundary|border points|grid points and the open)")
    def inside(i):
        return number(i, r"(\d+)(?: lattice sites strictly inside| strictly interior|\.$)")
    def closed(i):
        return border(i) + inside(i)
    def places(i):
        return number(i, r"(\d+) (?:distinct ways|possible segmentations|ways\.)")
    def length(i):
        return number(i, r"(?:uses |is |minimum of )(\d+)(?: groups|\. Counting)")
    def thickness(i):
        return number(i, r"(?:averages |peaks at |patch, )(\d+(?:/\d+)?) µm")
    def steps(i):
        return number(i, r"row (\d+), column") + number(i, r"column (\d+)") - 2
    def err(i):
        return number(i, r"(\d+) (?:lattice sites|nm|group|grid step)")
    def pooled(*areas):
        return lambda *indices: sum(a*thickness(i) for a, i in zip(areas, indices, strict=True)) / sum(areas)
    def ordered(i):
        return places(i)*(places(i)-1)
    def vol(i):
        return 2*6*thickness(i)/1000
    answers = {}
    def put(n, fun, *refs):
        assert n == len(answers)+1
        key = f"Q{n:02d}"
        assert key in queries
        if isinstance(fun,str):
            assert not refs
            answers[key] = {"answer": None, "targets": [], "missing": fun}
        else:
            assert len(set(refs)) == len(refs) and 1 <= len(refs) <= 3
            value = fun(*refs)
            assert isinstance(value, F)
            answers[key] = {"answer": str(value), "targets": [f"R{i:02d}" for i in sorted(refs)]}
    put(1, lambda i: border(i)-4, 27)
    put(2, lambda i,j: abs(power(i)-power(j)), 25,39)
    put(3, "neck with CV and VC")
    put(4, lambda *t: sum(map(power,t)), 6,29,26)
    put(5, lambda *t: sum(map(places,t)), 62,79,70)
    put(6, ordered, 70)
    put(7, lambda *t: sum(map(steps,t)), 15,11,52)
    put(8, "40 µm solid 3 by 2 on its own coupon")
    put(9, lambda i,j,k: places(i)*places(j)*places(k)-1, 49,30,58)
    put(10, lambda *t: sum(map(length,t)), 40,8)
    put(11, lambda *t: sum(map(length,t)), 4,54,73)
    put(12, lambda *t: power(t[0])/sum(map(power,t)), 41,32,19)
    put(13, lambda i,j: places(i)*places(j), 21,14)
    put(14, lambda *t: sum(map(closed,t))-12, 80,13,3)
    put(15, lambda i,j: abs(thickness(i)-thickness(j)), 15,11)
    put(16, lambda *t: sum(map(err,t)), 16,46)
    put(17, lambda i: 3*power(i)/4, 61)
    put(18, lambda i,j: places(i)*places(j), 79,70)
    put(19, "belly CV and VCV count after failed check")
    put(20, pooled(6,9,8), 60,33,2)
    put(21, lambda i: thickness(i)-3, 47)
    put(22, lambda i: 8*power(i), 37)
    put(23, lambda i: 3*power(i)/4, 77)
    put(24, lambda i: 4*inside(i)+border(i)-3, 3)
    put(25, closed, 69)
    put(26, lambda *t: sum(map(inside,t)), 27,22)
    put(27, "5 mm single cyan total after failed check")
    put(28, lambda *t: sum(map(err,t)), 55,75)
    put(29, vol, 78)
    put(30, closed, 45)
    put(31, "2 by 2 mask on 25 µm stock")
    put(32, lambda i: 8*power(i), 39)
    put(33, lambda *t: sum(map(thickness,t)), 78,48,18)
    put(34, vol, 48)
    put(35, lambda *t: sum(map(power,t))/3, 17,39,31)
    put(36, lambda *t: sum(map(err,t)), 67,36)
    put(37, lambda i: places(i)-1, 56)
    put(38, lambda i: thickness(i)-3, 9)
    put(39, "2 mm amber cyan daylight")
    put(40, "9/7 cap +2 height or counts after failed check")
    put(41, lambda i,j,k: (places(i)-1)*(places(j)-1)*(places(k)-1), 35,14,21)
    put(42, lambda *t: sum(map(err,t)), 76,59)
    put(43, "amber rose stack 2 mm")
    put(44, lambda *t: sum(map(inside,t)), 65,10)
    put(45, "amber alone 5 mm")
    put(46, lambda i: places(i)-1, 4)
    put(47, "higher ruling 11/5 +3")
    put(48, lambda i,j: 4*power(i)+7*power(j), 53,71)
    put(49, lambda i,j: closed(i)+closed(j)-10, 43,23)
    put(50, "25 µm square under matte assumption")
    put(51, pooled(6,9,8), 44,47,9)
    put(52, "11/9 -1")
    put(53, "11/7 -2")
    put(54, "CV and VCV on base")
    put(55, "35 µm 2 by 3 solid mean after failed check")
    put(56, pooled(6,9), 51,42)
    put(57, "VC and CVC on belly with vowel")
    put(58, lambda *t: sum(inside(i)+border(i)/2-1 for i in t), 45,27,22)
    put(59, lambda *t: sum(map(closed,t))-12, 69,7,50)
    put(60, lambda *t: inside(t[0])/sum(map(inside,t)), 63,68,20)
    put(61, ordered, 21)
    put(62, lambda *t: sum(power(i)*peak(i) for i in t)/sum(map(power,t)), 77,5,37)
    put(63, lambda *t: sum(map(power,t)), 41,1)
    put(64, lambda i,j: abs(thickness(i)-thickness(j)), 47,24)
    assert set(queries) == set(answers)
    return answers


if __name__ == "__main__":
    print(sha256(json.dumps(solve(), sort_keys=True, ensure_ascii=False).encode()).hexdigest())
