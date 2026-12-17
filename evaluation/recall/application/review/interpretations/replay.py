"""Run from the disposable directory specified in REVIEW.md with python3 -IBS."""
import hashlib
import json
from pathlib import Path
import resource
import runpy
import sys
import time

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__):
    raise SystemExit("Use python3 -IBS with assertions enabled")
cap = resource.getrlimit(resource.RLIMIT_CPU)[1]
resource.setrlimit(resource.RLIMIT_CPU, (30 if cap == resource.RLIM_INFINITY else min(30, cap), cap))

def check(filename, expected):
    obj = Path(filename)
    assert obj.is_file() and not obj.is_symlink()
    data = obj.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, filename
    return data

assert Path.cwd() == Path(__file__).resolve().parent
assert sys.version_info >= (3,10)
source = Path("cases")
assert not source.is_symlink()
assert {p.name for p in source.iterdir()} == {"README.md", "catalogue.json", "controls.py", "oracle.py", "SHA256SUMS"}
anchor = "5d5b161d8c109059d3e7ea19acf97da3a8e0bcf74dfa78c80d4cb70ae9d26240"
key = "7d917da18854acff6b23d6308ab8ffa329b44d772e9188357cc0ac9811f560a8"
assert Path("commitment.sha256").read_bytes() == (anchor + "  cases/SHA256SUMS\n").encode()
assert Path("reader.sha256").read_bytes() == (key + "  review/predictions.json\n").encode()
manifest = check(source / "SHA256SUMS", anchor)
for row in manifest.decode().splitlines():
    expected, filename = row.split("  ")
    check(source / filename, expected)
check("predictions.json", key)
packet = check("evidence.json","41775d8dbafff890aaf5a78f012533f3f92dd96738b4b5b9ba28175e8f092b8b")
check("view.py", "b0217b3c648319ebddbb3f520cd79a68013629b3a926c3a893c507bb5c4f318d")
check("author.md", "dd0f604eb7360038fd02b7822fd54a27fc0fe3aa62eb3af66525ceb97469319c")
check("reader.md", "eb23d148c783f814734cc531cd537ccccba160db8b4983b4aa9e7a75e5d5f6cc")
check("protocol.md", "915fa38b92d84f57c56b36da9cd8907ae168f2730e03df7fe1124cf6111c06ac")
check("post6-request.md", "babbb8466e0d44a200b7fa19f4cea0cb937e0f4dcbaa3873e5d617340e1f1497")
print("Python",sys.version.split()[0], "committed author, reader and review inputs checked")
view = runpy.run_path("view.py")
view["packet"](source,Path("replay.json"))
assert Path("replay.json").read_bytes() == packet
runpy.run_path("cases/controls.py",run_name="__main__")
print("Process CPU through replay",f"{time.process_time():.6f}")
