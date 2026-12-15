"""Cross-check the prefix, orientation, and endpoint reductions independently."""
from collections import Counter
from itertools import product, combinations

TURNS=(
    '0120314506210650263143210350236210623607406326012632064830263153'
    '2631203623402362016236075063260126320652362013412013261021562102'
    '630210674601206320126048162013512013261021462102630210675601206'
)

def check(ok,why):
    if not ok:raise ArithmeticError(why)

def reductions():
    possibilities=set()
    for v in range(111,129):
        for x,p in product(range(25),range(3)):
            if (x+p)%2:continue
            f=v-(x+p)//2
            if f>=v:continue
            if v>=115 and f>=102:continue
            if v==114 and f>=101:continue
            if v==113 and f>=100:continue
            if v==112 and f>=99 and 221-v>=109:continue
            possibilities.add((v,x,p,f))
    check({v for v,*_ in possibilities}=={111},'layer size')
    floors=[min(f for _,_,q,f in possibilities if p==q) for p in range(3)]
    check(floors==[99,99,98] and (111,24,2,98) in possibilities,'edge floors')
    print('Endpoint minima',floors,'special case',sorted(u for u in possibilities if u[3]<99))
    counts=Counter()
    for a in range(56,65):
        b=111-a
        for e,f,t in product(range(a),range(b),range(14)):
            if e+f+t<98 or e+f+t>110 or 7*t>e+f or 2*e+t>2*a or 2*f+t>2*b:continue
            if a>=57:
                B,F=b+2,f+2
                check(a+B==113 and a>B and 100<=e+F+t<=112 and 7*t<=e+F and 2*F+t<=2*B and F<B,'catalogue containment')
                counts[a]+=1
            else:
                if e<=42 or (f>48 and f>e):
                    check(f>=44 and e<=(42 if f<=48 else f-1),'55-first cap')
                    counts[55]+=1
                else:
                    check(e>=43 and f<=max(e,48),'56-first cap')
                    counts[56]+=1
    check(len(counts)==10,'all orders')
    print('Scalar oriented possibilities',dict(sorted(counts.items())))
    for v in (55,56):
        low=99-v
        for l in range(28,33):
            r=v-l
            for e,f,u in product(range(l),range(r),range(8)):
                if e+f+u<low or e+f<6*u or 2*e+u>2*l or 2*f+u>2*r:continue
                if l==r and e<f:continue
                check(l>28 or e>=(14 if v==55 else 18),'six-dimensional inputs')
    # These two corners can be adjacent to both missing endpoints.
    # Test every boundary of the optimistic deletion inequality.
    trials=0
    for cap,b,t,n,r in product(range(36,56),range(47,57),range(14),range(40,74),range(24)):
        if not 0<=b-t-n+r<=t:continue
        for s in range(r+1):
            if b-t-n+s<0:continue
            check(-3*s+(b-t-n+s)>=-2*r+b-t-n,'degree cost')
        trials+=1
    print('Deletion comparisons',trials)

def cut(s,axis):
    u,v=set(),set()
    for i in s:(v if i>>axis&1 else u).add((i&((1<<axis)-1))|((i>>(axis+1))<<axis))
    return u,v

def parity(i):return i.bit_count()&1
def edgecount(s):return sum((x^y).bit_count()==1 for x,y in combinations(s,2))

def verify(path,n,axes):
    counts=Counter()
    check(len(set(path))==len(path),'not simple')
    check(all(((x^y).bit_count()==1)==(j==i+1) for i,x in enumerate(path) for j,y in enumerate(path) if j>i),'edge or chord')
    for axis in axes:
        for side in range(2):
            s,t=cut(path,axis)[::1-2*side]
            if not s or not t:continue
            p=sum((z>>axis&1)==side for z in (path[0],path[-1]))
            x=len(s&t)
            check(2*(len(s)-edgecount(s))==x+p,'outer degree')
            if len(path)%2:counts['p'+str(p)]+=1
            projected=[next(iter(set.union(*cut([y],axis)))) for y in (path[0],path[-1])]
            spaces=[]
            for color in (0,1):
                r=sum(parity(y)==color for y in projected)
                missing=sum(parity(i)==color and i not in s|t for i in range(1<<(n-1)))
                check(2*missing==(1<<(n-1))-len(path)+1+x-r,'projected parity')
                spaces.append(missing)
            for j,bottom in product(range(n-1),range(2)):
                a,b=cut(s,j)[::1-2*bottom]
                c,d=cut(t,j)[::1-2*bottom]
                y=len(a&b)+len(c&d)
                diag=0
                for z,w in zip((path[0],path[-1]),projected):
                    diag+=((z>>axis&1)==side)==((w>>j&1)==bottom)
                check(2*(len(a)+len(d)-edgecount(a)-edgecount(d))==x+y+diag,'corner identity')
                cross=a&b
                bound=0
                for color in (0,1):
                    selected={v for v in a&c if parity(v)==color}
                    h={v for v in range(1<<(n-2)) if parity(v)!=color}-a
                    def touch(s):return {u^(1<<i) for u in s for i in range(n-2)}&h
                    m=touch(selected)
                    gap=len(m)-len(selected&cross)
                    check(gap<=spaces[color^bottom^1],'corner contacts')
                    check(len(m&c)+len((selected-b)&d)<=len(selected),'contact supply')
                    counts['false_no_contacts']+=len(m)+len(selected-b)>spaces[color^bottom^1]
                    slots=2*len(selected)+len(h-m)
                    bound+=slots
                    eligible={v for v in a if parity(v)==color and sum((v^w).bit_count()==1 for w in a)+(v in b)<=1}
                    actual_isolates={v for v in eligible if v not in b and not any((v^w).bit_count()==1 for w in a)}
                    missed=eligible-selected
                    check(actual_isolates<=selected and selected<=eligible,'tips')
                    if len(path)%2:
                        same=[w for z,w in zip((path[0],path[-1]),projected) if ((z>>axis)&1)==side and ((w>>j)&1)==bottom]
                        check(len(actual_isolates)+len(missed)==sum(parity(w)^bottom==color for w in same),'endpoint omissions')
                        check(len(missed)<=2-len(actual_isolates),'same-colour allowance')
                        counts['two_same']+=len(missed)==2
                    check(len(touch(eligible))-len(eligible&cross)<=gap+(n-3)*len(missed),'released neighbours')
                    check(slots<=2*len(eligible)+len(h-touch(eligible))+(n-4)*len(missed),'corner capacity')
                    counts['color_cases']+=1
                check(bound>=len(c),'corner order')
    return counts

def examples():
    path=[0]
    for i in TURNS:path.append(path[-1]^(1<<int(i)))
    check(len(path)==192,'witness length')
    for k in (191,190):
        q=verify(path[:k+1],9,range(9))
        check(q['color_cases']==576,'coverage')
        print('Known construction length',k,dict(q))
    # Enumerate labelled Q4 paths whose last bit is used, up to reversal.
    q=Counter()
    def grow(path,available):
        if path[-1]>path[0] and any(v>=8 for v in path) and any(v<8 for v in path):
            q.update(verify(path,4,[3]))
            q['paths']+=1
        for v in available:
            if (v^path[-1]).bit_count()==1:
                grow(path+[v],{u for u in available if (u^path[-1]).bit_count()!=1})
    for v in range(16):grow([v],set(range(16))-{v})
    check(q['paths']==2264 and q['two_same'] and q['false_no_contacts'] and all(q['p'+str(i)] for i in range(3)),'fixture coverage')
    print('Q4',dict(q))

if __name__=='__main__':
    reductions()
    examples()
