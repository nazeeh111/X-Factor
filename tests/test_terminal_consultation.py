import errno
import json
import os
from pathlib import Path
import pty
import select
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
QUESTION = {"question": "Which cases should we check first?", "choices": [
    {"id": "small", "label": "Small cases"}, {"id": "large", "label": "Large cases"},
]}
SECOND = {"question": "Which comparison should we use?", "choices": [
    {"id": "direct", "label": "Direct comparison"}, {"id": "pairs", "label": "Compare pairs"},
]}


class TerminalConsultation(unittest.TestCase):
    def setUp(self):
        folder = ROOT / "tests" / ".runs"
        folder.mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=folder)
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)
        (self.project / ".git").mkdir()
        self.run = self.project / "run with spaces"
        self.resume = ["--resume", self.run]
        self.start = ["Compare the sample cases", "--run", self.run, "--steps", "4",
                      "--config", self.project / "config.json"]
        self.model = ["--model", sys.executable, str(self.project / "model.py")]
        (self.project / "config.json").write_text("{}")
        (self.project / "first.json").write_text(json.dumps(QUESTION))
        (self.project / "model.py").write_text('''import json
from pathlib import Path
import sys

_, packet = sys.stdin.read().split("\\n\\n", 1)
request = json.loads(packet)
with Path("calls.jsonl").open("a") as log:
    print(json.dumps(request), file=log)
question = json.loads(Path("first.json").read_text()) if len(request["previous"]) < 2 else %r
print(json.dumps(dict(strategy="Count each case", claim="More cases remain", decision=question)))
''' % SECOND)

    def calls(self):
        return [json.loads(line) for line in (self.project / "calls.jsonl").read_text().splitlines()]

    def cli(self, *args, script="research", payload=None):
        result = subprocess.run([sys.executable, ROOT / script, *args], cwd=self.project,
                                input=json.dumps(payload) if payload is not None else "",
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def terminal(self, args, exchanges=(), *, redirected=False, expected=0):
        master, slave = pty.openpty()
        stdout = subprocess.PIPE if redirected else slave
        with subprocess.Popen([sys.executable, ROOT / "research", *args], cwd=self.project,
                              stdin=slave, stdout=stdout, stderr=slave) as process:
            os.close(slave)
            output = b""
            cursor = 0
            next_exchange = 0
            deadline = time.monotonic() + 8
            try:
                while time.monotonic() < deadline:
                    if not select.select([master], [], [], 0.2)[0]:
                        continue
                    try:
                        chunk = os.read(master, 8192)
                    except OSError as error:
                        if error.errno == errno.EIO:
                            break
                        raise
                    if not chunk:
                        break
                    output += chunk
                    if next_exchange < len(exchanges):
                        prompt, answer = exchanges[next_exchange]
                        seen = output.find(prompt.encode(), cursor)
                        if seen >= 0:
                            cursor = seen + len(prompt.encode())
                            if callable(answer):
                                answer = answer()
                            if answer == signal.SIGINT:
                                process.send_signal(signal.SIGINT)
                            else:
                                os.write(master, answer)
                            next_exchange += 1
                self.assertEqual(process.wait(timeout=1), expected, output.decode())
                self.assertEqual(next_exchange, len(exchanges), output.decode())
                return output.decode(), json.load(process.stdout) if redirected else None
            finally:
                os.close(master)
                if process.poll() is None:
                    process.kill()

    def test_pick_ask_me_then_answer_during_command_research(self):
        def invalid_answer():
            # Reading status here also verifies the writer releases the run lock while waiting.
            self.assertEqual(self.cli("status", self.run, script="xfactor.py")["completed"], 1)
            self.assertEqual(len(self.calls()), 1)
            return b"5\n"
        output, _ = self.terminal(self.start + self.model, [
            ("[off]:", b"1\n"), ("[autonomous]:", b"3\n"),
            ("type a listed answer:", invalid_answer), ("Please choose one", b"2\n"),
            (SECOND["question"], b"COMPARE PAIRS\n"),
        ])
        self.assertIn("1. Small cases", output)
        self.assertIn("2. Large cases", output)
        self.assertEqual(output.count(QUESTION["question"]), 1)
        self.assertEqual(output.count(SECOND["question"]), 1)
        self.assertIn('"status": "exhausted"', output)
        self.assertNotIn('"status": "awaiting_decision"', output)
        first, second, third, fourth = self.calls()
        self.assertNotIn("operator_decision", first)
        self.assertEqual(second["operator_decision"]["choice"], QUESTION["choices"][1])
        self.assertNotIn("operator_decision", third)
        self.assertEqual(fourth["operator_decision"]["choice"], SECOND["choices"][1])
        again, _ = self.terminal(self.resume)
        self.assertNotIn("type a listed answer:", again)
        self.assertEqual(len(self.calls()), 4)

    def test_eof_then_resume_and_redirected_json(self):
        args = self.start + ["--involvement", "consult"] + self.model
        output, _ = self.terminal(args, [("type a listed answer:", b"\x04")])
        resume = output.split("Question saved. To answer later, run ", 1)[1].splitlines()[0]
        self.assertEqual(shlex.split(resume), [str(ROOT / "research"), "--resume", str(self.run)])
        self.assertIn('"status": "awaiting_decision"', output)
        self.assertEqual(len(self.calls()), 1)
        output, handoff = self.terminal(self.resume, redirected=True)
        self.assertNotIn("type a listed answer:", output)
        self.assertEqual(handoff, self.cli(*self.resume))
        self.assertEqual(handoff["decision"]["question"], QUESTION["question"])
        output, _ = self.terminal(self.resume, [
            (QUESTION["question"], b"1\n"), (SECOND["question"], b"2\n"),
        ])
        self.assertIn('"status": "exhausted"', output)
        self.assertEqual(self.calls()[1]["operator_decision"]["choice"]["id"], "small")

    def test_numeric_labels_are_literal_answers(self):
        choices = [{"id": "two", "label": "2"}, {"id": "one", "label": "1"}]
        (self.project / "first.json").write_text(json.dumps(dict(question="How many cases?", choices=choices)))
        output, _ = self.terminal(self.start + ["--involvement", "consult"] + self.model, [
            ("Type a listed answer:", b"2\n"), (SECOND["question"], b"1\n"),
        ])
        self.assertIn("• 2", output)
        self.assertIn("• 1", output)
        self.assertEqual(self.calls()[1]["operator_decision"]["choice"], choices[0])

    def test_rethink_with_a_note_then_answer_a_later_question(self):
        choices = [{"id": "wait", "label": "Reconsider"}, {"id": "go", "label": "Proceed"}]
        (self.project / "first.json").write_text(json.dumps(dict(QUESTION, choices=choices)))
        output, _ = self.terminal(self.start + ["--involvement", "consult"] + self.model, [
            ("type /reconsider followed by an optional note", b"/reconsider The sample is unavailable.\n"),
            (SECOND["question"], b"2\n"),
        ])
        self.assertEqual(output.count(QUESTION["question"]), 1)
        self.assertIn('"status": "exhausted"', output)
        _, reconsidered, later, answered = self.calls()
        self.assertNotIn("operator_decision", reconsidered)
        self.assertEqual(reconsidered["reconsidered_decision"]["choices"], choices)
        self.assertEqual(reconsidered["user_context"], [dict(after_attempt=1, text="The sample is unavailable.")])
        self.assertNotIn("reconsidered_decision", later)
        self.assertEqual(answered["operator_decision"]["choice"]["id"], "pairs")

    def test_interrupt_gives_an_executable_resume_command(self):
        unusual_run = self.project / "run\x1bname"
        args = list(self.start)
        args[args.index("--run") + 1] = unusual_run
        output, _ = self.terminal(args + ["--involvement", "consult"] + self.model,
                                  [("type a listed answer:", signal.SIGINT)], expected=130)
        self.assertNotIn("\x1b", output)
        resume = output.split("Question saved. To answer later, run ", 1)[1].splitlines()[0]
        recovered = subprocess.run(["bash", "-c", resume], cwd=self.project, capture_output=True,
                                   text=True, timeout=5, check=True)
        self.assertEqual(json.loads(recovered.stdout)["decision"]["question"], QUESTION["question"])
        self.assertEqual(len(self.calls()), 1)

    def test_explicit_decision_and_other_modes(self):
        args = self.start + ["--involvement", "consult"] + self.model
        handoff = self.cli(*args)
        output, _ = self.terminal(self.resume + ["--decide", handoff["decision"]["id"], "small"])
        self.assertIn('"status": "awaiting_decision"', output)
        self.assertNotIn("type a listed answer:", output)
        output, _ = self.terminal(self.resume + ["--involvement", "updates"])
        self.assertIn('"status": "exhausted"', output)
        self.assertNotIn("type a listed answer:", output)
        args = list(self.start)
        args[args.index("--run") + 1] = self.project / "autonomous"
        output, _ = self.terminal(args + ["--involvement", "autonomous"] + self.model)
        self.assertIn('"status": "exhausted"', output)
        self.assertNotIn("type a listed answer:", output)

    def test_native_host_keeps_its_decision_handoff(self):
        request = self.cli(*self.start, "--native", "--involvement", "consult")
        self.cli("submit", self.run, "-", script="xfactor.py", payload={
            "request_id": request["request_id"], "strategy": "Count", "claim": "Open", "decision": QUESTION,
        })
        output, _ = self.terminal(self.resume)
        self.assertIn('"status": "awaiting_decision"', output)
        self.assertNotIn("type a listed answer:", output)


if __name__ == "__main__":
    unittest.main()
