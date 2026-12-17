"""Public, synthetic and malformed cases, with no unseen panel access."""
from pathlib import Path
import hashlib
import json
import sys
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
import bench
import priority
import panels
import training
import outcome


class Controls(unittest.TestCase):
    def test_grammar(self):
        for text in ("r / d","f(x)","0.1","True","r**2","d# hi","k if k<3 else []",
                     "d\n", "("*600+"d"+")"*600, "2 if k else 3", "x.y", "r if a>b else c"):
            with self.subTest(text=text[:18]), self.assertRaises((SyntaxError,ValueError)):
                priority.expression(text)
        self.assertEqual(priority.expression("\t min(0x11, r*1_000) ")({"r":100}),17)
        self.assertEqual(priority.expression("w if k==n else s")(dict(w=5,k=6,n=6,s=2)),5)

    def test_counterbalanced_blocks(self):
        schedule=bench.matrix()
        self.assertEqual(len({r["id"] for r in schedule}),30)
        for task in training.TASKS:
            for block in range(1,4):
                rows=[r for r in schedule if r["task"]==task and r["repeat"]==block]
                self.assertEqual(sorted(r["arm"] for r in rows),sorted(bench.ARMS))
                self.assertTrue(all(r["seconds"]==900 and r["limit"]==8 for r in rows))

    def test_select_by_public_result_only(self):
        train=training.training("S1")
        values=["d","1//0","s if k<n else w","s if k<n else w","0"]
        record=dict(state="sealed",elapsed_s=60,plan=bench.matrix()[0],invalid=[],proposals=[])
        for i,expr in enumerate(values,1):
            output=training.verdict(train,expr)
            raw=json.dumps(dict(proposal=expr)).encode()
            record["proposals"].append(dict(index=i,expression=expr,submitted_s=i*10,
                    panels=output.get("panel_ppm",[]),sha256=hashlib.sha256(raw).hexdigest(),
                    value=output.get("progress_metric",{}).get("value")))
        result,n=outcome.trace(record,train)
        self.assertEqual(n,4)
        self.assertEqual([x["index"] for x in result],[0,3])
        record["invalid"].append("Changed input")
        self.assertEqual(len(outcome.trace(record,train)[0]),1)
        record["proposals"][-1]["value"]=1
        with self.assertRaises(ValueError):
            outcome.trace(record,train)

    def test_panel_failure_keeps_denominator(self):
        # A constant intercept prevents r from vanishing. Deliberately pick a
        # denominator equal to the first prospective norm on one public panel.
        seed="development"
        n=sum(v*v for v in panels.draw(seed,0)[0])
        expr=f"d//(r-{n})"
        results=outcome.population(seed,6,1,{expr,"d"})
        self.assertTrue(1<=results[expr]["undefined"]<6)
        self.assertEqual(results[expr]["worst"],0)
        self.assertLessEqual(results[expr]["score"],1000000*(6-results[expr]["undefined"])//6)
        self.assertEqual(results["d"]["undefined"],0)


if __name__=="__main__":
    unittest.main(verbosity=2)
