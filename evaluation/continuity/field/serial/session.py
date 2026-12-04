"""Bound a scientific subprocess and record monotonic verification events in this desk."""
from contextlib import contextmanager
import fcntl,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone

desk=Path.cwd()
receipts=desk/'receipts'
clock=json.loads((receipts/'start.json').read_text())
def elapsed():return (time.monotonic_ns()-clock['start_ns'])/1e9
def event(kind,**info):
    row={'kind':kind,'elapsed_seconds':elapsed(),**info}
    with (receipts/'events.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
    return row
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(262144),b''):h.update(chunk)
    return h.hexdigest()
@contextmanager
def worker():
    with (receipts/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (receipts/'finish.json').exists():raise SystemExit('This research window has stopped.')
        yield
def run(argv,checkfile=None):
    with worker():
        remaining=clock['seconds']-elapsed()
        if remaining<=0:raise SystemExit('Deadline reached.')
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
        facts={'argv':argv}
        if checkfile is not None:facts.update(sha256=digest(checkfile),file=checkfile.name)
        event('verify_start' if checkfile else 'work_start',**facts)
        proc=subprocess.Popen(argv,env=env,start_new_session=True)
        timeout=False
        try: code=proc.wait(timeout=max(0,clock['seconds']-elapsed()-.3))
        except (KeyboardInterrupt,subprocess.TimeoutExpired):
            timeout=True;code=124
        finally:
            # Terminate only descendants in this research command's process group.
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            if proc.poll() is None:
                try:proc.wait(timeout=.15)
                except subprocess.TimeoutExpired:pass
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            proc.wait()
        event('verify_end' if checkfile else 'work_end',exit_code=code,timed_out=timeout,**facts)
        return code
mode=sys.argv[1]
if mode=='check' and len(sys.argv)==3:
    f=Path(sys.argv[2])
    if not f.resolve().is_relative_to(desk):raise SystemExit('Choose a working file.')
    raise SystemExit(run([sys.executable,'verify.py',sys.argv[2]],f))
if mode=='work' and len(sys.argv)>2:raise SystemExit(run(sys.argv[2:]))
if mode=='finish' and len(sys.argv)==2:
    with worker():
        if elapsed()>clock['seconds']:raise SystemExit('Deadline already passed.')
        value=event('finish')
        (receipts/'finish.json').write_text(json.dumps(value)+'\n')
        print(json.dumps(value))
else:raise SystemExit('Use check FILE, work COMMAND ARGS or finish.')
