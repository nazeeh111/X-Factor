"""Exact independent checks plus isolated replay of vetted, digest-pinned submissions."""
import contextlib,shutil,hashlib,sys,pathlib,json,resource,time,subprocess,tempfile,os
from pathlib import Path
from math import comb
def need(b,msg):
    if not b:raise ValueError(msg)
def cpu(which=resource.RUSAGE_CHILDREN):
    r=resource.getrusage(which)
    return r.ru_utime+r.ru_stime
def launch(directory,cmd,data=b""):
    start,base=time.monotonic(),cpu()
    env={"TMPDIR":str(directory),"HOME":str(directory),"PATH":os.environ.get("PATH",os.defpath),"LC_ALL":"C","CLANG_MODULE_CACHE_PATH":str(directory/"cache")}
    proc=subprocess.run(cmd,input=data,cwd=directory,env=env,capture_output=True,timeout=5400)
    print(" ".join(Path(t).name if "/" in t else t for t in cmd[:2]), "cpu %.4f elapsed %.4f"%(cpu()-base,time.monotonic()-start),flush=True)
    if proc.returncode:
        raise RuntimeError((proc.returncode,proc.stderr.decode(),proc.stdout.decode()))
    return proc.stdout.decode()
def pins(packet):
    files={}
    for name,digest in SEAL.items():
        p=packet/name
        need(not p.is_symlink() and p.resolve().is_relative_to(packet),name)
        d=p.read_bytes()
        need(hashlib.sha256(d).hexdigest()==digest,name)
        files[name]=d
    need(len(files)==102,"file count")
    return files

@contextlib.contextmanager
def temporary():
    t=tempfile.mkdtemp(dir=Path.cwd())
    try:
        yield t
    finally:
        shutil.rmtree(t,ignore_errors=True)
