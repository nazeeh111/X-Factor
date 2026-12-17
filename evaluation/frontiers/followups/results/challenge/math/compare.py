"""Read anonymous evidence as data only and compare with the independent outputs."""
from pathlib import Path
from collections import Counter
import hashlib,sys,json,csv
from functools import lru_cache
root=Path(__file__).resolve().parent
evidence=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[1]/'recovery3/follow-review/math'
def read(name):return (root/(name+'.txt')).read_text().splitlines()
def report(d,file):return (evidence/f'paper-{d:02d}/evidence'/file).read_text().splitlines()
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
@lru_cache(maxsize=512)
def direct(m,a,b,c):
    assert 1<m<a<b<c<=500000 and m<=10000 and a-m<=7
    mask=(1<<(c+m))-1
    members=1
    for g in (m,a,b):
        assert members>>g & 1==0
        factor=g
        while factor<c+m:
            members=(members | members<<factor)&mask
            factor*=2
    assert members>>(c-1)&1==0
    D=(members>>c).bit_count()
    L=members.bit_count()-D
    q=1+(c-1)//m
    return L,D,3*L+q*(m-D)-c
def inventory():
    known=json.loads((evidence.parent/'math-evidence.json').read_text())
    actual={str(p.relative_to(evidence)):digest(p) for p in evidence.rglob('*') if p.is_file()}
    assert known==actual
    absent=[]
    for i in range(1,25):
        k=f'paper-{i:02d}'
        assert (evidence/k/'paper.txt').read_text().strip()==k
        if k+'/report.md' not in known:absent.append(i)
    print('Manifest matches',len(known),'files. Missing reports',absent)
    assert absent==[1,5,12,15]
    for a,b in [(3,24),(7,16)]:
        assert known[f'paper-{a:02d}/report.md']==known[f'paper-{b:02d}/report.md']
    files=[k for k in known if Path(k).suffix in ['.cpp','.py','.hpp']]
    print('Sources',len(files),'distinct',len(set(known[x] for x in files)))
def patterns():
    data={}
    for line in read('patterns')[1:]:
        r=list(map(int,line.split()))
        data[r[0],r[1]]=r
    for k,initial in [(6,3),(20,5)]:
        rows=list(csv.DictReader(report(k,'results.csv')))
        assert [int(v['Q']) for v in rows]==list(range(initial,256))
        for x in rows:
            i=int(x['Q']);w=data[6,i]
            for col,p in [('cells',2),('negative_bound',3),('survivors',4),('max_a',6),('raw_offsets',7),
                          ('primitive_ranges',8),('eligible_offsets',10),('max_c',11),('min_E',12),
                          ('sum_L',13),('sum_D',14),('sum_E',15)]:
                if col in x:
                    assert int(x[col] or '-1')==w[p],(k,i,col,x[col],w[p])
            if x['min_E']:
                m,d,b,c=(int(x[col]) for col in ('m','d','b','c'))
                assert direct(m,m+d,b,c)[2]==w[12] and (c-1)//m+2==i
        print(k,'row comparisons',len(rows),'totals for cells, negative, residual, raw, eligible',
              [sum(data[6,i][p] for i in range(initial,256)) for p in [2,3,4,7,10]])
    lines=report(17,'finite.log')[1:]
    assert len(lines)==228
    cumulative=[0]*22
    for i,row in enumerate(lines,3):
        obs=list(map(int,row.split()));w=data[17,i]
        for p,v in enumerate(w):
            if p in (6,11): cumulative[p]=max(cumulative[p],v)
            else:cumulative[p]+=v
        c=cumulative
        calc=[i-1,c[2],c[4],c[5],c[7],c[9],c[7]-c[9]-c[10],c[10],c[6],c[11],*c[16:22]]
        assert calc==obs[:16],(17,i,calc,obs)
        assert direct(*obs[16:20])[2]==obs[20]
    print(17,'cumulative rows',len(lines),'final',calc)
def polygons():
    result={};ranges=[]
    for line in read('polygons'):
        if line.startswith('R '):ranges.append(line[2:]);continue
        if line.startswith('conductors'):
            assert line=='conductors 18794'
            continue
        if line.startswith('paper'):continue
        x=list(map(int,line.split()));result[x[0],x[1]]=x
    other=report(19,'ranges.txt')
    assert Counter(other)==Counter(ranges),(len(other),len(ranges),(Counter(other)-Counter(ranges)).most_common(2),(Counter(ranges)-Counter(other)).most_common(2))
    print('19 residual cells matched as multisets',len(other))
    for paper,filename,n in [(14,'finite.log',127),(19,'cover.log',198)]:
        rows=report(paper,filename)[1:n-2]
        assert len(rows)==n-3
        for i,line in enumerate(rows,4):
            got=list(map(int,line.split()))
            w=result[paper,i]
            v=[i,w[2],w[3],w[4],w[7],w[10],w[6]] if paper==14 else [i,w[2],w[3],w[5],w[6],w[7],w[10],w[12],w[11]]
            assert got==v,(paper,i,got,v)
        total=lambda p:sum(result[paper,i][p] for i in range(4,n+1))
        sums=[total(j) for j in [13,14,15]]
        assert sums==([608039953,91999044,416985662] if paper==14 else [1577372322,140372613,1306379749])
        assert [total(j) for j in range(16,22)]==([0,15635,48510,203996,462480,1304356] if paper==14 else [2110,193160,269138,354297,251805,386064])
        print(paper,'by-depth matches',len(rows),'totals',total(2),total(7),total(10),'sums',sums)
    assert [result[21,i][2] for i in (4,5,6)]==[21,38,64]
    assert [result[21,i][10] for i in (4,5,6)]==[6292,13712,23802]
    print(21,'q=4..15 eligible',sum(result[21,i][10] for i in range(4,16)))
    assert all(result[19,i][5]==0 for i in range(40,101))
    print('04 q=40..100 cells with no residual integer checks',sum(result[19,i][2] for i in range(40,101)))
