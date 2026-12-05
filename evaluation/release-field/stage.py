"""Stage one timed desk or restore the last accepted seal to a fresh desk."""
import argparse
import importlib.util
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'field-research' / 'ta32'
spec = importlib.util.spec_from_file_location('release_stage', HERE.parent / 'release-study' / 'stage.py')
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)
REVISIONS = {'N17':None, 'K53':runtime.FROZEN, 'P86':'e1beacfbd15a61e8723a2fe1b7e52704931fec02'}


def stage(label, phase):
    area = HERE / '.work' / label
    desk = area / str(phase)
    shutil.copytree(HERE / 'common', desk)
    for name in ('ta32.txt', 'DATA-LICENSE.txt', 'verify.py', 'witness.json'):
        shutil.copy2(PRIOR / name, desk / ('incumbent.json' if name == 'witness.json' else name))
    if REVISIONS[label]:
        runtime.deploy(desk / 'engine', REVISIONS[label])
    if phase == 2:
        shutil.copy2(HERE / 'BULLETIN.md', desk)
        for snap in sorted((area / '1' / 'receipts').glob('*'), reverse=True):
            if (snap / 'receipt.json').exists():
                for path in snap.iterdir():
                    if path.name == 'receipt.json':
                        continue
                    if path.is_dir():
                        shutil.copytree(path, desk / path.name)
                    else:
                        shutil.copy2(path, desk / path.name)
                break
    print(desk)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('label', choices=REVISIONS)
    parser.add_argument('phase', type=int, choices=(1, 2))
    args = parser.parse_args()
    stage(args.label, args.phase)
