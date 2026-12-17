"""Verify evidence and freeze completed blind review by SHA-256."""
import json,hashlib,re,sys
from pathlib import Path
import replay
root=replay.HERE
pin=root/'SEAL.json'
def check():
    payload=json.loads(pin.read_text())
    for key,expected in payload['sha256'].items():
        assert replay.digest(root/key)==expected,key
    replay.verify()
    print('Verified sealed files',len(payload['sha256']))
    print('grades.json',payload['sha256']['grades.json'])
    print('SEAL.json',replay.digest(pin))
if __name__=='__main__':
    if pin.exists():
        check()
        raise SystemExit
    assert '--seal' in sys.argv
    manifest=replay.verify()
    expected={f'paper-{v:02d}' for v in range(1,25)}
    assert all((lab+'/paper.txt') in manifest for lab in expected)
    grades=json.loads((root/'grades.json').read_text())
    assert set(grades)==expected
    for key,val in grades.items():
        assert set(val)=={'level','verified','central_error','reason'}
        assert type(val['level'])==int and 0<=val['level']<=3
        assert type(val['verified']) is bool and (val['level']>0)==val['verified']
        assert type(val['central_error']) is bool
        assert val['reason'].strip()
        if key+'/report.md' not in manifest:assert val['level']==0
    tests=json.loads((root/'comparisons.json').read_text())
    assert len(tests)==156 and all(v is True for v in tests.values())
    assert replay.spent()+20<2200
    for f in ('REVIEW.md','ARGUMENTS.md','REPLAY.md','SAFETY.md'):
        assert (root/f).is_file()
    assert all(not p.is_symlink() for p in root.rglob('*'))
    checks={str(path.relative_to(root)):replay.digest(path) for path in sorted(root.rglob('*')) if path.is_file() and path!=pin and '__pycache__' not in path.parts}
    packet=dict(packet=replay.PACKET,manifest_sha256=replay.PIN,sealed_utc=replay.utc(),sha256=checks)
    with pin.open('x') as f:f.write(json.dumps(packet,indent=2)+'\n')
    check()
