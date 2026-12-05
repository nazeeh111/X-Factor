"""Forward the native runner's response object to the pinned checker."""
import json
import os
from pathlib import Path
import subprocess
import sys

desk = Path(__file__).resolve().parent
response = json.load(sys.stdin)["response"]
proc = subprocess.run(
    [sys.executable, str(desk / "check.py"), "--native"],
    input=json.dumps(response),
    text=True,
    cwd=desk,
)
sys.exit(proc.returncode)
