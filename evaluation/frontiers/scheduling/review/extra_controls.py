"""Independent feasible/complement spot controls, using local referee modules only."""
from count import H,J,inputs,filter_rows,conflicts,direct,need
from collections import Counter
from pathlib import Path
import sys

def support_controls(folder):
    jobs,p,t=inputs(Path(folder))
    low,high,possible=filter_rows(jobs,p,H,t)
    clauses,v=conflicts(jobs,p,low,high,possible)
    def simulate(bits):
        moves=[divmod(x,J) for i,x in enumerate(v) if bits>>i&1]
        return direct(jobs,p,moves)
    def bad(bits):
        for pos,neg in clauses:
            if pos&bits==pos and not neg&bits: return pos,neg
        return None
    # For each surviving bit find a concrete model by turning on just enough
    # extra bits to break conflicts. No path label and no deadline is reused
    # to assess any individual completed order below.
    steps=0
    def repair(bits):
        nonlocal steps
        steps+=1
        if steps>250000: raise RuntimeError("witness budget")
        conflict=bad(bits)
        if conflict is None: return bits
        options=conflict[1]
        while options:
            bit=options & -options
            answer=repair(bits|bit)
            if answer is not None: return answer
            options-=bit
        return None
    support=Counter()
    for i in range(len(v)):
        witness=repair(1<<i)
        need(witness is not None and witness>>i&1 and simulate(witness)==H,"unrealized swap")
        support[witness.bit_count()]+=1
    print("Direct witnesses for all eligible bits, by witness weight",sorted(support.items()))
    # For every forbidden term, set all don't-care variables to zero.
    # Tests one representative per term. The path induction establishes the
    # whole term, including assignments with additional swaps.
    tested=overlap=0
    for pos,neg in clauses:
        need(pos&neg==0,"inconsistent conflict")
        selected={x for i,x in enumerate(v) if pos>>i&1}
        if any(x+1 in selected for x in selected):
            overlap+=1
            continue
        f=simulate(pos)
        need(f is None or f>H,"feasible order in excluded assignments")
        tested+=1
    print("Late or cyclic representatives",tested,"overlapping terms",overlap)

if __name__=="__main__": support_controls(sys.argv[1])
