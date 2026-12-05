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


def visit(base, folder, browser, *, transfer=False):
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
            command(path + "/url", {"url": base + "study/2"})
            if transfer:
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
                return
            for width in (390, 1280):
                command(path + "/window/rect", {"width": width, "height": 850})
                assert script("return document.querySelector('h1').textContent") == "Teach it back"
                assert script("return !!document.querySelector('label[for=answer]') && "
                              "document.styleSheets[0].cssRules.length > 0")
                assert script("return document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow"
                viewport = script("return innerWidth")
                print(f"Rendered the checked route lesson and labeled form at {viewport} CSS pixels.")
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
        for transfer in (False, True):
            if transfer:
                seed_delayed_practice(run)
            server = subprocess.Popen([ROOT / "research", "--study", run], stdout=subprocess.PIPE, text=True)
            try:
                base = server.stdout.readline().removeprefix("Open ").strip()
                assert urlsplit(base).hostname == "127.0.0.1", "Study launcher did not return its loopback address"
                visit(base, folder, browser, transfer=transfer)
            finally:
                server.terminate()
                server.wait(timeout=5)
                server.stdout.close()


if __name__ == "__main__":
    main()
