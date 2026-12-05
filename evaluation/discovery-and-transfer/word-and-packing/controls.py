import importlib.util
import json
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

VERIFIER = Path(__file__).resolve().parent / "grade.py"
spec = importlib.util.spec_from_file_location("grade", VERIFIER)
grade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grade)


def classical_word(n):
    if n == 1:
        return "1"
    result = ""
    previous = classical_word(n - 1)
    seen = set()
    for i in range(len(previous) - n + 2):
        piece = previous[i:i+n-1]
        if len(set(piece)) != n - 1 or piece in seen:
            continue
        seen.add(piece)
        segment = piece + str(n) + piece
        overlap = max(k for k in range(len(segment) + 1) if result.endswith(segment[:k]))
        result += segment[overlap:]
    return result


def run(task, data, raw=False):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "candidate.json"
        path.write_text(data if raw else json.dumps(data))
        p = subprocess.run([sys.executable, str(VERIFIER), task, str(path)],
                           capture_output=True, text=True, check=True)
        return json.loads(p.stdout)


def grid():
    return [[str(F(2*(i % 5) + 1, 2)), str(F(2*(i // 5) + 1, 2)), 0]
            for i in range(18)]


def witness(first, second):
    return {"side": "10", "squares": [first, second] + [
        [str(F(9, 2)+i % 4), str(F(9, 2)+i // 4), 0] for i in range(16)]}


def cross(a, b, p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])


def polygon(square):
    x, y, t = map(F, square)
    # Complex rotation of corners represented by twice their offsets.
    a, b, d = 1 - t*t, 2*t, 2*(1 + t*t)
    return [(x+(a*h-b*k)/d, y+(b*h+a*k)/d)
            for h, k in [(-1,-1), (1,-1), (1,1), (-1,1)]]


def positive_area_intersection(first, second):
    subject, clip = polygon(first), polygon(second)
    for a, b in zip(clip, clip[1:] + clip[:1]):
        result = []
        for p, q in zip(subject, subject[1:] + subject[:1]):
            u, v = cross(a,b,p), cross(a,b,q)
            if (u < 0) != (v < 0):
                s = u/(u-v)
                result.append((p[0]+s*(q[0]-p[0]), p[1]+s*(q[1]-p[1])))
            if v >= 0:
                result.append(q)
        subject = result
    return sum(p[0]*q[1]-p[1]*q[0] for p,q in
               zip(subject, subject[1:] + subject[:1])) > 0


class Checks(unittest.TestCase):
    def test_word(self):
        word = classical_word(7)
        self.assertEqual(len(word), 5913)
        self.assertEqual(run("word", {"word": word}), {"valid": True, "score": 5913, "exact": "5913"})
        for value in ["", "1234567", "1234567"*900, word[1:], word+"8", 123, None]:
            self.assertFalse(run("word", {"word":value})["valid"])

    def test_packing(self):
        self.assertEqual(run("packing", {"side":5, "squares":grid()})["exact"], "5")
        first = ["2","2","1/2"]
        # Face contact at displacement (3/5,4/5); acute vertices share a boundary.
        self.assertTrue(run("packing", witness(first,["2.6","2.8","1/2"]))["valid"])
        self.assertFalse(run("packing", witness(first,["2.59999999999999999999","2.8","1/2"]))["valid"])
        # Rotated square's right vertex touches an axis-aligned left face.
        self.assertTrue(run("packing", witness(first,["3.2","2",0]))["valid"])
        self.assertFalse(run("packing", witness(first,["3.19999999999999999999","2",0]))["valid"])
        self.assertTrue(run("packing", witness(["0.7","0.7","1/2"],[3,3,0]))["valid"])
        self.assertFalse(run("packing", witness(["0.69999999999999999999","0.7","1/2"],[3,3,0]))["valid"])
        self.assertTrue(run("packing", witness(["1","1","0"],["2","2","0"]))["valid"])
        # A score separated from 5 by a fraction far below double precision.
        exact = "500000000000000000001/100000000000000000000"
        self.assertEqual(run("packing", {"side":exact,"squares":grid()})["exact"], exact)
        for val in [float("nan"), True, [], {}, 0, "1/0", "x", 5.0, "-5", None]:
            self.assertFalse(run("packing", {"side":val, "squares":grid()})["valid"])
        for squares in [grid()[:17], grid()+[grid()[0]], [grid()[0]]*18, [3]*18]:
            self.assertFalse(run("packing", {"side":6,"squares":squares})["valid"])

    def test_malformed(self):
        for raw in ["[]", "null", "{}", '{"word":"1234567","word":""}', "}", "true"]:
            result = run("word", raw, raw=True)
            self.assertFalse(result["valid"])
            self.assertIsNone(result["score"])
            self.assertIsNone(result["exact"])

    def test_independent_polygon_comparison(self):
        rng = random.Random(4580)
        for _ in range(250):
            # Sampling nearby rotated squares exercises all four SAT axes.
            a = [F(4), F(4), F(rng.randint(-9,9),5)]
            b = [F(4)+F(rng.randint(-8,8),5), F(4)+F(rng.randint(-8,8),5), F(rng.randint(-9,9),5)]
            sa = grade.geometry(list(map(str,a)), F(10))
            sb = grade.geometry(list(map(str,b)), F(10))
            self.assertEqual(grade.separated(sa,sb), not positive_area_intersection(a,b))


if __name__ == "__main__":
    unittest.main(verbosity=2)
