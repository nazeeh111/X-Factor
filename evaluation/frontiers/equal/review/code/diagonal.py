"""Verify the high-deficit end of the diagonal bound on labelled masks."""
from pathlib import Path
import sys

def check(n):
    raw=Path(f'more/high-{n}.bin').read_bytes()
    count=int.from_bytes(raw[:8],sys.byteorder)
    if 8+16*count!=len(raw):raise ValueError('file size')
    top=-1
    for k in range(count):
        w=int.from_bytes(raw[8+16*k:24+16*k],sys.byteorder)
        vertices={i for i in range(128) if w>>i&1}
        if len(vertices)!=n:raise ValueError('order')
        edges=sum(1 for i in vertices for j in range(7) if not i>>j&1 and (i^(1<<j)) in vertices)
        if edges<n-12 or edges>48:raise ValueError('edge bounds')
        top=max(top,edges)
    print('High diagonal order',n,'classes',count,'maximum',top)
    return count
if sum(check(n) for n in range(57,65))!=4040:raise ValueError('high diagonal counts')
