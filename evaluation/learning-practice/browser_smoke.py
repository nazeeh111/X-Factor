"""Open a checked lesson and submit a teach-back in a clean Chrome session."""

import argparse
import json
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples" / "plug-in"


def visit(base, folder, browser):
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

        try:
            command(path + "/url", {"url": base + "study/2"})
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
        server = subprocess.Popen([ROOT / "research", "--study", run], stdout=subprocess.PIPE,
                                  text=True)
        try:
            line = server.stdout.readline()
            base = line.removeprefix("Open ").strip()
            assert urlsplit(base).hostname == "127.0.0.1", "Study launcher did not return its loopback address"
            visit(base, folder, browser)
        finally:
            server.terminate()
            server.wait(timeout=5)
            server.stdout.close()


if __name__ == "__main__":
    main()
