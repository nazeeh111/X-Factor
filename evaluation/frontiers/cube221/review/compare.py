"""Compare a completed offline replay with the recorded execution."""
import argparse
import importlib.util
from pathlib import Path
import re

here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent',here/'replay.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

def stable(data):
    return [re.sub(r' cpu=\S+', '', line.rstrip()) for line in data.splitlines()]

def compare(tag,old,new,certificate=False):
    expected,obtained=stable(old),stable(new)
    if certificate:
        # Extra progress reports depend on the CPU time per representative.
        # The terminal range and all final counters are deterministic locally.
        expected,obtained=expected[-2:],obtained[-2:]
    audit.require(expected==obtained,'counter disagreement '+tag)
    return len(expected)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path,help='retained directory from a full replay')
    p.add_argument('--frontiers',type=Path,default=here.parent.parent)
    a=p.parse_args()
    prior=audit.inputs(a.frontiers.resolve())
    original=audit.read_recorded(prior,a.work)
    terminal={entry[0] for entry in audit.FACES+audit.OTHER}
    complete={}
    rows=0
    for key,out in original.items():
        fresh=(a.work/(key+'.log')).read_text()
        rows+=compare(key,out,fresh,key in terminal)
        complete[key]=fresh
    old=(prior/'gen.log').read_text().splitlines()
    rows+=compare('gen','\n'.join(old[:-1]),(a.work/'gen.log').read_text())
    audit.census(complete,prior,a.work)
    print(f'Matching results from {len(original)+1} commands, {rows} stable lines, '
          f'including both terminal lines of all {len(terminal)} balanced intervals.')

if __name__=='__main__':
    main()
