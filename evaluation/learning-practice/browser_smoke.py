"""Render a real lesson through the public launcher using a local Chrome installation."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples" / "plug-in"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="google-chrome")
    args = parser.parse_args()
    browser = shutil.which(args.browser)
    if not browser:
        parser.error("Choose an installed Chromium browser with --browser.")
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
            for width in (390, 1280):
                page = subprocess.run([browser, "--headless", "--disable-dev-shm-usage",
                                       f"--user-data-dir={folder / 'browser'}", f"--window-size={width},850",
                                       "--dump-dom", base + "study/2"], capture_output=True,
                                      text=True, timeout=30, check=True).stdout
                assert "<h1>Teach it back</h1>" in page and "<textarea" in page, "Missing live lesson"
                assert "minimum total route cost" in page and "study.css" in page, "Missing evidence or styles"
                print(f"Rendered the checked route lesson and answer form at {width} px.")
        finally:
            server.terminate()
            server.wait(timeout=5)
            server.stdout.close()


if __name__ == "__main__":
    main()
