from prepare import *
cases=replay.read_proof(Path('evidence/trees.txt').read_text(),rows)
assert all(w==0 and m in openpairs for w,m in cases)
added={m for w,m in cases}
known={m for m in pairs if any(not (mask & ~m) for kind,mask in old)}
assert known.isdisjoint(added) and len(known)==56
print('new',len(added),[pairs[k] for k in pairs if k in added],flush=True)
print('remaining',len(openpairs)-len(added),[pairs[k] for k in openpairs if k not in added],flush=True)
exe='build/check'
replay.check(exe,payload,cases,1782)
replay.check(exe,payload,cases,1783)
key=max(cases,key=lambda k:len(cases[k]))
if len(cases[key])>1:
    replay.check(exe,payload,{key:[(-1,-1)]},1782,'unsupported leaf')
    replay.check(exe,payload,{key:cases[key][:-1]},1782,'bad tree length')
    print('Deliberately missing branches rejected')
