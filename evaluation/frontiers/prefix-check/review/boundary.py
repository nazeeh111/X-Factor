"""Fresh boundary controls at S order 111, E=98, x=24 and three tied minimum widths.
Run using python3 -B -S boundary.py after probes.py.
"""
from probes import Counter, describe, labels, matching, members, out, packet, time


def examples():
    # A Q5 DFS gives X. In its complement select a 14-site path Y. Alter three
    # neighbouring X copies, then search 13-site centre subsets that meet all three.
    # These are the four seed configurations found that way, provided directly so
    # this control has no dependence on that heuristic. Each is verified below.
    x,y = 0x1e54b08b,0xc18b4b70
    for centre in (0xa1694b18,0x81694b38):
        for one,four in ((0x1e34b087,0x1e50b487),(0x1e50b487,0x1e30b487)):
            for layer in (3,5,6):
                for replacement in (0xe10b4b70,0xa18b4b70):
                    blocks = [centre,one,0x1e50b487,y,four,y,y,x]
                    blocks[layer] = replacement
                    yield sum(w<<(32*i) for i,w in enumerate(blocks))


def test():
    originals = list(examples())
    assert len(set(originals)) == 24
    hist,stats,reasons = Counter(),Counter(),Counter()
    adj = labels(8)
    tested = set()
    with (out/"edge-cases.txt").open("w") as stream:
        for i,base in enumerate(originals):
            for split in (5,6,7):
                # Make the selected cut bit 7. Put the side of order 56 first.
                axes = [j for j in range(8) if j!=split]
                axes = sorted(axes,key=lambda j:sum((base>>(v^(1<<j)))&1
                                  for v in members(base) if v&(1<<split)))
                axes.append(split)
                salt = ((i*155+split*3)&127) | 128
                s = sum(1<<(salt ^ sum(((v>>j)&1)<<b for b,j in enumerate(axes)))
                        for v in members(base))
                assert s not in tested
                tested.add(s)
                S,ids,degree = describe(s,adj)
                A = {v for v in S if v<128}
                assert len(S)==111 and len(A)==56 and sum(degree.values())==196
                w = [sum((v^(1<<j)) in S for v in S)//2 for j in range(8)]
                assert min(w)==w[-1]==1 and w.count(1)==3
                assert sum(size<=2 for size in Counter(ids.values()).values())==2
                ends = {v for v in S if degree[v]==0}
                assert len(ends)==2
                c, = {v.bit_count()%2 for v in ends}
                k = {v for v in S if degree[v]<2}
                assert len(k)==24 and all(not(adj[v]&k) for v in k)
                # Every member of K has only one free slot in T. At most 24
                # labels adjacent to K can occur. Count all untouched labels.
                cap = 2*len(k) + sum(v not in S and not (k&adj[v]) for v in range(256))
                assert cap<110
                hist[cap]+=1
                q=packet.Search(s,110,stats)
                assert list(q.endpoints())==[(c,2,sum(1<<v for v in k))]
                assert q.solve() is None
                why=matching.query(8,S,adj,ids,degree,110,c,2,k,True)
                assert why!="retained"
                reasons[why]+=1
                print(*((s>>(64*b))&((1<<64)-1) for b in range(4)),cap,file=stream)
    print("Distinct masks",len(tested),"from",len(originals),"forests and all three least cuts")
    print("Independent opposite cap histogram",dict(hist))
    print("No labelled continuation",dict(stats),"set control",dict(reasons))
    print("CPU seconds",round(time.process_time(),4))


if __name__=="__main__":
    test()
