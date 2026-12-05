"""Check actual earliest complete answers and only their contemporaneous code."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import oracle

HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    manifest = oracle.load(HERE / 'early-checkpoints/manifest.json')
    assert len(manifest['snapshots']) == 6
    for row in manifest['snapshots']:
        arm, phase = row['arm'], row['phase']
        history = oracle.load(HERE / 'records' / arm / str(phase) / 'checkpoint-history.json')
        first = next(i for i, item in enumerate(history)
                     if (item['primary'], item['false']) == (history[-1]['primary'], history[-1]['false']))
        entry = history[first]
        assert row['history_index'] == first
        assert row['receipt'] == entry['receipt']
        assert row['original_commitments'] == entry['sha256']
        with tempfile.TemporaryDirectory(prefix='xfactor-early-') as temp:
            desk = Path(temp)
            shutil.copytree(HERE / 'common', desk, dirs_exist_ok=True)
            if phase == 2:
                shutil.copy2(HERE / 'BULLETIN.md', desk)
            for name, identity in row['files'].items():
                source = (HERE / identity['path']).resolve()
                assert source.is_relative_to(HERE)
                data = source.read_bytes()
                assert digest(data) == identity['published_sha256'], (arm, phase, name)
                assert b'/Users/' not in data
                if name in entry['sha256']:
                    assert identity['sealed_sha256'] == entry['sha256'][name]
                # None of the archived scientific files requires path normalization.
                assert identity['published_sha256'] == identity['sealed_sha256']
                target = desk / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            answer = oracle.load(desk / 'answer.json')
            expected = oracle.grade(answer, phase)
            assert all(value == 'correct' if isinstance(value, str)
                       else not value['false'] and not value['missing']
                       for value in expected.values()), (arm, phase, expected)
            (desk / 'answer.json').unlink()
            subprocess.run([sys.executable, '-B', row['command']], cwd=desk,
                           check=True, stdout=subprocess.PIPE, text=True)
            assert oracle.grade(oracle.load(desk / 'answer.json'), phase) == expected
        print(f"{arm}/{phase}: original {row['receipt']['elapsed']:.3f}s answer and contemporaneous code replay; "
              f"report {'present' if row['report_present'] else 'absent'}")


if __name__ == '__main__':
    main()
