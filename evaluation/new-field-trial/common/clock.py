"""Checkpoint both investigator work and the native run before each wall cutoff."""
import argparse
import json
import shutil
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('action', choices=('start', 'time', 'seal'))
parser.add_argument('phase', type=int, nargs='?', choices=(1, 2))
args = parser.parse_args()
root = Path(__file__).resolve().parent
settings = root / '.clock.json'
if args.action == 'start':
    if args.phase is None:
        parser.error('start needs a phase number')
    with settings.open('x') as f:
        json.dump(dict(phase=args.phase, monotonic=time.monotonic(), utc=time.time()), f)
info = json.loads(settings.read_text())
limit = {1: 300, 2: 480}[info['phase']]
elapsed = time.monotonic() - info['monotonic']
if args.action != 'seal':
    print(f'{limit - elapsed:.3f} seconds left')
else:
    if elapsed > limit:
        raise SystemExit('deadline passed')
    json.loads((root / 'answer.json').read_text())
    excluded = {'engine', 'receipts', 'clock.py', 'meter.py', 'BRIEF.md', 'BULLETIN.md', 'ta32.txt', 'incumbent.json', 'DATA-LICENSE.txt', 'verify.py', 'habitat.json', 'hydraulic.json', '.clock.json', '__pycache__'}
    dest = root / 'receipts' / str(time.monotonic_ns())
    dest.mkdir(parents=True)
    for path in root.iterdir():
        if path.name in excluded or path.is_symlink() or path.name.startswith('.'):
            continue
        if path.is_dir():
            shutil.copytree(path, dest / path.name, ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        else:
            shutil.copy2(path, dest / path.name)
    elapsed = time.monotonic() - info['monotonic']
    if elapsed > limit:
        raise SystemExit('copy ended after deadline')
    (dest / 'receipt.json').write_text(json.dumps(dict(phase=info['phase'], elapsed=round(elapsed, 3), utc=time.time()), indent=2)+'\n')
    print(f'Sealed at {elapsed:.3f} seconds')
