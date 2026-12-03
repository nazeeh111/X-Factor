"""Measure the native packet and recover the tail of an old tool observation."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

engine_root = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).resolve().parents[2]
engine = engine_root.resolve() / "xfactor.py"
fixture = {"records": ["r%05d:" % i + "a" * 71 for i in range(2500)], "tail": "LAST-🔥-é"}
with TemporaryDirectory() as temp:
    root = Path(temp)
    (root / "observation.json").write_text(json.dumps(fixture))
    (root / "output.py").write_text("from pathlib import Path\nprint(Path('observation.json').read_text())")
    config = {"capabilities": {"fixture": {"argv": [sys.executable, "output.py"], "description": "Output a saved fixture."}}}
    (root / "config.json").write_text(json.dumps(config))
    def cli(*args, input=None):
        p = subprocess.run([sys.executable, engine, *args], input=input, capture_output=True, text=True, cwd=root, check=True)
        return json.loads(p.stdout), len(p.stdout.encode())
    def submit(packet, call=None):
        response = {"request_id": packet["request_id"], "strategy": "collect", "claim": "inspect"}
        if call:
            response["tool_call"] = call
        return cli("submit", "run", "-", input=json.dumps(response))[0]

    cli("start", "Inspect fixture", "--run", "run", "--config", "config.json", "--steps", "10")
    for _ in range(4):
        packet, _ = cli("next", "run")
        submit(packet, {"name":"fixture","input":{}})
    packet, size = cli("next", "run")
    print(f"after 4 observations: {size:,} bytes; full inline results = {sum('observation' in item['check'] and not item['check'].get('observation_is_summary') for item in packet['previous'])}")
    for _ in range(4):
        submit(packet)
        packet, size = cli("next", "run")
    print(f"after 4 more rounds: {size:,} bytes; raw = {sum('observation' in p['check'] for p in packet['previous'])}; recorded = {packet.get('recorded_observations')}")
    if catalogue := packet.get("recorded_observations"):
        serialized = json.dumps(fixture, separators=(",", ":"))
        pages = (len(serialized) + 4095) // 4096
        check = submit(packet, {"name":catalogue["tool"],"input":{"attempt":1, "page":pages}})
        assert check["observation"]["json_text"] == serialized[(pages - 1) * 4096:]
        assert check["observation"]["json_text"].endswith(r'"tail":"LAST-\ud83d\udd25-\u00e9"}')
        _, size = cli("next", "run")
        print(f"after retrieving attempt 1 page {pages}: {size:,} bytes; exact last {len(check['observation']['json_text'])} chars match")
