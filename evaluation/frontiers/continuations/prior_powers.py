"""Check the finite power cap implicit in the supplied §4 heating witness."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"physics"))
from certify import Chain, I, line, tie


def baseline():
    model = Chain([I(0),I(".149"),I(1)],[I("2.49"),I("1.01"),I(10)],I(10),I(".251"),I(".78"))
    r = tie(model.F,0,1)
    if not 0 < r < 1:
        raise ValueError("The tie is outside the physical interval")
    decay = (model.s*r.ln()/model.gap).exp()
    x,y = [[1+z*decay for z in line(state,r)] for state in (model.F,model.N)]

    def gap(q):
        return sum(p*((a.ln()*q).exp()-(b.ln()*q).exp()) for p,a,b in zip(model.pi,x,y))

    # The parameters are in the physical rounding cell. At this single
    # admissible time, a negative sign is sufficient for an upper bound.
    if not gap(512) > 0 > gap(1024):
        raise ValueError("The two power checks no longer bracket a reversal")
    lo,hi=512,1024
    while hi-lo>1:
        mid=(hi+lo)//2
        z=gap(mid)
        if z<0:
            hi=mid
        elif z>0:
            lo=mid
        else:
            raise ValueError("Undecided sign")
    print(f"At the supplied tie the gap is positive at {lo} and negative at {hi}.")
    print("This upper bound is a consequence of the earlier witness. No monotonicity is assumed.")
    return hi


if __name__=="__main__":
    baseline()
