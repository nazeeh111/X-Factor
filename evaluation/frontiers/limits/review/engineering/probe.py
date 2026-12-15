"""Produce and verify a counterexample to checking only the added node."""
from collections import deque
from pathlib import Path
import os
import tempfile
import subprocess
import resource
resource.setrlimit(resource.RLIMIT_CPU,(12,13))
E = [tuple(map(int,t.split())) for t in Path('ports.txt').read_text().splitlines()]
V = range(42)
# Stop at the first assignment passing only the added vertex test.
source=Path('output/direct.cpp').read_text()
assert source.count('++fullNew;')==1
source=source.replace('test<2>(); test<3>(); test<4>();','test<4>();')
source=source.replace('++fullNew;', '''
        for(int q:s) cout<<q<<' ';
        cout<<u<<' '<<v<<' '<<x<<' '<<y<<' ';
        for(int i=0;i<41;++i)if(C&bit(i))cout<<i<<' ';
        cout<<endl;
        exit(0);
''')
with tempfile.NamedTemporaryFile(dir='output') as f:
    subprocess.run(['c++','-std=c++17','-O3','-fno-modules','-x','c++','-','-o',f.name],
                   input=source,text=True,check=True,env=dict(os.environ,TMPDIR=os.path.abspath('output')))
    data=list(map(int,subprocess.check_output([f.name],input=Path('ports.txt').read_bytes()).split()))
assert len(data)==16
D=list(zip(data[:8:2],data[1:8:2]))
R=list(zip(data[8:12:2],data[9:12:2]))
C=data[12:]
assert len(set(D))==4 and set(D)<=set(E)
assert all(tuple(sorted(edge)) not in E for edge in R)
print('lost',D,'rewires',R,'new neighbors',C)
H = [set() for _ in V]
for u,v in list(set(E)-set(D)) + R + [(41,c) for c in C]:
    assert u!=v and v not in H[u]
    H[u].add(v)
    H[v].add(u)
assert all(len(s)==4 for s in H)
bad=[]
for u in V:
    d={u:0}
    q=deque([u])
    while q:
        t=q.popleft()
        for v in H[t]:
            if v not in d:
                d[v]=1+d[t]
                q.append(v)
    assert len(d)==42
    bad.extend((u,v,d[v]) for v in V if v>u and d[v]>3)
print('bad pairs',len(bad),'first',bad[0])
assert bad and all(v!=41 for _,v,_ in bad)
