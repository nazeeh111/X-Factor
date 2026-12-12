from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'support'/'frontiers'/'physics'))
from certify import Chain, I, line
m=Chain([I(0),I('.15'),I('1.015')],[I('2.5'),I('1.015'),I('10.213')],
        I('9.5'),I('.25'),I('.775'))
r=I('.31084')
tau=-r.ln()/m.gap
z=(-m.s*tau).exp()
x,y=[[1+z*t for t in line(state,r)] for state in (m.F,m.N)]
print('time:',tau.report())
print('cold likelihoods:',[t.report() for t in x])
print('warm likelihoods:',[t.report() for t in y])
for q in [I(208),I('208.57'),I(209)]:
    gap=sum(w*((a.ln()*q).exp()-(b.ln()*q).exp()) for w,a,b in zip(m.pi,x,y))/(q*(q-1))
    print('q',q.lo,'gap:',gap.report(20))
    if not (gap>0 if q<209 and q<"208.56" else gap<0):
        raise ValueError('failed check')
