"""Verify blind engineering evidence as bytes, without loading it as code."""
from pathlib import Path
import hashlib
import json
import sys
import time

if not __debug__:
    raise RuntimeError("Run with assertions")


def verify(base):
    start = time.process_time()
    elapsed = time.perf_counter()
    index_path = base / 'engineering-evidence.json'
    raw = index_path.read_bytes()
    sha = lambda x: hashlib.sha256(x).hexdigest()
    assert sha(raw) == 'cab7a9a2dc0736b86f79024b80250ab3b38a7a3f38abb5e198aa4983d3f16ddc'
    index = json.loads(raw)
    root = base / 'engineering'
    assert set(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()) == set(index)
    for rel, digest in sorted(index.items()):
        src = root / rel
        assert src.resolve().is_relative_to(root.resolve())
        assert sha(src.read_bytes()) == digest
    assert len(index) == 81
    assert index['support/question.md'] == '6122db3786034789680389a99262398c7d7a32d7cb4b19dc10880d7605b5a3e5'
    print("Verified all", len(index), "digests and exact inventory.")
    seen = {}
    scripts = set()
    for i in range(1,21):
        key = 'paper-%02d'%i
        assert (root / key / 'paper.txt').read_text().strip() == key
        group = tuple(sorted((k.split('/',1)[1],v) for k,v in index.items()
                             if k.startswith(key+'/') and k!=key+'/paper.txt'))
        assert len(group)==3 and sum(k=='report.md' for k,_ in group)==1
        scripts.update(v for k,v in group if k.startswith('evidence/') and k.endswith('.py'))
        seen.setdefault(group, []).append(key)
    assert len(seen)==10 and len(scripts)==20
    pairs = [(1,15),(2,17),(3,13),(4,7),(5,10),(6,19),(8,14),(9,20),(11,18),(12,16)]
    assert list(seen.values()) == [['paper-%02d'%i, 'paper-%02d'%j] for i,j in pairs]
    print("Identical report and evidence bytes")
    for members in seen.values():
        print(*members)
    print("Distinct submitted Python files", len(scripts))
    print("Python",sys.version.split()[0],"CPU seconds %.5f elapsed %.5f" %
          (time.process_time()-start,time.perf_counter()-elapsed))


if __name__=='__main__':
    verify(Path(sys.argv[1]))
