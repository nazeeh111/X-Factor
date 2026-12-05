"""Record CPU used by the specified command and its waited-for child processes."""
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

start = time.monotonic()
result = subprocess.run(sys.argv[1:], check=False)
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
row = dict(command=sys.argv[1:], phase=json.loads(Path('.clock.json').read_text())['phase'], wall=round(time.monotonic()-start, 4), user=round(usage.ru_utime, 4), system=round(usage.ru_stime, 4), code=result.returncode)
with Path('cpu.jsonl').open('a') as f:
    f.write(json.dumps(row) + '\n')
raise SystemExit(result.returncode)
