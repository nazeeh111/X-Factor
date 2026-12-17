"""Replay one blind packet on macOS or Linux, Python 3.10+. Use -IBS."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

HOME = Path(__file__).resolve().parent
MANIFEST = '0c709511d83ae1418401fc499a4270dc44056344fe702bb0d94255beafb24c71'
SAFETY = '6096355928ebdfd25cbaef6212937508982e582fac6261d7b03d32f83fcd992b'
PACKET = '6173adf1452bd501435d5becbcdf1977664268aeb4a94b245e397adcba4b9c95'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified(packet):
    data = (packet.parent / 'physics-evidence.json').read_bytes()
    assert digest(data) == MANIFEST
    inventory = json.loads(data)
    content = {}
    for path in packet.rglob('*'):
        assert not path.is_symlink()
        if path.is_file():
            name = path.relative_to(packet).as_posix()
            content[name] = path.read_bytes()
    assert {n:digest(b) for n,b in content.items()} == inventory
    record = (HOME / 'SAFETY.md').read_bytes()
    assert digest(record) == SAFETY
    pairs, approved = {}, set()
    for line in record.decode().splitlines():
        if '| Allow |' not in line:
            continue
        _, pair, name, prefix, decision, _, _ = map(str.strip, line.split('|'))
        a,b = ['paper-'+v for v in pair.split(', ')]
        for label in [a,b]:
            source = f'{label}/evidence/{name}'
            assert inventory[source].startswith(prefix)
            assert len(prefix) == 12 and decision == 'Allow'
            assert len(name.split('/')) == 1 and name.endswith('.py')
            approved.add(source)
        assert inventory[a+'/report.md'] == inventory[b+'/report.md']
        assert inventory[a+'/evidence/'+name] == inventory[b+'/evidence/'+name]
        assert pairs.setdefault(a,b) == b
    assert approved == {n for n in content if n.endswith('.py')}
    labels = [f'paper-{i:02}' for i in range(1,21)]
    assert sorted(list(pairs)+list(pairs.values())) == labels
    assert all(content[n+'/paper.txt'].decode().strip() == n for n in labels)
    assert len(approved) == 42 and len(set(inventory[n] for n in approved)) == 21
    assert len({inventory[n+'/report.md'] for n in labels}) == 10
    return content, pairs, labels


LAUNCHER = """
import resource,runpy,sys
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
resource.setrlimit(resource.RLIMIT_FSIZE, (1024*1024, 1024*1024))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
sys.argv = sys.argv[1:]
if sys.argv[0].startswith('evidence/'):
    sys.path.append('evidence')
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def cpu():
    m = resource.getrusage(resource.RUSAGE_CHILDREN)
    return m.ru_utime+m.ru_stime


def run(filenames, target, args=()):
    with tempfile.TemporaryDirectory(prefix='blind-physics-') as td:
        for name, data in filenames.items():
            path = Path(td)/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        command = [sys.executable, '-IBS', '-c', LAUNCHER, target, *args]
        t0, c0 = time.monotonic(), cpu()
        try:
            done = subprocess.run(command, cwd=td, env={'HOME':td, 'TMPDIR':td, 'TZ':'UTC'},
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=15,
                                  shell=False, check=False)
            status, stdout, stderr = done.returncode, done.stdout, done.stderr
        except subprocess.TimeoutExpired as failure:
            status, stdout, stderr = 'timeout', failure.stdout or b'', failure.stderr or b''
        dt, dc = time.monotonic()-t0, cpu()-c0
        assert all(not p.is_symlink() for p in Path(td).rglob('*'))
        assert {p.relative_to(td).as_posix():p.read_bytes() for p in Path(td).rglob('*') if p.is_file()} == filenames
        return dict(script=target, sha256=digest(filenames[target]), exit=status, cpu_s=dc, elapsed_s=dt,
                    stdout=stdout.decode(), stderr=stderr.decode(), stdout_sha256=digest(stdout))


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['evidence','independent'])
    parser.add_argument('--input', type=Path, default=HOME.parent/'follow-review'/'physics')
    args = parser.parse_args()
    begin, wall, own = utc(), time.monotonic(), time.process_time()
    content, pairs, labels = verified(args.input)
    support = 'support/observations.json'
    rows = {}
    for label in labels:
        files = {support:content[support]}
        if args.mode == 'evidence':
            prefix = label+'/evidence/'
            files.update({n[len(label)+1:]:b for n,b in content.items() if n.startswith(prefix)})
            rows[label] = [run(files,n) for n in sorted(files) if n.startswith('evidence/')]
        else:
            case = next(k for k,v in pairs.items() if label in [k,v])
            constants = json.loads((HOME/'cases.json').read_bytes())[case]
            report = content[label+'/report.md'].decode()
            # Every input specific to a paper is manually transcribed.
            # For paper-08 the cut is expressed as a difference in the text.
            for number in [constants['lo'],constants['hi'],constants['trial'],*constants['b']]:
                assert number in report, (label,number)
            if 'root' in constants:
                assert constants['root'] in report
            files['case.json'] = json.dumps(constants,sort_keys=True).encode()
            files['independent.py'] = (HOME/'independent.py').read_bytes()
            rows[label] = [run(files,'independent.py',(label,))]
    failures = [(k,r['script']) for k,v in rows.items() for r in v if r['exit'] != 0 or r['stderr']]
    mismatches = [(a,b) for a,b in pairs.items()
                  if [(r['script'],r['stdout_sha256']) for r in rows[a]]
                      != [(r['script'],r['stdout_sha256']) for r in rows[b]]]
    header = dict(start_utc=begin, end_utc=utc(), mode=args.mode, platform=sys.platform, python=sys.version,
                  packet=PACKET, manifest_sha256=MANIFEST, safety_sha256=SAFETY, files=len(content),
                  observations_sha256=digest(content[support]), runner_sha256=digest(Path(__file__).read_bytes()),
                  pairs=pairs, script_count=sum(map(len,rows.values())), failures=failures, mismatches=mismatches,
                  cpu_children_s=cpu(), cpu_driver_s=time.process_time()-own, elapsed_s=time.monotonic()-wall)
    if args.mode == 'independent':
        header['cases_sha256'] = digest((HOME/'cases.json').read_bytes())
    print(json.dumps(dict(summary=header, runs=rows), indent=2))
    if failures or mismatches:
        raise SystemExit('One or more runs need investigation')


if __name__ == '__main__':
    main()
