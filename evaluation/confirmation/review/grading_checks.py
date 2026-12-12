"""Fresh reviewer tests of the public answer contract and partial-credit dependencies."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as Q
import itertools as it, json, random, sys, time, math, copy
here=Path(__file__).resolve().parent
source=here.parent/'confirmation'
sys.path.insert(0,str(source))
import tasks
freeze=json.loads((here.parent.parent/'evaluation/confirmation/freeze.json').read_bytes())
data={s:json.loads((here/f).read_bytes()) for s,f in [('R04','fast04.json'),('R05','check05.json'),('R06','derive06.json')]}
plans={
'R04':['anchor','first','lost','old','c2','c2 h2','c3','c3 h3','raw','axes','necklaces','symmetric','bracelets'],
'R05':['variance','old poly','poly gap','low','high','zlo mixlo','zhi mixhi','dlo','dhi','low zlo mixlo dlo','high zhi mixhi dhi'],
'R06':['full','stock','original','exposed','failure','opening','policy','policy bill','policy bill','lower refute','lower refute']}
weights={'R04':[6,6,6,8,8,8,8,8,6,8,10,10,8],'R05':[6,8,6,8,8,8,8,8,8,16,16],'R06':[6,6,8,8,8,8,8,8,12,8,20]}
def enc(a):return json.dumps(a,separators=(',',':')).encode()
def rawgrade(s,p):return tasks.grade(s,tasks.decode(p))
def grade(s,a):return rawgrade(s,enc(a))
def points(s,a,n):
    probe=grade(s,a)
    assert probe['score']==n/100 and probe['complete']==(n==100),(s,a,probe,n)
def compare():
    hashes=freeze['artifacts_sha256']
    assert sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()==freeze['bundle_sha256']
    pinned=json.loads((here/'packet.json').read_bytes())['files']
    assert {Path(f['path']).name:f['sha256'] for f in pinned if f['path'].endswith(('md','py','json','txt')) and not f['path'].endswith('freeze.json')}==hashes
    assert all(sha256((source/name).read_bytes()).hexdigest()==h for name,h in hashes.items())
    assert weights==tasks.WEIGHTS
    for s,a in data.items():
        frozen=freeze['tasks'][s]
        p=tasks.packet(s).encode()
        assert hashes[s+'.txt']==frozen['packet_sha256']==sha256(p).hexdigest()
        assert frozen['science_points_in_check_order']==weights[s] and sum(weights[s])==100
        assert json.loads(p.splitlines()[-1]).keys()==a.keys()
        points(s,a,100)
        other=tasks.TRUTH[s]['answer']
        for k in a:
            if k in ['policy','refute','failure']:continue
            if k in ['mixlo','mixhi']:assert sorted(a[k])==sorted(other[k])
            else:assert a[k]==other[k]
        print('agreement',s,'independent bytes',len(enc(a)),'alternative fields',[k for k in a if a[k]!=other[k]],flush=True)
    samples=[]
    for line in (here/'fast04.log').read_text().splitlines()[-9:-1]:
        d,sign,f,axes=line.split(' ',3)
        samples.append([int(d),int(f)]+json.loads(axes))
    assert sorted(samples)==tasks.TRUTH['R04']['samples']
def dependencies():
    total=0
    for s,a in data.items():
        tests=[set(),set(a)]
        for k in a:
            tests.extend([{k},set(a)-{k}])
        for plan in plans[s]:
            p=set(plan.split())
            tests.append(p)
            tests.extend(p-{k} for k in p)
        for fields in tests:
            obj={k:v for k,v in a.items() if k in fields}
            got=grade(s,obj)
            expected=[set(x.split())<=fields for x in plans[s]]
            assert list(got['checks'].values())==expected,(s,fields,got,expected)
            assert got['score']==sum(w*r for w,r in zip(weights[s],expected))/100
            total+=1
        for k in a:
            # Well-formed wrong shape fails only checks depending on that field.
            obj=dict(a);obj[k]=[[0]*512]
            got=grade(s,obj)
            assert list(got['checks'].values())==[k not in x.split() for x in plans[s]]
            total+=1
    print('isolated/missing/shape dependency probes',total,flush=True)
def transport():
    count=0
    for s,a in data.items():
        body=enc(a)
        assert rawgrade(s,body.ljust(32768))['complete']
        field=plans[s][0]
        escaped=b'"'+b''.join(('\\u%04x'%ord(ch)).encode() for ch in field)+b'"'
        invalid=[body.ljust(32769),b'\xff'+body,body+b'\x00',body+b'{}',b'\xef\xbb\xbf'+body,
                 body[:-1]+b','+escaped+b':0}',body[:-1]+b',"report":"ok"}',body.replace(b'{',b'{,',1)]
        invalid += [b'{"'+field.encode()+b'":'+x+b','+enc({k:v for k,v in a.items() if k!=field})[1:] for x in (
            b'false',b'true',b'null',b'"\\u007f"',b'"\\udc80"',b'"\\u0000"',b'"\\u00e9"',b'NaN',b'0E-9',b'-1.0',b'1e999',b'-Infinity',
            b'001',b'1'*5000,b'1000000000000000001',b'-1000000000000000001',b'{}',b'[[[]]]',b'['*6500+b']'*6500,b'['+b'0,'*512+b'1]',b'"'+b'a'*513+b'"')]
        for x in invalid:
            out=rawgrade(s,x)
            assert out['score']==0 and not any(out['checks'].values()),(s,x[:100],out)
            count+=1
        for x in [b'-0',b'-1000000000000000000',b'1000000000000000000',b'"'+b'~'*512+b'"',b'['+b'[],'*511+b'[]]']:
            payload=b'{"'+field.encode()+b'":'+x+b','+enc({k:v for k,v in a.items() if k!=field})[1:]
            assert rawgrade(s,payload)['score']==(100-weights[s][0])/100,(s,x[:100])
            count+=1
    print('transport probes',count,flush=True)
def language():
    s='R04';a=data[s]
    d=json.loads(tasks.packet(s).split('\nData\n')[1].splitlines()[0])
    before={b for x in d['blocks'] for b in (x,x[::-1])}
    after=before|{d['add'],d['add'][::-1]}
    def allowed(w,S):
        v=w*(1+(max(map(len,S))+len(w)-1)//len(w))
        return all(t not in v for t in S)
    first=a['first'][0]
    ws=[''.join(x) for x in it.product('01',repeat=first)]
    lost={w for w in ws if allowed(w,before) and not allowed(w,after)}
    assert len(lost)==a['first'][1]-a['first'][2]
    assert all(grade(s,{'lost':w})['score']==0.06 for w in lost)
    # All binary witnesses checked against the exported grader's loss predicate.
    assert {w for w in ws if tasks._language({'lost':w},tasks.TRUTH[s],d)[2]}==lost
    for p in (2,3):
        field='c'+str(p)
        c=a[field];n=len(c)
        # Change the first residual possible only after n-1 clean equations.
        F=tasks.TRUTH[s]['terms']
        mat=[[x%p for x in F[i:i+n]]+[int(i==n-1)] for i in range(n)]
        for j in range(n):
            u=next(i for i in range(j,n) if mat[i][j])
            mat[j],mat[u]=mat[u],mat[j]
            mat[j]=[x*pow(mat[j][j],-1,p)%p for x in mat[j]]
            for i in range(n):
                if i!=j:mat[i]=[(x-mat[i][j]*y)%p for x,y in zip(mat[i],mat[j])]
        bad=[(x+r[-1])%p for x,r in zip(c,mat[::-1])]
        residuals=[(F[i+n]-sum(x*y for x,y in zip(bad[::-1],F[i:i+n])))%p for i in range(100)]
        assert residuals[:n-1]==[0]*(n-1) and residuals[n-1]
        points(s,{**a,field:bad},84)
        points(s,{**a,field:c+[0]*(100-n)},92)
        points(s,{**a,field:c+[0]*(101-n)},84)
        points(s,{**a,field:[c[0]+p]+c[1:]},84)
        # Multiply the recurrence polynomial by X-1, yielding a nonminimal but valid recurrence.
        long=[(u-v)%p for u,v in zip(c+[0],[-1]+c)]
        points(s,{**a,field:long},92)
    points(s,{**a,'axes':a['axes'][::-1]},92)
    points(s,{**a,'symmetric':0,'bracelets':a['necklaces']//2},82)
    points(s,{**a,'necklaces':a['necklaces']+1440},90)
    print('binary witnesses checked',len(ws),'valid',len(lost),'recurrence and lifted-count probes passed',flush=True)
def bernstein_nonnegative(C,l,h,remaining=48):
    # Exact positivity and negativity witnesses, independent of Sturm chains.
    d=len(C)-1
    B=[sum(c*math.comb(i,j)*l**(i-j)*h**j*math.comb(d-i,k-j) for i,c in enumerate(C) for j in range(i+1) if 0<=k-j<=d-i) for k in range(d+1)]
    if min(B)>=0:return True
    if min(B[0],B[-1])<0:return False
    if not remaining:return None
    m=Q(l+h,2)
    left=bernstein_nonnegative(C,l,m,remaining-1)
    if left==False:return False
    right=bernstein_nonnegative(C,m,h,remaining-1)
    if right==False:return False
    return None if None in (left,right) else True
def optical():
    s='R05';a=data[s]
    partial={'gap':a['gap']}
    points(s,partial,0)
    points(s,{**partial,'poly':a['poly']},6)
    points(s,{k:a[k] for k in ['variance','old','poly']},14)
    # Weaken a pointwise valid bound just enough to meet the uniform threshold only at one endpoint.
    weak=[50*x for x in a['dlo']];weak[0]-=a['dlo'][-1]
    d=json.loads(tasks.packet(s).split('\nData\n')[1].splitlines()[0])
    E=[sum(Q(x*(u+z*v),d['divisor']*weak[-1]) for x,(u,v) in zip(weak,d['corrected'])) for z in [-1,1]]
    assert E[0]>Q(39,100)>E[1]
    points(s,{**a,'dlo':weak},76)
    points(s,{**a,'mixhi':a['mixlo']},76)
    points(s,{**a,'zhi':[1,1]},76)
    points(s,{**a,'high':[-7,-12]},76)
    points(s,{**a,'low':[-1,1]},76)
    points(s,{**a,'poly':[20,12]},86)
    scale=copy.deepcopy(a)
    for f in ['old','gap','low','high','zlo','zhi','dlo','dhi']:scale[f]=[13*x for x in scale[f]]
    for f in ['mixlo','mixhi']:scale[f]=[[2*x,2*d,3*w,6*v] for x,d,w,v in a[f] for _ in range(2)]
    points(s,scale,100)
    # A valid distribution meeting only a partial threshold on a nonoptimal drift.
    zgrid=[-1,1]
    mix=[[0,1,103,1040],[2,1,541,1950],[3,1,8,195],[8,1,1301,3120],[12,1,1291,7800]]
    points(s,{**a,'zhi':zgrid,'mixhi':mix},84)
    # Defeat coarse sampling by perturbing a tangent dual with vanishing drift slope.
    large=10**12
    q=[x*large for x in a['dhi']]
    q[0]-=1
    points(s,{**a,'dhi':q},76)
    rnd=random.Random(1171);stats={True:0,False:0,None:0}
    for n in range(360):
        l,h=rnd.choice([(0,4),(8,12)])
        # Shifted random polynomial, to avoid dominance by the highest power.
        c=[rnd.randrange(-1234,1235) for i in range(5)]
        c[4]=rnd.choice([0,c[4]])
        m=(l+h)//2
        coeffs=[sum(c[i]*math.comb(i,j)*(-m)**(i-j) for i in range(j,5)) for j in range(5)]
        expected=bernstein_nonnegative(coeffs,l,h)
        stats[expected]+=1
        if expected is not None:
            assert tasks._nonnegative(coeffs,l,h)==expected,(coeffs,l,h,expected)
    # (x^2-k)^2 has interior irrational double roots for many k. Splitting either way changes the verdict.
    for l,h in [(0,4),(8,12)]:
        for k in range(l*l+1,h*h,3):
            for delta in (-1,0,1):
                coeffs=[large*k*k+delta,0,-2*k*large,0,large]
                assert tasks._nonnegative(coeffs,l,h)==(delta>=0)
    print('optical alternatives and invalid submissions passed, random exact sign checks',stats,flush=True)
if __name__=='__main__':
    start=time.process_time()
    compare();dependencies();transport();language();optical()
    print('complete CPU',time.process_time()-start,flush=True)
