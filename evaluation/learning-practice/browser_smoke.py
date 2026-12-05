"""Open a checked lesson and submit a teach-back in a clean Chrome session."""

import argparse
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from host_tutor_probe import CASES, FOLLOWUP_ANSWER, FOLLOWUP_QUESTION, FOLLOWUP_REPLY


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples" / "plug-in"


def seed_delayed_practice(run):
    """Create two synthetic past responses using the app's ordinary study operations."""
    sys.path.insert(0, str(ROOT))
    from integrations import study, study_lessons
    now = int(time.time()) - 2 * study_lessons.DAY
    desk = study.Desk(run, clock=lambda: now)
    version = study_lessons.catalog(run)[1]["2"]["version"]
    for turn, stage in enumerate(("teachback", "recall")):
        desk.request("answer/2", {"version": version, "turn": str(turn), "stage": stage,
                                  "answer": "A path attains the lower bound."})
        desk.request("reflect/2", {"version": version, "turn": str(turn + 1), "stage": "compare",
                                   "rating": "ready"})
        now += study_lessons.DAY + 1
    desk.request("save", {"consent": "yes"})


def visit(base, folder, browser, *, journey):
    with socket.socket() as available:
        available.bind(("127.0.0.1", 0))
        port = available.getsockname()[1]
    driver = subprocess.Popen(["chromedriver", f"--port={port}"], stdout=subprocess.DEVNULL)

    def command(path, data=None, method=None):
        body = json.dumps(data).encode() if data is not None else None
        request = Request(f"http://127.0.0.1:{port}{path}", data=body, method=method,
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=20) as response:
            return json.load(response)["value"]

    try:
        for _ in range(50):
            try:
                command("/status")
                break
            except URLError:
                if driver.poll() is not None:
                    raise RuntimeError("ChromeDriver stopped before opening a session")
                time.sleep(.1)
        options = {"binary": browser, "args": ["--headless", "--disable-dev-shm-usage",
                   "--disable-background-networking", f"--user-data-dir={folder / 'browser'}"]}
        session = command("/session", {"capabilities": {"alwaysMatch": {"browserName": "chrome",
                                      "goog:chromeOptions": options}}})["sessionId"]
        path = f"/session/{session}"

        def script(code):
            return command(path + "/execute/sync", {"script": code, "args": []})

        def wait_for(selector):
            for _ in range(50):
                if script(f"return !!document.querySelector({json.dumps(selector)})"):
                    return
                time.sleep(.1)
            raise AssertionError(f"Missing browser control {selector}")

        try:
            if journey == "chat":
                command(path + "/url", {"url": base})
                assert script("return document.querySelector('h1').textContent") == "Teach it back"
                script("document.querySelector('a[href^=question]').click()")
                wait_for("#tutor-question")
                script("document.querySelector('#tutor-question').value='Why can I shift every label by two?';"
                       "document.querySelector('#tutor-field').value='/labels';"
                       "document.querySelector('#tutor-question').form.requestSubmit()")
                wait_for("#chat-message")
                message = json.loads(script("return document.querySelector('#chat-message').value"))
                assert message["certificate_value"]["T"] == 7
                assert message["evidence_version"] == urlsplit(base).query.removeprefix("version=")
                assert message["checkpoint"] == "state.json#/history/1"
                assert not script("return !!document.querySelector('form')")
                print("The selected finding opened directly and prepared a scoped chat message before a teach-back.")
                return
            command(path + "/url", {"url": base + "study/2"})
            if journey == "transfer":
                assert script("return document.querySelector('h1').textContent") == "Try a new problem"
                script("document.querySelector('#number').value='12';"
                       "const a=document.querySelector('#answer');a.value='Cut first, then finish.';a.form.requestSubmit()")
                wait_for('button[value="followup"]')
                script("document.querySelector('a[href*=\"field=\"]').click()")
                wait_for("#field pre")
                assert script("return document.querySelector('#field pre').textContent") == "7"
                command(path + "/back", {})
                wait_for('button[value="followup"]')
                script("document.querySelector('button[value=followup]').click()")
                wait_for("input#number")
                assert script("return document.querySelector('h1').textContent") == "Practice a related problem"
                print("A mapped miss opened the exact potential value 7 and a separately keyed transfer exercise.")
                script("document.querySelector('button[value=retry_transfer]').click()")
                wait_for('form[data-draft] input[name="stage"][value="transfer"]')
                script("document.querySelector('#number').value='10';"
                       "const a=document.querySelector('#answer');a.value='The press is the least costly plan.';"
                       "a.form.requestSubmit()")
                wait_for('button[value="ready"]')
                script("document.querySelector('button[value=ready]').click()")
                wait_for("select#days")
                script("const days=document.querySelector('#days');days.value='3';days.form.requestSubmit()")
                wait_for('form[action="cancel/2"]')
                assert script("return document.querySelector('h1').textContent") == "Repeat practice scheduled"
                script("document.querySelector('form[action=\"cancel/2\"] button').click()")
                wait_for('nav a[href="privacy"][aria-current="page"]')
                command(path + "/url", {"url": base + "study/2"})
                assert script("return document.querySelector('h1').textContent") == "Practice complete"
                print("Chrome scheduled and cancelled repeat practice after transfer.")
                return
            for width in (390, 1280):
                command(path + "/window/rect", {"width": width, "height": 850})
                assert script("return document.querySelector('h1').textContent") == "Teach it back"
                assert script("return !!document.querySelector('label[for=answer]') && "
                              "document.styleSheets[0].cssRules.length > 0")
                assert script("return document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow"
                viewport = script("return innerWidth")
                print(f"Rendered the checked route lesson and labeled form at {viewport} CSS pixels.")
            script("const a=document.querySelector('#answer');a.value='Tentative text from another page';"
                   "a.dispatchEvent(new Event('input', {bubbles:true}));"
                   "document.querySelector('nav a[href=history]').click()")
            for _ in range(50):
                if script("return document.querySelector('h1')?.textContent") == "Practice history":
                    break
                time.sleep(.1)
            else:
                raise AssertionError("Draft-aware navigation did not reach practice history")
            command(path + "/url", {"url": base + "study/2"})
            assert script("return document.querySelector('#answer').value") == "Tentative text from another page"
            assert script("return document.querySelector('#answer').form"
                          ".querySelector('[data-draft-controls] [role=status]').textContent") == "Draft recovered."
            print("Chrome recovered an unfinished answer after navigating away.")
            script("const answer = document.querySelector('#answer'); "
                   "answer.value = 'A feasible path and a matching lower bound certify the minimum.'; "
                   "answer.form.requestSubmit();")
            for _ in range(50):
                if script("return document.querySelector('h1')?.textContent") == "Compare your reasoning":
                    break
                time.sleep(.1)
            else:
                raise AssertionError("The submitted teach-back did not reach feedback")
            print("Chrome submitted a private teach-back and received the worked comparison.")
            script("document.querySelector('button[name=rating][value=revisit]').click()")
            for _ in range(50):
                if script("return !!document.querySelector('table.quantities')"):
                    break
                time.sleep(.1)
            else:
                raise AssertionError("Extra practice did not offer the route comparison")
            script("document.querySelector('table.quantities').closest('details').querySelector('summary').click()")
            values = script("return [...document.querySelectorAll('table.quantities tr')].map(row => "
                            "[row.cells[0].textContent, row.cells[2].textContent])")
            assert values == [["S", "0"], ["A", "2"], ["B", "3"], ["T", "7"]], values
            print("Extra practice displayed the four checked potentials with text equivalents.")
            script("document.querySelector('input[name=tutor]').checked=true;"
                   "const a=document.querySelector('#answer');"
                   "a.value='A feasible route proves the answer outright.';a.form.requestSubmit()")
            wait_for("#revise-0")
            script("const a=document.querySelector('#revise-0');a.value='It gives an upper bound only.';"
                   "a.dispatchEvent(new Event('input', {bubbles:true}));"
                   "document.querySelector('nav a[href=history]').click()")
            wait_for('nav a[href="history"][aria-current="page"]')
            command(path + "/url", {"url": base + "study/2"})
            assert script("return document.querySelector('#revise-0').value") == "It gives an upper bound only."
            script("document.querySelector('button[name=focus][value=\"0\"]').click()")
            for _ in range(50):
                if script("return [...document.querySelectorAll('h2')].some(e=>e.textContent==='Check your revised reasoning')"):
                    break
                time.sleep(.1)
            else:
                raise AssertionError("The recovered revision did not reach its focused comparison")
            print("Chrome restored the tutor draft for its specific reasoning focus and submitted the revision.")
            command(path + "/window/rect", {"width": 390, "height": 850})
            question = next(iter(CASES))
            script(f"const a=document.querySelector('#tutor-question');a.value={json.dumps(question)};"
                   "document.querySelector('#tutor-field').value='/labels';"
                   "a.dispatchEvent(new Event('input', {bubbles:true}));"
                   "document.querySelector('nav a[href=history]').click()")
            wait_for('nav a[href="history"][aria-current="page"]')
            command(path + "/url", {"url": base + "study/2"})
            assert script("return document.querySelector('#tutor-question').value") == question
            assert script("return document.querySelector('#tutor-field').value") == "/labels"
            script("document.querySelector('#tutor-question').form.querySelector('[data-discard]').click()")
            for _ in range(50):
                if script("return document.querySelector('#tutor-question').form"
                          ".querySelector('[role=status]').textContent") == "Draft discarded.":
                    break
                time.sleep(.1)
            else:
                raise AssertionError("Tutor draft discard did not reach its saved state")
            command(path + "/url", {"url": base + "study/2"})
            assert script("return document.querySelector('#tutor-question').value") == ""
            script(f"const a=document.querySelector('#tutor-question');a.value={json.dumps(question)};"
                   "document.querySelector('#tutor-field').value='/labels';a.form.requestSubmit()")
            wait_for('input[name="send"]')
            assert script("return document.querySelector('h1').textContent") == "Review what the tutor receives"
            packet = json.loads(script("return document.querySelector('pre').textContent"))
            assert packet["question"] == question and packet["certificate_value"]["T"] == 7
            assert "upper bound only" not in json.dumps(packet)
            assert script("return document.documentElement.scrollWidth <= innerWidth"), "Preview overflow"
            script("document.querySelector('form[action=\"tutor/2\"] button').click()")
            wait_for('#tutor-question')
            assert CASES[question][2] in script("return document.querySelector('main').textContent")
            assert script("return document.querySelector('#tutor-question').value") == ""
            wait_for("#answer-tutor-check:not([hidden]):enabled")
            script("document.querySelector('#answer-tutor-check').click()")
            script(f"const a=document.querySelector('#tutor-question');a.value+={json.dumps(FOLLOWUP_ANSWER)};"
                   "a.dispatchEvent(new Event('input', {bubbles:true}));a.form.requestSubmit()")
            wait_for('input[name="send"]')
            followup = json.loads(script("return document.querySelector('pre').textContent"))
            assert (followup["question"], followup["certificate_pointer"]) == (FOLLOWUP_QUESTION, "/labels"), followup["question"]
            assert CASES[question][2] not in json.dumps(followup)
            script("document.querySelector('form button').click()")
            wait_for('#answer-tutor-check')
            assert FOLLOWUP_REPLY[2] in script("return document.querySelector('main').textContent")
            print("A second explicit consent sent the learner's answer and received a sign correction.")
            script("document.querySelector('a[href*=\"field=%2Flabels&\"]').click()")
            wait_for("#field pre")
            assert json.loads(script("return document.querySelector('#field pre').textContent"))["S"] == 0
            print("Chrome recovered and discarded a private tutor draft, then consented once and displayed the "
                  "model-authored reply with its exact certificate field.")
        finally:
            command(path, method="DELETE")
    finally:
        driver.terminate()
        driver.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="google-chrome")
    args = parser.parse_args()
    browser = shutil.which(args.browser)
    if not browser or not shutil.which("chromedriver"):
        parser.error("Install matching Chrome and ChromeDriver to run this optional browser check.")
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        run = folder / "route"
        start = subprocess.run([ROOT / "research", "--run", run, "--learning", "off", "--config",
                                EXAMPLE / "config.json", "--goal-file", EXAMPLE / "objective.txt"],
                               text=True, capture_output=True, check=True, timeout=30)
        assert json.loads(start.stdout)["status"] == "verified"
        for journey in ("chat", "configured", "transfer"):
            if journey == "transfer":
                seed_delayed_practice(run)
            command = [ROOT / "research", "--study", run]
            if journey == "chat":
                command.extend(["--attempt", "2"])
            if journey == "configured":
                command.extend(["--tutor-command", sys.executable, Path(__file__).with_name("host_tutor_probe.py")])
            server = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
            try:
                base = server.stdout.readline().removeprefix("Open ").strip()
                assert urlsplit(base).hostname == "127.0.0.1", "Study launcher did not return its loopback address"
                visit(base, folder, browser, journey=journey)
            finally:
                server.terminate()
                server.wait(timeout=5)
                server.stdout.close()


if __name__ == "__main__":
    main()
