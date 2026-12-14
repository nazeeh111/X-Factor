"""Direct integer-label checks of three local forests and a face exception."""
from collections import deque
from itertools import combinations, product

def demand(value,why):
    if not value:
        raise ValueError(why)

def graph(labels,n):
    edges=[0]*n
    near={}
    for x in labels:
        near[x]=set()
        for j in range(n):
            y=x^(1<<j)
            if y in labels:
                near[x].add(y)
                edges[j]+=int(y>x)
        demand(len(near[x])<=2,'degree overload')
    comp={}
    sizes=[]
    for x in labels:
        if x in comp:
            continue
        comp[x]=len(sizes)
        active=[x]
        count=0
        for y in active:
            count+=len(near[y])
            for z in near[y]:
                if z not in comp:
                    comp[z]=comp[x]
                    active.append(z)
        demand(count==2*(len(active)-1),'cycle')
        sizes.append(len(active))
    return near,edges,comp,sorted(sizes)

def upper(s):
    near,edges,comp,sizes=graph(s,8)
    tips={x for x in s if len(near[x])==1}
    isolates={x for x in s if not near[x]}
    h=set(range(256))-s
    neighbors={x:{x^(1<<k) for k in range(8)} for x in range(256)}
    colors=[{x for x in range(256) if bin(x).count('1')%2==c} for c in (0,1)]
    best=[-1]*3
    count=0
    for p in range(len(isolates),3):
        for omitted in combinations(tips,p-len(isolates)):
            if len({comp[x] for x in omitted})!=len(omitted):
                continue
            j=isolates|(tips-set(omitted))
            demand(len(j)==2*len(sizes)-p,'crossing budget')
            if not j or any(j&neighbors[x] for x in j):
                continue
            count+=1
            hits={x:j&neighbors[x] for x in h}
            free={x for x in h if not hits[x]}
            one={x for x in h if len(hits[x])==1}
            two={x for x in h if len(hits[x])==2 and len({comp[y] for y in hits[x]})==2}
            active=deque(one)
            marked=set(one)
            while active:
                x=active.popleft()
                for y in (neighbors[x]&free)-marked:
                    marked.add(y)
                    active.append(y)
            strong={x for x in marked&free if len(marked&neighbors[x])>=2}
            weak=(marked&free)-strong
            productive={x for x in one if marked&neighbors[x]}
            k,m,zero,inside,support=[],[],[],[],[]
            for c in range(2):
                own=colors[c]&j
                k.append(len(own))
                m.append(sum(bool(neighbors[x]&(one|two)) for x in own))
                zero.append(k[-1]-m[-1])
                singles=one&colors[c]
                u,w=len(strong&colors[c]),len(weak&colors[c])
                d=len(set().union(*(hits[x] for x in singles)))
                q=len(set().union(*(hits[x] for x in singles&productive)))
                inside.append(2*u+w+q)
                support.append((u,w,d,q,len((one|two)&colors[c])))
            for r in product(range(3),repeat=2):
                if sum(r)!=2-p or any(a<b for a,b in zip(r,zero)):
                    continue
                limits=[sum(m)+min(inside)]
                for c in range(2):
                    u,w,d,q,contacts=support[c]
                    spare=r[c]-zero[c]
                    v=max(k[c]+u+min(w,spare-lost)+min(contacts,(m[1-c]+min(d,q+lost))//2)
                          for lost in range(spare+1))
                    limits.append(2*v-k[c]-r[c])
                f=min(limits)
                f-=(f+k[0]+r[0])%2
                if f>=0:
                    best[p]=max(best[p],f+len(sizes)+1-p)
    return edges,sizes,best,count

def main():
    a={0,2,4,9,10,12,13}
    b={1,3,5,6,8,11,14,15}
    demand(graph(a,4)[3]==[7] and len(b)==8 and a.isdisjoint(b),'bad exceptional masks')
    graph(a|{16+x for x in b},5)
    print('A four-cube path on seven labels admits an opposite forest of order eight.')
    # The earlier review fixture, a specified-cut observation and an
    # observation from the preliminary unrestricted balanced traversal.
    cases=[
        ((10838359358483032470,115902218922390,7608384069219805590,7608434193246819945),104,91),
        ((7608433999976240745,42363729520170601,10838218724073826688,7523660198235761046),99,91),
        ((7393105642792587369,1854422620989801,11053638430916962454,38669143572584086),99,106),
    ]
    for index,(limbs,e,limit) in enumerate(cases):
        mask=sum(x<<(64*i) for i,x in enumerate(limbs))
        s={x for x in range(256) if (mask>>x)&1}
        edges,sizes,best,count=upper(s)
        demand(len(s)==112 and sum(edges)==e and sum(n<=2 for n in sizes)<=2,'bad fixture')
        demand(max(best)==limit,'wrong opposite-size bound')
        for axis,w in enumerate(edges):
            if w==min(edges):
                demand(sum((x>>axis)&1 for x in s)==56,'unexpected unbalanced least cut')
        if index==0:
            demand(sizes==[14]*8 and count==129 and best==[83,87,91],'earlier witness')
        if index==1:
            demand(edges[7]>min(edges) and sum(x<128 for x in s)==57,'expected nonminimum cut')
        print('Fixture',index,'direction counts',edges,'size bounds by endpoint count',best,'choices',count)

if __name__=='__main__':
    main()