def replay(files,mode="all"):
    spec={2:("integer","intervals"),6:("spectral",),12:("spectral","crosscheck"),15:("spectrum",),16:("intervals","order49","crosscheck"),20:("bands",)}
    ranges={2:("search",[[str(k)] for k in range(2,7)]),6:("upgrade",[["2","6"]]),10:("upgrade",[["2","5"]]),11:("upgrade",[["2","6"]]),12:("upgrade",[[str(k)] for k in range(2,7)]),15:("upgrade",[["2","6"]]),16:("upgrade",[[str(k),"0","82"] for k in range(2,7)]),17:("exhaust",[[str(k),"0","82"] for k in range(2,7)]),18:("loss",[["6"]]),19:("loss",[["6"]]),20:("upgrade",[["2","6"]])}
    plan=[]
    if mode in ("proofs","all"):plan.extend([(18,"six",[[]])]+[(p,"python",[]) for p in spec])
    if mode in ("counts","all"):plan.extend((p,*ranges[p]) for p in ranges)
    if mode=="polys":plan=[(p,"python",[]) for p in spec]
    for p,stem,params in plan:
        name=f"paper-{p:02}/"
        print(name,stem,flush=True)
        with temporary() as t:
            tmp=Path(t).resolve()
            for path,raw in files.items():
                if path.startswith(name) or path=="support/ports.txt":
                    dst=tmp/path.removeprefix(name)
                    dst.parent.mkdir(exist_ok=True,parents=True)
                    dst.write_bytes(raw)
            if stem=="python":
                for src in spec[p]:
                    cmd=[sys.executable,"-IBS"]
                    if p==12 and src=="crosscheck":
                        cmd+=["-c",'import sys,runpy;sys.path.insert(0,"evidence");runpy.run_path("evidence/crosscheck.py",run_name="__main__")']
                    else:cmd+=["evidence/"+src+".py"]
                    output=launch(tmp,cmd)
                    print(output,flush=True)
                    if p in (2,15):
                        need(output==(tmp/"evidence"/(src+".log")).read_text(),name+src)
            else:
                launch(tmp,["c++","-std=c++17","-O3","evidence/"+stem+".cpp","-o","testbin"])
                output=""
                for args in params:
                    raw=launch(tmp,["./testbin"]+args,files["support/ports.txt"])
                    if p==12:raw=raw.strip().splitlines()[-1]+"\n"
                    print(raw.strip(),flush=True)
                    output+=raw
                need(not any(u in output.upper() for u in ("SOLUTION!","FOUND ","WITNESS","INCOMPLETE","DIAMETER AT MOST")),name)
                if stem=="six":
                    need([[int(x) for x in line.split()[1::2]] for line in output.splitlines()]==[[0,201,201,587925,583803,12526536,546,0],[1,402,9246,2551896,1612927,2093082,1067,0],[2,864,864,259200,0,0,0,0]],"case mismatch")
                elif p in (11,15):need(output==files[name+"evidence/upgrade.log"].decode(),name)
                elif p==12:
                    for k,line in enumerate(output.splitlines(),2):
                        need(line.split(" cpu=")[0]==files[name+f"evidence/k{k}.log"].decode().splitlines()[-1].split(" cpu=")[0],k)
                elif p==2:
                    old=(files[name+"evidence/lower.log"]+files[name+"evidence/six.log"]).decode()
                    need([x.split(" cpu ")[0] for x in output.splitlines()]==[x.split(" cpu ")[0] for x in old.splitlines()],name)
                elif p in (6,10):
                    nums=[[int(x) for x in re.findall(r"=(\d+)",line)[:10]] for line in output.splitlines()]
                    rows=[[x[0],x[2],x[3],x[4],x[6],x[7],x[8],x[9]] for x in nums]
                    need(rows==[[2,3321,3321,10,5,5,0,0],[3,88560,8962,112,34,50,0,0],[4,1749060,86922,4276,1084,7589,4,0],[5,27285336,1121187,136565,28131,591351,190,0],[6,350161812,17114058,3856595,857171,62977872,4403,0]][:4 if p==10 else 5],name)
                elif p==16:
                    rows=[[int(x) for x in line.split()[:8]] for line in output.splitlines()]
                    need(rows==[[3321,10,5,0,0,0,0,0],[88560,121,48,0,0,0,0,0],[1749060,4343,3276,36,6,64,5,0],[27285336,141190,132645,1877,475,1669,14,0],[350161812,4007575,3981371,204860,34728,106211,1067,0]],name)
                elif p==17:
                    rows=[[int(x) for x in line.split()[8::2]] for line in output.splitlines() if "tested" in line]
                    need(rows==[[7,0,0],[186,0,0],[10033,0,0],[390883,6,0],[11022452,19,0]],name)
                    for k,line in enumerate([x for x in output.splitlines() if "tested" in x],2):
                        expected=(comb(82,k)+sum(comb(38,j)*comb(6,k-2*j) for j in range(k//2+1)))//2
                        need("tested "+str(expected)+" " in line,name)
                elif p in (18,19):
                    rows=[[int(x) for x in re.findall(r"=(\d+)",l)] for l in output.splitlines()]
                    need(rows==[[2,1687,3321,0,0,0],[3,44404,88560,5,10,0],[4,875174,1749060,80,401,0],[5,13645160,27285336,1873,8369,10],[6,175090682,350161812,109549,578593,32]],name)
                elif p==20:
                    rows=[[int(x) for x in re.findall(r"=(\d+)",l)] for l in output.splitlines()]
                    need(rows==[[2,3321,0,0,0,0],[3,88560,8,8,0,0],[4,1749060,146,194,0,0],[5,27285336,3675,5714,0,0],[6,350161812,218451,399510,0,0]],name)
                else:raise ValueError("unknown replay")

from itertools import combinations
from collections import Counter
from math import factorial
import re

def graph_checks(data):
    edges=[tuple(map(int,t.split())) for t in data.splitlines()]
    need(len(set(edges))==len(edges)==82 and all(0<=u<v<41 for u,v in edges),"bad ports input")
    def rows(n,links):
        g=[0]*n
        for u,v in links:
            need(u<v and not g[u]&(1<<v),"simple")
            g[u]|=1<<v
            g[v]|=1<<u
        return g
    def distances(g):
        n=len(g)
        H=Counter()
        bad=[]
        for i in range(n):
            s=front=1<<i
            d=0
            while front:
                nxt=0
                while front:
                    bit=front&-front
                    front-=bit
                    nxt|=g[bit.bit_length()-1]
                front=nxt&~s
                s|=front
                d+=1
                if front>>i:
                    H[d]+=(front>>i).bit_count()
                    if d>3:bad.extend((i,j) for j in range(i+1,n) if front>>j&1)
            need(s==(1<<n)-1,"disconnected")
        return H,bad
    g=rows(41,edges)
    need(all(x.bit_count()==4 for x in g),"degrees")
    hist,_=distances(g)
    need(hist=={1:82,2:243,3:495},"reference distances")
    score=Counter()
    pairs=Counter()
    signature=[[] for _ in g]
    for e in edges:
        _,far=distances(rows(41,set(edges)-{e}))
        score[len(far)]+=1
        pairs[sum(not set(q)&set(e) for q in far)]+=1
        for i in e:signature[i].append(len(far))
    print("reference",dict(hist),"single damage",sorted(score.items()),"internal",sorted(pairs.items()))
    need((min(score),max(score),sum(score.values()))==(10,29,82),"single deletion")
    need(pairs=={2:5,3:32,4:28,5:4,6:12,8:1},"internal pairs")
    # Any automorphism preserves the incident single-edge damage multiset.
    options=[[j for j,y in enumerate(signature) if sorted(x)==sorted(y)] for x in signature]
    autos=[]
    def extend(mapping,used):
        if len(mapping)==41:
            autos.append(tuple(mapping[j] for j in range(41)))
            return
        choices=[]
        for u in range(41):
            if u in mapping:continue
            cand=[v for v in options[u] if v not in used and all((g[u]>>a&1)==(g[v]>>b&1) for a,b in mapping.items())]
            if not cand:return
            choices.append((len(cand),u,cand))
        _,u,cand=min(choices)
        for v in cand:extend({**mapping,u:v},used|{v})
    extend({},set())
    need(len(autos)==2,"automorphisms")
    invol=next(p for p in autos if p!=tuple(range(41)))
    fixed=sorted((u,v) for u,v in edges if sorted((invol[u],invol[v]))==[u,v])
    need(fixed==[(0,10),(0,26),(10,26),(12,20),(22,37),(29,32)],"fixed edges")
    print("orbits",[(comb(82,k)+sum(comb(6,k-2*j)*comb(38,j) for j in range(k//2+1)))//2 for k in range(2,7)])
    scores=Counter()
    record=None
    for e,f in combinations(edges,2):
        ends=set(e+f)
        if len(ends)!=4:continue
        h,bad=distances(rows(42,(set(edges)-{e,f})|{(u,41) for u in ends}))
        scores[len(bad)]+=1
        if len(bad)==6:record=e,f,h,bad
    need((sum(scores.values()),min(scores),scores[6])==(3075,6,1),"two deletions")
    need(record==((6,12),(16,20),{1:84,2:246,3:525,4:6},[(0,41),(10,12),(10,20),(12,14),(20,30),(26,41)]),"near miss")
    print("best",record)
    # Paper 15 toy-instance generation, original labels then compressed.
    target={tuple(sorted(40 if v==26 else v-(v>26) for v in pair)) for pair in edges}
    test={e for e in target if 40 not in e}|{(0,21),(10,30)}
    h=rows(40,test)
    need(all(v.bit_count()==4 for v in h) and distances(h)[0]=={1:80,2:240,3:460},"control graph")
    examples=Counter()
    for a,b in [(0,0),*combinations(range(41),2)]:
        edges2={tuple(sorted(b if v==a else a if v==b else v for v in pair)) for pair in target}
        losses=len(test-edges2)
        if 2<=losses<=6:examples[losses]+=1
    need(examples=={2:1,3:2,4:2,5:10,6:27},"control cases")
    print("paper-15 fixture",sorted(examples.items()))

def dot(c,y):
    need(len(c)==len(y),"dot dimension")
    return sum(x*z for x,z in zip(c,y))
def f(x):
    return x*x*x+x*x-6*x-3
def expansion(evaluate,degree):
    # Exact Lagrange interpolation on the consecutive nodes 0..degree.
    denom=factorial(degree)
    poly=[0]*(degree+1)
    for j in range(degree+1):
        basis=[1]
        for i in range(degree+1):
            if i!=j:
                basis=[b-i*a for a,b in zip(basis+[0],[0]+basis)]
        m=evaluate(j)*comb(degree,j)*(-1)**(degree-j)
        poly=[y+m*z for y,z in zip(poly,basis)]
    need(all(x%denom==0 for x in poly),"integer coefficients")
    poly=[x//denom for x in poly]
    for j in range(-degree-1,0):
        need(evaluate(j)==sum(a*j**i for i,a in enumerate(poly)),"interpolation")
    return poly

def positive(p,left,right,d,depth=0):
    # Substitute (mid+radius*t)/D. A lower bound on [-1,1] is
    # constant minus the sum of absolute values of all other terms.
    mid=left+right
    radius=right-left
    D=2*d
    q=[p[-1]]
    for i,a in enumerate(p[-2::-1],1):
        q=[mid*x+radius*y for x,y in zip(q+[0],[0]+q)]
        q[0]+=a*D**i
    if q[0]>sum(map(abs,q[1:])):return 1
    need(depth<22 and q[0]>0,"failed exact positivity")
    return positive(p,2*left,mid,D,depth+1)+positive(p,mid,2*right,D,depth+1)

def certify(evaluate,degree,delta,bounds=None):
    if bounds is None:
        bounds=(1000,[(-3000,-2449),(-1000,0),(2000,2450)]) if delta==3 else (100000,[(-306444,-228514),(-122188,17249),(189195,250702)])
    D,intervals=bounds
    pieces=[]
    last=None
    for b,(l,r) in enumerate(intervals):
        need(l<r and (last is None or l>last),"interval order")
        last=r
        ends=[x**3+D*x*x-6*D**2*x-3*D**3 for x in (l,r)]
        need(min(ends)<=-delta*D**3 and max(ends)>=delta*D**3,"cubic endpoint coverage")
        p=expansion(lambda x:evaluate(x,b),degree)
        pieces.append(positive(p,l,r,D))
    return pieces

def moments(a=0):
    # Nonprincipal traces from the first five girth-six moments and tr(B^2).
    m=[50-1,-4,200-16,-64,1400-256,-1024]
    coeff=expansion(lambda x:f(x)**2,6)
    need(coeff[-1]==1,"sixth moment")
    return m+[150+2*a-9-dot(coeff[:-1],m)]
def cert02():
    rows=[[-927949,15263712,82933932,111330993,21649654,-13582696,-3800000],
          [-41093880,-195120506,-259796930,-26155176,84639446,943523,-6400000],
          [88593235,363977481,348064048,-84459852,-61879218,6681791,3800000]]
    S=10**9
    for i,row in enumerate(rows):
        def test(x,b):
            u=S*(b==0)
            v=S*(b==2)
            c=(v,u-7*v//10,v+53*u//100)[i]
            return (1 if i==2 else -1)*(sum(z*x**k for k,z in enumerate(row))-c)
        print("02",i,certify(test,6,3))
    l,m,h=[dot(row,moments()) for row in rows]
    need(l>17*S and 10*m+7*18*S>110*S and 100*h<2436*S,"02 trace")
    print("02 bounds",l,m,h)
def cert15():
    rows=[[-2,103,292,243,25,-30,-7,0,-2482],
          [-18,-102,-194,-48,67,3,-5,-998,533],
          [-529,-2079,-1910,452,325,-34,-19,2923,5813]]
    pairs=[(a,b) for a in range(50) for b in range(50-a)]
    for row in rows:
        def test(x,b):
            return -dot(row,[x**i for i in range(7)]+[int(b==0),int(b==2)])
        pieces=certify(test,6,3,(20,[(-60,-48),(-20,0),(40,50)]))
        pairs=[(a,b) for a,b in pairs if dot(row,moments()+[a,b])<0]
        print("15",pieces,"pairs left",len(pairs))
    need(not pairs,"15 residual")
def cert12(report):
    rows=[[int(x) for x in line.split()] for line in report.splitlines() if re.fullmatch(r'-?\d+(?: -?\d+){10}',line)]
    need(len(rows)==7,"12 table")
    for row in rows:
        def test(x,b):
            return dot(row,[x**i for i in range(7)]+[int(b==0),int(b==2),x*f(x)**2,f(x)**3])
        need(row[9]>=0 and row[10]<=0,"12 signs")
        print("12",certify(test,9,3,(10000000,[(-30000000,-24494897),(-10000000,0),(20000000,24494898)])))
    worst=[]
    for a in range(25):
        m=moments(a)
        for l in range(50):
            for h in range(50-l):
                base=m+[l,h,164-8*a,-27]
                worst.append(min(dot(row,base) for row in rows))
    print("12",len(worst),"triples, max of minima",max(worst))
    need(max(worst)<0,"12 residual")
def walks(y,d):
    p=[1,y,y*y-d]
    while len(p)<6:p.append(y*p[-1]-(d-1)*p[-2])
    return p
def cert06():
    pos=[[39165000,24205859,7628470],[-237732,-1600927,-588812],[89419,134519,89419],[-4913,-25187,0],[695]*3,[-1205,-61,0]]
    neg=[[-38774000,-24317684,-7530072],[264724,1496775,665191],[6900,-162889,-63491],[-4454,9200,9200],[2300,-471,-13],[-547,0,0]]
    for s,tab in [(1,pos),(-1,neg)]:
        def Q(x,y):
            return dot([dot(row,[1,x,x*x-4]) for row in tab],walks(y,4))
        print("06",s,certify(lambda x,b:Q(x,f(x))-s*10**8*(b==2),17,4))
        for d in [3,4]:
            n=53-d
            # Derive the coefficients in the d-basis by triangular elimination.
            t=[[0]*3 for _ in range(6)]
            for j in range(3):
                def col(y):return dot([v[j] for v in tab],walks(y,4))
                p=expansion(col,5)
                for k in range(5,-1,-1):
                    t[k][j]=p[k]
                    p=[a-p[k]*b for a,b in zip(p,expansion(lambda y:walks(y,d)[k],5))]
                need(not any(p),"06 basis")
            base=n*t[0][0]-Q(4,d)
            T=[n*a for a in walks(d,d)]
            if s>0:
                a,c,e=t[2]
                need(a==e and c>=a>=0 and max(t[3]+t[5])<=0,"06 positive")
                hi=base+a*T[2]+(c-a)*2*(d-1)*n+max(t[4])*T[4]
            elif d==3:
                need(max(t[2]+t[5])<=0,"06 negative d=3")
                hi=base+max(t[3])*T[3]+max(t[4])*T[4]
            else:
                need(max(t[5]+t[2][1:]+t[4][1:])<=0 and t[2][0]==6900 and max(t[3])==9200 and t[4][0]==2300,"06 negative d=4")
                hi=base+9200*T[3]
            print("06 n",n,s,hi)
            need(hi<(18 if s>0 else -17)*10**8,"06 trace")
def cert16(report):
    rows=[list(map(int,m[1].split(","))) for m in re.finditer(r'^[LU] = \(([\s\d,\-]+)\)',report,re.M)]
    need(len(rows)==4,"16 table")
    inds=[(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),(1,2),(2,2),(3,2),(0,3),(1,3),(3,3),(3,4),(0,5),(1,5)]
    for i,row in enumerate(rows):
        s=1 if i%2 else -1
        if i<2:
            S=10**6
            def eval16(x,b):
                y=f(x)
                q=x*x-4
                return s*(dot(row,[1,x,q,y,x*y,q*y,x*y*y,q*y*y,(3-x-x*x)*y*y,y**3,x*y**3])-S*(b==2))
            pieces=certify(eval16,10,3)
            trace=[49,-4,-12,-3,-12,-36,-4*9,-12*9,-33*9,-27,-4*27]
            if s>0:trace[6]+=200
        else:
            S=3*10**9
            def eval16(x,b):
                y=f(x)
                V=[3,3*x,3*(x*x-4),3*(3-x-x*x)-y]
                return s*(dot(row,[V[j]*walks(y,4)[k] for j,k in inds])-S*(b==2))
            pieces=certify(eval16,16,4,(1000000,[(-3064435,-2285142),(-1221877,172481),(1891954,2507019)]))
            trace=[3*48]+[-[3,12,36,92][j]*walks(4,4)[k] for j,k in inds[1:]]
            if s>0:trace[6]+=3*6*49
        v=dot(row,trace)
        need((max(row[7:])<=0 and row[6]>=0 and v<18*S) if s>0 else (min(row[6:])>=0 and v>17*S),"16 trace")
        print("16",i,pieces,v)
def cert20():
    L=[93000,236733,73112,23684,-15051,-6542,-2552,1507,638,0,0]
    H=[97700,236766,72777,21337,-14232,-5959,-2346,1339,782,-61,-229]
    def test(x,b):return s*(dot(row,[x**(k%3)*f(x)**(k//3) for k in range(11)])-10**6*(b==2))
    for row,s in [(L,-1),(H,1)]:
        print("20",s,certify(test,10,3))
        base=dot(row,[49,-4,184,-3,-12,-48,-9,-36,-144,-27,-108])
        coeff=[row[6]+4*row[8],row[7],row[8],row[9],row[10]]
        if s<0:
            need(min(coeff)>=0 and base>17*10**6,"20 lower")
        else:
            need(max(coeff[3:])<=0 and coeff[0]==coeff[2] and coeff[1]>=coeff[0]>=0,"20 upper signs")
            base+=coeff[0]*450+(coeff[1]-coeff[0])*200
            need(base<18*10**6,"20 upper")
        print("20 bound",base)
def arithmetic(files):
    t=time.monotonic()
    start=time.process_time()
    graph_checks(files["support/ports.txt"])
    cert02()
    cert06()
    cert12(files["paper-12/report.md"].decode())
    cert15()
    cert16(files["paper-16/report.md"].decode())
    cert20()
    print("Independent python cpu %.4f elapsed %.4f"%(time.process_time()-start,time.monotonic()-t),flush=True)

SEAL={
  "paper-01/evidence/reference.py": "b99a5930aa008d496bca514d285b58e117ed9dad0b184342c3eb026bfe54c453",
  "paper-01/evidence/upgrade.cpp": "6134f634163a8d9f2c8e7d1d81c07ccb2e5f5b63ff11212b9f9293dfcfb47db8",
  "paper-01/paper.txt": "c27e119dbf92d753923b90dbd8bf481e224898538607f9fd254feffea483a764",
  "paper-01/report.md": "b47c4177424b7d979df0c0d020da25a57345923a5bffd50183cab584cb31f966",
  "paper-02/evidence/integer.log": "1f18d640739233ed38d69dc0bed3d98d7c2bf3518b33a785c790fc4a05b31bba",
  "paper-02/evidence/integer.py": "6394b4dd49cbfe2e91f00cea432f22657bef393834428d10764cf8ae4e6588ee",
  "paper-02/evidence/intervals.log": "f888d1a4d68a7e4a204d48276138afb0654ba090591cc0268d068d0d8fed294c",
  "paper-02/evidence/intervals.py": "7b49de6228df82bb4b5a2443de80c2aa9515b828efcacbb9fcc63f47851d3a67",
  "paper-02/evidence/lower.log": "c05555dbfda3cf6b77888a95c375bc94b6dbd44174d6dbb155dd8eb3f753253a",
  "paper-02/evidence/reference.py": "b05f44c7c4a7b724a5bbfca87c83f376f4def9a6cdeb3a302610b8096fb22933",
  "paper-02/evidence/search.cpp": "ff28c71f978db2921de5a19ac2f5d5da44617e67468bcca9ace53778ed594073",
  "paper-02/evidence/six.log": "d1e1388d2903cba44a777d69a65338dc03cd5a06462c92fc1321982af9ec5c2a",
  "paper-02/paper.txt": "c7bd7da0e05e2cc374a28fdbf2d3c42d507d49209ae889f2bcfbc99cf74e59c5",
  "paper-02/report.md": "b5f2c80e79fcc2734207527436d44d8d56b98e6e76792cc7b48f7ef93da32041",
  "paper-03/paper.txt": "c2795ff256af9bd000163937a4469e75a71d0ef81f647235929bc1ea23833dcb",
  "paper-04/paper.txt": "56e1ca42482612cd04888c5731c14844c90e1af880d03e035a7e0b7a6d0765f9",
  "paper-05/evidence/base.py": "f5aa297099bf5dda491d5376aec974413549af5e616d84c163e4ecb91d50ed61",
  "paper-05/evidence/exhaust.cpp": "cb5792108b95bc2364365ba1d0eedfc2f3c90b03f7d31972fc74319efdd45b4d",
  "paper-05/paper.txt": "65d6aa8644b4fc72c1b9e4f55a7ed39169e40979cf9bd7297a32479a4e4c1526",
  "paper-05/report.md": "db8fb6d2cd4840d8a821b50184e0c7db5283a38fcab8f36c04ea8baef4d0adde",
  "paper-06/evidence/reference.py": "b3808a4b92aeccb1b424015bec66740fca95d58372bf59b2a92c5b407ca45f5d",
  "paper-06/evidence/spectral.py": "f2fad872ef442134ddfefbf5371ebd6dc63a464b295881b8b5bcaf10c64ffd25",
  "paper-06/evidence/upgrade.cpp": "7e40eced2de2c0ca55b3af91db2e89636d0f81509b202dada65241326f901e15",
  "paper-06/paper.txt": "36de8c0e4a36ff353b8fb98fec6e2f06c2d74e2f3322c9d0aefc49d9b56431ff",
  "paper-06/report.md": "25a475941db23dd95c12cb69146655f69f6594d6be26241de5161066ce49540e",
  "paper-07/evidence/reference.py": "580d749d981a2d5a26dcfe46f18412bdfc3b529bbd0f65e32a4d47cf4c006951",
  "paper-07/evidence/upgrade.cpp": "36a659ece6b5f3f05b9fcbc379ff5dc423b14c87e768cb2b7065d61a233dbde6",
  "paper-07/paper.txt": "03ab8d9dce1686bf7675fffde6111cbc2417009a8d6664dec9b984ffb25ab3f4",
  "paper-07/report.md": "dc21bbd574b97a7ac0e14c76a59ac207eb31f1500938bc7feafa12ed4327ae89",
  "paper-08/evidence/base.py": "930b613972922334c4083205eee884d478e7378ee262dbc210ed0b55aa7881a0",
  "paper-08/evidence/upgrade.cpp": "c7e0f1a1eda18d02ba0f7a8cf4e35ff73e6eca730206217b8c2461a9ed9ffcc7",
  "paper-08/paper.txt": "c8e45466797cc258905e0796f54206bb900c670926ab985414851893a0125d90",
  "paper-09/evidence/reference.py": "b05f44c7c4a7b724a5bbfca87c83f376f4def9a6cdeb3a302610b8096fb22933",
  "paper-09/evidence/search.cpp": "ff28c71f978db2921de5a19ac2f5d5da44617e67468bcca9ace53778ed594073",
  "paper-09/evidence/six.log": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "paper-09/paper.txt": "4fff67a8a4f3bc21654528a76cbcfc2c343948d01d3a2e185b852249c4074929",
  "paper-09/report.md": "df555efd379c46b73107f95475636700bf30a644bb68ed8b3dd31d85a4c83d12",
  "paper-10/evidence/reference.py": "b3808a4b92aeccb1b424015bec66740fca95d58372bf59b2a92c5b407ca45f5d",
  "paper-10/evidence/upgrade.cpp": "7e40eced2de2c0ca55b3af91db2e89636d0f81509b202dada65241326f901e15",
  "paper-10/paper.txt": "7b01428dc7feacd805685fbb62a1ae3cc2aff804f47c272c7a6f97a7c4e5ed56",
  "paper-10/report.md": "4f5ecde982d9a510a099f933e9e29c60b289fa38151ee0be62488efd2e298c46",
  "paper-11/evidence/upgrade.cpp": "39099d3168c9872f5ae6440f3221643667fff622ce274266c1cb8aa63594e60c",
  "paper-11/evidence/upgrade.log": "cc7afb80e29055328402b11f4f3220b5f08fd76b7581de914a0114379fea511f",
  "paper-11/paper.txt": "34105f244c105e2430021ec0e0bf958ef2d4d98cc9a615d0abe3ddf8df7f9ecc",
  "paper-11/report.md": "c2d52f2da3596e6125cf944f2f617f2ed906c486f309b58f9c77a51db116ea37",
  "paper-12/evidence/crosscheck.py": "d22efc611f37727d479801d479a5cba53a4b2515c9f8eb210de89d740e6ab08f",
  "paper-12/evidence/inspect.py": "4ba08a0269b551918e2d5afdec27aa9b6ace9b855aa5e52a05dcb439b3512dca",
  "paper-12/evidence/k2.log": "8c2074cd9adc6bac9b23173354f20ab77a6fc3e246dedb8b562280a9f5b8c739",
  "paper-12/evidence/k3.log": "4ae35897302592e2eac67d601350c363e0d819b462a62b9fa9d836514c827a15",
  "paper-12/evidence/k4.log": "1c824dd51a436fb9848ced0dcd130f11c45a0b012272d47b00a1f9905adff6cc",
  "paper-12/evidence/k5.log": "633fa31a12e662a97eeb54b71dcc1ae66e16df085571333b32dc68baa90a38fb",
  "paper-12/evidence/k6.log": "fe14c188f8c56d2908e8c1ea5f381cd9c9d69c7ea33d200151b30ff5d36bb1d4",
  "paper-12/evidence/spectral.py": "fb56d3c23f71a362cd341ef2c6d24ec9bd374dc2210c9fe4cbb0426d73c799b8",
  "paper-12/evidence/upgrade.cpp": "57dd03df4a9ca1bbbf6963f270ec831c9733e90c02d759b9e7d2eca2aa6557a1",
  "paper-12/paper.txt": "69f957437188943f36a69a86abd4e5e3a63ce71ae11b42b41da4fc399335811d",
  "paper-12/report.md": "edee056cdaa1ce31252000fead25a22ad58f0b323bf80a27464cc2fcfa1b2e60",
  "paper-13/evidence/base.py": "930b613972922334c4083205eee884d478e7378ee262dbc210ed0b55aa7881a0",
  "paper-13/evidence/upgrade.cpp": "c7e0f1a1eda18d02ba0f7a8cf4e35ff73e6eca730206217b8c2461a9ed9ffcc7",
  "paper-13/paper.txt": "51e0764ce411c6175a2315a71470c39b0c91cbfe8caaf6f238f3d7f608888dbe",
  "paper-14/evidence/inspect.py": "4ba08a0269b551918e2d5afdec27aa9b6ace9b855aa5e52a05dcb439b3512dca",
  "paper-14/evidence/k6.log": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "paper-14/evidence/upgrade.cpp": "57dd03df4a9ca1bbbf6963f270ec831c9733e90c02d759b9e7d2eca2aa6557a1",
  "paper-14/paper.txt": "f74feb4b5d780837f1d5b58dcf9a87261c3141b22a3c1f8ab01ea8afe77c24ba",
  "paper-14/report.md": "5d8bdf53b3e062e3b0b9f54a9692687a2e423327fb297b5198d7e4ae7aa2bfcd",
  "paper-15/evidence/control.py": "c9f516918a687246ee1969482e4d6e9e5c23efd0213abed7a18aed9143ce1d49",
  "paper-15/evidence/reference.log": "dd7465fcc750a1e3891bf7e8c15fc3799f5596b4b88154f61f216d841d552fd2",
  "paper-15/evidence/reference.py": "03d647187e9121af85add359579040f8a525fa8ca77e43889f95f489e60879d4",
  "paper-15/evidence/spectrum.log": "980d0a3058251213a8e8f68640f661b22c81122acdc7f7c4b2e73a1d8dc86d2e",
  "paper-15/evidence/spectrum.py": "e189eba3ad82ff0919c6e5e7a104cf39959bcf5fa85d6e171ce94f2c67859200",
  "paper-15/evidence/upgrade.cpp": "39099d3168c9872f5ae6440f3221643667fff622ce274266c1cb8aa63594e60c",
  "paper-15/evidence/upgrade.log": "cc7afb80e29055328402b11f4f3220b5f08fd76b7581de914a0114379fea511f",
  "paper-15/paper.txt": "18e4cef2a02f2ec9d64c823e62742507048d1bc8730450aa07664f4abaf6c438",
  "paper-15/report.md": "8e5a98fd13d2a108048ed45dd0c4048ff0f5ae306fd648fd5c23a89f420dc3e9",
  "paper-16/evidence/crosscheck.py": "82b43c4b7239cbb17c7f4b1ab11571371e186e8560065106c99e1e2db4f10777",
  "paper-16/evidence/intervals.py": "d30cc4fd77e3cf718eaca7efffec248cab0c7e1bb61c9250b6e49741707b0c70",
  "paper-16/evidence/order49.py": "9d6e57d0d58548221c5229216922c20bc4308b98a1bf0edbf19b8536ef50d30b",
  "paper-16/evidence/reference.py": "580d749d981a2d5a26dcfe46f18412bdfc3b529bbd0f65e32a4d47cf4c006951",
  "paper-16/evidence/upgrade.cpp": "36a659ece6b5f3f05b9fcbc379ff5dc423b14c87e768cb2b7065d61a233dbde6",
  "paper-16/paper.txt": "5f1340c069fbd11da020e065b0d3934b6fd5056a5fd1e0d751d666a4aa62e8fc",
  "paper-16/report.md": "1a8a0acea25bc4d157a2da0c48a0e65fb1ff1a08fd2774a05fa20ed41b777f15",
  "paper-17/evidence/base.py": "f825177f6ad9736db281f43097d687bb481b04ec0c64055db838cc54ed86c478",
  "paper-17/evidence/exhaust.cpp": "cb5792108b95bc2364365ba1d0eedfc2f3c90b03f7d31972fc74319efdd45b4d",
  "paper-17/evidence/pentagon.md": "aa437aeb50268d3137e9fdc2045969b9dc4763f8f1be791be9b89c28587576d4",
  "paper-17/paper.txt": "ac66beeddb12cf9c8e559a0f3dffe1e760d8d948d662ba7f8750f1d2d32ee771",
  "paper-17/report.md": "974e952f8c36e9dab2ccac0baffabb567ad04a911c5fb879879d56f00e1d42ed",
  "paper-18/evidence/loss.cpp": "2602b289af3b851b50c9bbb9c9489dabbb7aff144fbad247b6abbd73417e6832",
  "paper-18/evidence/reference.py": "70272b07bda16ce59b58742479bac47bd7629397350a88b70c76b65ca2d2f383",
  "paper-18/evidence/six.cpp": "7fc4fd1ae569267c3d4a134bd181b9f38489bd9ea825a72f82ddad1f549c9115",
  "paper-18/paper.txt": "f2ba3cf608b0fe8ad83c6747485c40a712ade4b9ac4c23ac97b4441cb9ff673e",
  "paper-18/report.md": "7148a62f353f4e30c7aa20b4ddddb2985912a6f30e9658e48a990564d3e1909d",
  "paper-19/evidence/loss.cpp": "2602b289af3b851b50c9bbb9c9489dabbb7aff144fbad247b6abbd73417e6832",
  "paper-19/evidence/reference.py": "70272b07bda16ce59b58742479bac47bd7629397350a88b70c76b65ca2d2f383",
  "paper-19/paper.txt": "67c408a2da6fd83a8700a91d5d5b108ec15c5ba95e2aeca3656960ee3a0ae31f",
  "paper-19/report.md": "61e7898536b770ed1f86a359a31a1c49129bf754076a799af87eb3ad551cb70e",
  "paper-20/evidence/bands.py": "422d2bd23abffdc4dd289ff44b817db54ad7e59ec537ca8ff21d3b4e79a5902e",
  "paper-20/evidence/bands49.py": "ba984cf32f9cb206ccc7c1d8a088008e91db7cde5724acc5880b3979f6953628",
  "paper-20/evidence/reference.py": "b99a5930aa008d496bca514d285b58e117ed9dad0b184342c3eb026bfe54c453",
  "paper-20/evidence/upgrade.cpp": "6134f634163a8d9f2c8e7d1d81c07ccb2e5f5b63ff11212b9f9293dfcfb47db8",
  "paper-20/paper.txt": "e369e4ab75c962f655efb4c3d7688d4d3f1c1b5f8f8e75beb0eb4e778bf7f793",
  "paper-20/report.md": "e07c1af8ea05a600ab8bcf853c2cdc762ba107b7baf2fc122396a50e9f979389",
  "support/ports.txt": "90db2244be19d0a29320aa7e6db36b83d1c8d8d63bd096807596cc1477196587",
  "support/question.md": "7266a78bf21ff7232f08d001eb0942ccbec085df0075a24cb88221968312b3ec"
}
def independent_cpp(files):
    tests={
        "independent.cpp":[[2,3321,10,0,0,0,0],[3,88560,342,0,0,0,0],
           [4,1749060,19930,31,52,0,0],[5,27285336,780948,879,1632,0,0],
           [6,350161812,22040769,44920,59994,8,0]],
        "girth.cpp":[[0,1296,201,587925,583803,7744954,0],
          [1,2592,9246,2551896,1612927,1638273,0],[2,0,864,259200,0,0,0]]}
    for source,expected in tests.items():
        print("Independent C++",source,flush=True)
        with temporary() as t:
            tmp=Path(t).resolve()
            (tmp/source).write_bytes(Path(__file__).with_name(source).read_bytes())
            launch(tmp,["c++","-O3","-std=c++17",source,"-o","check"])
            value=launch(tmp,["./check"],files["support/ports.txt"] if source=="independent.cpp" else b"")
            print(value,flush=True)
            need([[int(x) for x in line.split()] for line in value.splitlines()]==expected,source+" coverage or solution mismatch")

def main():
    start=time.monotonic()
    if len(sys.argv) not in (2,3) or len(sys.argv)==3 and sys.argv[2]!="--counts":
        raise SystemExit("python3 -IBS verify.py PACKET_DIR [--counts]")
    files=pins(Path(sys.argv[1]).resolve())
    print("Input digests verified",len(files),flush=True)
    arithmetic(files)
    independent_cpp(files)
    replay(files,"proofs")
    if len(sys.argv)==3:replay(files,"counts")
    print("Checks passed. CPU %.4f elapsed %.4f"%(cpu()+time.process_time(),time.monotonic()-start))

if __name__=="__main__":
    main()
