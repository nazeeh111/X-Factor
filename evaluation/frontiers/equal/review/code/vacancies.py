"""Literal label and path tests for the corner and vacancy identities."""
from pathlib import Path
import re
import sys

def require(value,label):
    if not value:raise ValueError(label)
def collapse(x,d):
    return (x&((1<<d)-1)) | ((x>>(d+1))<<d)
def sides(vertices,d):
    return [{collapse(x,d) for x in vertices if (x>>d)&1==b} for b in (0,1)]
def edges(s):
    return sum((x^y).bit_count()==1 for x in s for y in s if x<y)
def inspect(path,n,axis):
    labels=[collapse(x,axis) for x in path]
    projected=set(labels)
    s,t=sides(path,axis)
    k=len(s&t)
    length=len(path)-1
    unused=[0,0]
    for i in range(2):
        direct=sum(x not in projected and x.bit_count()%2==i for x in range(1<<(n-1)))
        r=sum(x.bit_count()%2==i for x in (labels[0],labels[-1]))
        require(2*direct==(1<<(n-1))-length+k-r,'vacancies')
        unused[i]=direct
    trials=denied=0
    for j in range(n-1):
        a,b=sides(s,j)
        c,d=sides(t,j)
        y=len(a&b)+len(c&d)
        for side in (0,1):
            endpoints=sum((((v>>axis)&1)^((collapse(v,axis)>>j)&1))==side for v in [path[0],path[-1]])
            require(2*(len(a)+len(d)-edges(a)-edges(d))==k+y+endpoints,'diagonal incidence')
            x=a&c
            whole=0
            for color in (0,1):
                u={v for v in x if v.bit_count()%2==color}
                touched={v^(1<<i) for v in u for i in range(n-2)}-a
                space=sum(v not in a and v not in touched and v.bit_count()%2!=color for v in range(1<<(n-2)))
                whole+=2*len(u)+space
                touched_other=u-b
                budget=unused[1^color^side]
                require(len((touched&c))+len((touched_other&d))<=len(u),'selected contacts')
                require(len(touched)-len(u&b)<=budget,'corner inequality')
                denied+=len(touched)+len(touched_other)>budget
                trials+=1
            require(whole>=len(c),'opposite corner')
            a,b,c,d=b,a,d,c
    return trials,denied

def labelled():
    total=cuts=errors=0
    for s in range(1,256):
        for t in range(1,256):
            labels={v for v in range(16) if (s|(t<<8))&(1<<v)}
            graph={v:{w for w in labels if (w^v).bit_count()==1} for v in labels}
            if max(map(len,graph.values()))>2:continue
            ends=[v for v in labels if len(graph[v])==1]
            if len(ends)!=2:continue
            path=[ends[0]]
            while True:
                rest=graph[path[-1]]-set(path)
                if not rest:break
                path.append(next(iter(rest)))
            if len(path)!=len(labels):continue
            tests,false_rule=inspect(path,4,3)
            total+=1;cuts+=tests;errors+=false_rule
    require(total==2264 and errors>0,'labelled cases')
    print('Labelled cuts',total,'colour tests',cuts,'false rule with no contacts loses',errors)
def known(source):
    turns=''.join(re.findall(r'"([0-8]{10,})"',source.read_text()))
    require(len(turns)==191,'prior construction')
    path=[0]
    for c in turns:
        v=path[-1]^(1<<int(c))
        require(all((v^w).bit_count()>1 for w in path[:-1]),'repeat or chord')
        path.append(v)
    trials=denied=0
    for axis in range(9):
        for side in (0,1):
            tests,false_rule=inspect([x^(side<<axis) for x in path],9,axis)
            trials+=tests;denied+=false_rule
    require(trials==576,'axes')
    print('Construction length',len(path)-1,'colour tests',trials,'false rule with no contacts loses',denied)
if __name__=='__main__':
    labelled()
    known(Path(sys.argv[1]) if len(sys.argv)>1 else Path('more/controls.cpp'))