def fields(line,n=2):
    words=line.split()
    end=words.index('min') if 'min' in words else len(words)
    return dict(zip(words[n:end:2],map(int,words[n+1:end:2])))
def boxes():
    z={}
    for row in read('boxes'):
        line=row.split()
        z[line[0],int(line[1])]=fields(row)
        z[line[0],int(line[1])]['min']=int(line[line.index('min')+1]) if 'min' in line else None
    for k in (11,23):
        for line in report(k,'results.txt')[1:]:
            label,d,*v=line.split()
            x=z['11,23-'+label,int(d)]
            vals=[x[col] for col in ('hits','sumE','shared','aligned','attained','maxc','min')]
            assert vals==[int(a) if a!='NA' else None for a in v[:7]]
            if x['hits']:
                m,a,b,c,L,D=map(int,v[7:])
                assert direct(m,a,b,c)==(L,D,x['min'])
        print(k,'finite hits',sum(x['hits'] for (t,_),x in z.items() if t.startswith('11')))
    for row in report(9,'check.log')[:-1]:
        d,t,*_=row.split()
        x=z['09-'+t,int(d)]
        for k,v in fields(row).items():
            assert v==x[dict(triples='primitive',valid='hits',max_c='maxc').get(k,k)]
        assert x['min']==int(row.split(' min ')[1].split()[0])
        m,a,b,c,L,D=map(int,row.split()[-6:])
        assert direct(m,a,b,c)==(L,D,x['min'])
    print('09 finite hits',sum(x['hits'] for (t,_),x in z.items() if t.startswith('09')))
    for d,expect in enumerate([(52,143,50,5,5,0),(26772,87105,507,13,4,0),(1562118,3062064,2304,25,3,0),
                                (26879361,49557298,7220,38,2,0),(364510648,396592051,16854,54,0,1)],2):
        x=z['08,10-small',d]
        assert tuple(x[k] for k in ('hits','badcuts','maxc','maxq','min','zeros'))==expect
    assert [tuple(map(int,x.split()[2::2])) for x in read('nearby')]==[
        (89508,14,0,14,14,140,1722,19),(2213101,145174,9543,135631,99,24071,2378402,16),
        (10277717,3274183,288484,2985699,99,33885,3354191,14),(29764194,14778819,1875171,12903648,99,40679,4026712,18)]
    print('08,10 all five short ranges and 08 all four long ranges matched')
def other():
    t=read('labels')
    assert t[-1].endswith('8296aaeabc156542b4f354f7c7f95fafcdd9871345efddd09efbb2686fc1ec44')
    assert [fields(x)['hits'] for x in t if x.startswith('13-as-filed')]==[130020,34388825,1511231309]
    assert [fields(x)['hits'] for x in t if x.startswith('22-relaxed')]==[28667,18721337,1196170944,14735309343]
    assert sum(fields(x)['hits'] for x in t if x.startswith('22 '))==51916828
    print('13 reported restricted totals matched. 22 all main and relaxed totals and per-triple digest matched.')
    for d,row in enumerate(report(7,'search.txt')[1:],2):
        words=read('slack')[d-2].split()
        assert words[7:13]==row.split()[1:7],(d,words,row)
        assert words[5]==read('raw16')[d-2].split()[2]
        assert direct(*map(int,row.split()[-1][1:-1].split(',')))[2]==int(words[12])
        assert int(read('raw16')[d-2].split()[12])==0
    print('07 all five search rows incl. minima and raw 16 counts matched')
    for row,tr in zip(read('census'),report(17,'census.log')[1:7],strict=True):
        label,raw,bad,wrong,valid,runs,zeros,maxq,*rest=map(int,tr.split())
        w=row.split()
        assert list(map(int,w[2:13:2]))==[raw,bad,valid,runs,zeros,maxq]
        assert raw-bad-valid==wrong
        assert [int(w[w.index(k)+1]) for k in ('c80','c200','c400','c512','c1024','at2048','conductors')]==rest
    print('17 all six independent census rows matched')
    sm=read('small')
    for limit,tot in [(80,199647),(120,830426),(128,1035439),(200,4644143),(256,10452726)]:
        vals=[z.split() for z in sm if z.startswith('small') and int(z.split()[2])==limit]
        assert len(vals)==6 and sum(int(v[7]) for v in vals)==tot
        print('through',limit,'raw',sum(int(v[3]) for v in vals),'eligible',tot)
    probes=[line.split() for line in sm if line.startswith('diagnostics')]
    print('through 80, reflected misses, present top and D=m',*[sum(int(x[k]) for x in probes) for k in (4,13,15)])
    for x,y in zip([x for x in sm if x.startswith('small') and x.split()[2]=='120'],report(6,'small.csv')[1:],strict=True):
        v=list(map(int,x.split()[1:]))
        assert [v[h] for h in (0,3,4,5,6,7,8,10,11,12,13)]==list(map(int,y.split(',')))
if __name__=='__main__':
    inventory();boxes();patterns();polygons();other()
    print('Distinct reported witnesses checked',direct.cache_info().currsize)
    print('All requested comparisons succeeded.')

