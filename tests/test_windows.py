"""Synthetic controls for new blinded and open research windows."""
import json
from pathlib import Path
import tempfile
import time
from unittest import TestCase
from unittest.mock import patch

from evaluation.confirmation import bench as blind
from evaluation.frontiers.continuations import bench, work


def command(start, end=None, cpu=0, *, code=0, forced=False):
    events=[dict(kind="launch",elapsed=start,category="solver",tool="python3")]
    if end is not None:
        events.append(dict(kind="exit",elapsed=end,cpu=cpu,code=code,forced=forced,wall=end-start))
    return b"".join((json.dumps(e)+"\n").encode() for e in events)


class Windows(TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store=Path(temp.name).resolve()
        self.d=self.store/"desks/synthetic"
        (self.d/"evidence").mkdir(parents=True)
        self.row=dict(id="synthetic",arm="native",first=.6,seconds=1.73,cpu=.08)
        self.folder=self.store/"receipts/synthetic"

    def test_schedule(self):
        for maker,n in [(blind.matrix,36),(bench.matrix,26)]:
            rows=maker()
            self.assertEqual(len({r["id"] for r in rows}),n)
            for task in sorted({r["task"] for r in rows}):
                a,b=([r["arm"] for r in rows if r["task"]==task and r["repeat"]==k
                      and r["arm"]!="mathrsi"] for k in (1,2))
                self.assertEqual(a,b[::-1])
        self.assertEqual(blind.verify()["trials"],36)
        self.assertEqual(bench.pins()["size"],26)

    def test_distinguish_clock_from_normal_exit_124(self):
        for forced,expected in [(True,1.),(False,5.)]:
            data=command(1.5,4,.01,code=124,forced=forced)
            cost=work.meter(data)
            self.assertEqual(cost["censored"],forced)
            frames=[dict(time=1.,usage=work.meter(b"")),dict(time=5.,usage=cost)]
            self.assertEqual(bench.eligible(frames,5,5,cost),expected)
        self.assertEqual(work.category(["echo","engine/research"]),"other")
        self.assertEqual(work.category(["python3","-B","-S","engine/xfactor.py","status"]),"engine")

    def test_cross_file_race_and_ineligible_output(self):
        report=self.d/"report.md"
        solver=self.d/"evidence/test.py"
        report.write_text("before")
        solver.write_text("a")
        original=work.capture
        def change(p,*args):
            result=original(p,*args)
            if p==report:
                report.write_text("new report")
                solver.write_text("new code")
            return result
        with patch.object(work,"capture",change),self.assertRaises(work.Changing):
            work.bundle(self.d)
        self.assertEqual(work.bundle(self.d)["report.md"],b"new report")
        (self.d/"evidence/link.txt").symlink_to(report)
        with self.assertRaises(ValueError):
            work.bundle(self.d)

    def run_window(self, at_gap, *, moment=.5):
        # A virtual scheduler misses both boundaries by a few milliseconds.
        desk=self.d
        class Clock:
            now=0.
            ran=False
            def monotonic(self):
                return self.now
            def time_ns(self):
                return time.time_ns()
            def sleep(self,n):
                old=self.now
                self.now += n + .001
                if old<.1<=self.now:
                    (desk/"report.md").write_text("prior")
                if old<moment<=self.now:
                    at_gap(desk)
        (desk/"START").touch()
        with patch.object(bench,"time",Clock()):
            return bench.observe(self.store,self.row,desk,{},0)

    def test_before_cutoff_finish_seen_after_polling_gap(self):
        def seal(desk):
            (desk/".delivery").mkdir()
            data=b"complete"
            (desk/".delivery/report.md").write_bytes(data)
            (desk/"DONE").write_text(json.dumps(dict(ready=.55,files={"report.md":work.digest(data)})))
        r=self.run_window(seal)
        self.assertEqual(r["stop"],"participant")
        self.assertEqual(r["endpoints"],[.55,.55])
        self.assertEqual(r["frames"][-1]["artifacts"]["report.md"],work.digest(b"complete"))
        self.assertTrue(json.loads((self.d/"CLOSED").read_bytes())["accepted"])

    def test_command_finishes_between_polls_and_exceeds_budget(self):
        def launched(desk):
            (desk/"report.md").write_text("too late")
            (desk/"events.jsonl").write_bytes(command(.48,.56,.12))
        r=self.run_window(launched)
        self.assertEqual(r["stop"],"cpu")
        self.assertEqual(r["usage"]["cpu_s"],.12)
        self.assertTrue(all(t<.48 for t in r["endpoints"]))
        last=r["frames"][-1]
        self.assertEqual(last["usage"]["overrun_since"],.48)

    def test_done_in_last_polling_gap_is_acknowledged(self):
        def delivery(desk):
            (desk/".delivery").mkdir()
            data=b"new scientific result"
            (desk/".delivery/report.md").write_bytes(data)
            (desk/"DONE").write_text(json.dumps(dict(ready=1.49,files={"report.md":work.digest(data)})))
        r=self.run_window(delivery,moment=1.49)
        self.assertEqual(r["stop"],"participant")
        self.assertLess(r["endpoints"][0],.6)
        self.assertEqual(r["endpoints"][1],1.49)
        self.assertTrue(json.loads((self.d/"CLOSED").read_bytes())["accepted"])

    def test_overrun_in_last_gap_still_costs_cpu(self):
        def extra(desk):
            (desk/"events.jsonl").write_bytes(command(1.49,1.52,.12))
        r=self.run_window(extra,moment=1.49)
        self.assertEqual(r["stop"],"cpu")
        self.assertEqual(r["usage"]["launches"],1)
        self.assertEqual(r["usage"]["cpu_s"],.12)
        self.assertLess(r["endpoints"][-1],1.49)

    def test_forced_stop_cannot_admit_partial_work(self):
        def extra(desk):
            (desk/"report.md").write_text("from an incomplete subprocess")
            (desk/"events.jsonl").write_bytes(command(.46,.49,.01,code=124,forced=True))
        r=self.run_window(extra)
        self.assertEqual(r["stop"],"interrupted_command")
        self.assertTrue(r["usage"]["censored"])
        self.assertLess(r["endpoints"][-1],.46)

    def test_controller_recovery_rejects_reopening(self):
        self.folder.mkdir(parents=True)
        prior=dict(plan=self.row,state="open",frames=[],utc_ns=1,invalid=[])
        (self.folder/"partial.json").write_text(json.dumps(prior))
        state=bench.recover(self.store,self.row)
        self.assertEqual(state["endpoints"],[None,None])
        self.assertEqual(state["duration_s"],self.row["seconds"])
        self.assertTrue(state["invalid"])
        with self.assertRaises(ValueError):
            bench.recover(self.store,self.row)

    def test_waiting_requires_identical_input(self):
        self.folder.mkdir(parents=True)
        prior=dict(plan=self.row,state="waiting",materials={},setup_s=1.)
        (self.folder/"partial.json").write_text(json.dumps(prior))
        with patch.object(bench,"observe",return_value="resumed") as replay:
            self.assertEqual(bench.recover(self.store,self.row),"resumed")
            self.assertTrue(replay.call_args.kwargs["resuming"])
        (self.d/"forbidden.txt").write_text("unregistered")
        with self.assertRaises(ValueError):
            bench.recover(self.store,self.row)
