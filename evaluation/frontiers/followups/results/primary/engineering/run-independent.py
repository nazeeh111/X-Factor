"""Run this review's independent checker in a fresh directory."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
from time import monotonic, process_time
import tempfile
import resource
import subprocess
import json
import sys

here = Path(__file__).resolve().parent
q = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent/"follow-review/engineering/support/question.md"
script = here/"shooting.py"
meter = Path(sys.argv[2]) if len(sys.argv)>2 else None
before = resource.getrusage(resource.RUSAGE_CHILDREN)
start, cpu, now = monotonic(), process_time(), datetime.now(timezone.utc).isoformat()
with tempfile.TemporaryDirectory(prefix="shooting-independent-") as td:
    root = Path(td)
    (root/"question.md").write_bytes(q.read_bytes())
    (root/"shooting.py").write_bytes(script.read_bytes())
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (280,290))
    p = subprocess.run([sys.executable,"-IBS","-u","shooting.py","question.md"],cwd=td,
                       stdin=subprocess.DEVNULL,timeout=2400,preexec_fn=limit,env={"LC_ALL":"C"})
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
trace = {"started_utc":now,"finished_utc":datetime.now(timezone.utc).isoformat(),
         "status":p.returncode,"elapsed_s":monotonic()-start,"driver_cpu_s":process_time()-cpu,
         "child_user_s":usage.ru_utime-before.ru_utime,"child_system_s":usage.ru_stime-before.ru_stime,
         "question_sha256":sha256(q.read_bytes()).hexdigest(),"checker_sha256":sha256(script.read_bytes()).hexdigest()}
if meter is not None:
    meter.write_text(json.dumps(trace,indent=2,sort_keys=True)+"\n")
else:
    print(json.dumps(trace,indent=2,sort_keys=True),file=sys.stderr)
raise SystemExit(p.returncode)
