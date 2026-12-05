"""Optional fresh comparison with two separately submitted engines, outside the timed trial."""
import itertools
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time

from replay import RECORDS, instance, require


def archived(desk, files, target):
    with tarfile.open(RECORDS / desk / '2/evidence.tar.gz') as archive:
        for name in files:
            (target / name).write_bytes(archive.extractfile(name).read())


def main():
    ops, starts = instance()
    masks = [sum(1 << m for m in released) for released in itertools.combinations(range(15), 11)]
    header = ''.join(f'{m} {p} {s}\n' for (m, p), s in zip(ops, starts))
    payload = header + ''.join(f'{m}\n' for m in masks)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        work = Path(directory)
        archived('K53', ['exact.cpp'], work)
        archived('N17', ['solve.cpp', 'extra.inc', 'tighten.inc', 'build_strong.py', 'build_tight.py'], work)
        for script in ['build_strong.py', 'build_tight.py']:
            subprocess.run([sys.executable, script], cwd=work, check=True)
        for arm, source in [('N17', '.tight.cpp'), ('K53', 'exact.cpp')]:
            start = time.monotonic()
            exe = work / arm
            subprocess.run(['c++', '-std=c++17', '-O3', source, '-o', exe], cwd=work, check=True)
            env = dict(os.environ, TA_STRENGTH='1', TA_BRANCH='1', TA_BAND='-1', TA_MIX='0')
            result = subprocess.run([exe, '150', '1782'], cwd=work, input=payload, text=True, capture_output=True, env=env, check=True)
            visits = []
            for mask, row in zip(masks, result.stdout.splitlines(), strict=True):
                number, floor, status, nodes = map(int, row.split())
                require(number == mask and status == -1, f'{arm} mask {mask} did not close')
                visits.append(nodes)
            print(f'{arm} excluded {len(visits)} at H=1782; maximum visits {max(visits)}; seconds {time.monotonic()-start:.2f}', flush=True)


if __name__ == '__main__':
    main()
