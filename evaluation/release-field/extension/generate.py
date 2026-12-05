"""Export P86 search splits. The independent checker needs only the resulting trees."""
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from replay import DATA, HERE, RECORDS, instance, release_masks


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'unexpected archived source marker {old}')
    return text.replace(old, new)


def main():
    ops, starts = instance()
    groups = [sorted((i for i, (m, p) in enumerate(ops) if m == k), key=starts.__getitem__) for k in range(15)]
    lines = [[p for m, p in ops], *groups]
    header = ''.join(' '.join(map(str, row)) + '\n' for row in lines)
    with tarfile.open(RECORDS / 'P86/2/evidence.tar.gz') as archive:
        materials = {name: archive.extractfile(name).read() for name in ['maximal.json', 'stronger.py', 'proof.cpp']}
    cases = json.loads(materials['maximal.json'])
    releases = list(release_masks(cases))
    trees = {}
    with TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        work = Path(directory)
        for name in ['stronger.py', 'proof.cpp']:
            (work / name).write_bytes(materials[name])
        subprocess.run([sys.executable, 'stronger.py'], cwd=work, check=True)
        for enhanced, name in [(False, 'proof.cpp'), (True, '.strong.cpp')]:
            source = (work / name).read_text()
            source = source.replace('return -1;', 'return leaf();')
            source = replace_once(source, 'int search(Graph& g)', 'int leaf(){fprintf(stderr,"L "); return -1;}\nint search(Graph& g)')
            source = replace_once(source, 'g[ba].push_back(bb)', 'fprintf(stderr,"%d,%d ",ba,bb);g[ba].push_back(bb)')
            source = replace_once(source, 'puts("");', 'fputc(\'\\n\',stderr);puts("");')
            (work / 'trace.cpp').write_text(source)
            subprocess.run(['c++','-std=c++17','-O3','trace.cpp','-o','trace'],cwd=work,check=True)
            batch=[(m, row['nodes']) for m,row in zip(releases,cases,strict=True) if row['enhanced']==enhanced]
            result=subprocess.run([work/'trace',str(max(limit for _,limit in batch))],input=header+''.join(f'{m}\n' for m,_ in batch),text=True,capture_output=True,check=True)
            for (mask,limit),status,tree in zip(batch,result.stdout.splitlines(),result.stderr.splitlines(),strict=True):
                key,verdict,_,visits=status.split()
                if int(key)!=mask or verdict!='excluded' or not 0<int(visits)<=limit:
                    raise ValueError(status)
                trees[mask]=tree.split()
    (HERE/'branches.json').write_text(json.dumps({m:trees[m] for m in sorted(trees)},separators=(',',':'))+'\n')


if __name__ == '__main__':
    main()
