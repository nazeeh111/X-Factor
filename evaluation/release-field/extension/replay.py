"""Check the submitted incumbent and post-trial branch certificates from the public inputs."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / 'records'
DATA = HERE.parent.parent / 'field-research/ta32'


def require(test, message):
    if not test:
        raise ValueError(message)


def instance(data=DATA):
    lines = (data / 'ta32.txt').read_text().splitlines()
    require(len(lines) == 31 and lines[0].split() == ['30', '15'], 'expected Ta32 dimensions')
    rows = [list(map(int, line.split())) for line in lines[1:]]
    for row in rows:
        require(len(row) == 30 and sorted(row[::2]) == list(range(15)) and min(row[1::2]) > 0,
                'invalid operation')
    witness = json.loads((data / 'witness.json').read_text())
    require(witness['instance'] == 'ta32js' and witness['makespan'] == 1783, 'incorrect witness metadata')
    starts = witness['starts']
    require(len(starts) == 30 and all(len(row) == 15 for row in starts), 'invalid starts shape')
    times = list(itertools.chain.from_iterable(starts))
    require(all(type(t) is int and t >= 0 for t in times), 'invalid starts')
    ops = [(m, p) for row in rows for m, p in zip(row[::2], row[1::2])]
    end = [s + p for s, (_, p) in zip(times, ops)]
    require(max(end) == 1783, 'incorrect completion time')
    require(all(end[i] <= times[i + 1] for i in range(450) if i % 15 < 14), 'job precedence')
    for i, j in itertools.combinations(range(450), 2):
        if ops[i][0] == ops[j][0]:
            require(end[i] <= times[j] or end[j] <= times[i], 'machine overlap')
    return ops, times


def release_masks(cases):
    for case in cases:
        fixed = case['fixed']
        require(sorted(set(fixed)) == fixed and all(type(m) is int and 0 <= m < 15 for m in fixed),
                'fixed machine IDs')
        yield 32767 ^ sum(1 << m for m in fixed)


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA, help='directory containing ta32.txt and witness.json')
    ops, times = instance(parser.parse_args().data)
    trees = {int(m): t for m, t in json.loads((HERE / 'branches.json').read_text()).items()}
    masks = sorted(trees)
    require(len(masks) == 159 and all(0 <= m < 32768 for m in masks), 'certificate masks')
    require(all(not (a & ~b == 0 or b & ~a == 0) for a, b in itertools.combinations(masks, 2)),
            'nonmaximal member of certificate family')
    header = ''.join(f'{m} {p} {s}\n' for (m, p), s in zip(ops, times))
    payload = header + ''.join(f'{m} {len(t)} ' + ' '.join(t) + '\n' for m, t in trees.items())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        exe = Path(tmp) / 'check'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'check.cpp'), '-o', exe], check=True)
        for horizon in [1782, 1783]:
            result = subprocess.run([exe, str(horizon)], input=payload, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(result.stderr)
            print(result.stdout, flush=True, end='')
        # Replacing the largest tree by a leaf must fail exactly at that leaf.
        challenged = max(trees, key=lambda m: len(trees[m]))
        mutation = subprocess.run([exe, '1782'], input=header + f'{challenged} 1 L\n',
                                  capture_output=True, text=True)
        require(mutation.returncode != 0 and mutation.stderr.strip() == f'unproved leaf, release mask {challenged}',
                'checker accepted the deliberately truncated proof or failed for another reason')
        print('rejected unsupported leaf for mask', challenged)
    covered = {m for m in range(32768) if any(m & ~k == 0 for k in masks)}
    counts = [sum(m.bit_count() == i for m in covered) for i in range(16)]
    require(all(m in covered for m in range(32768) if m.bit_count() <= 11), 'eleven-machine coverage')
    print('covered by number of released machines', counts)
    print('elapsed seconds', round(time.monotonic() - start, 2))


if __name__ == '__main__':
    main()
