"""Versioned design populations. Use different committed seeds for unseen panels."""
import hashlib
from itertools import count

from priority import Panel


def draw(seed, index):
    # Rejection sampling with a portable hash stream makes the population replayable.
    kind=index%3
    board=[]
    for trial in count(0):
        raw=hashlib.sha256(f"panel-v1:{seed}:{index}:{trial}".encode()).digest()
        if max(raw[:3])>=252:
            continue
        x,y,z=(v%21-10 for v in raw[:3])
        if kind==1:
            z=x+y+z//3
        if kind==2:
            # A planar regression family with a fixed intercept.
            z=1
        row=(x,y,z)
        if row!=(0,0,0) and row not in board:
            board.append(row)
        if len(board)==13:
            return board


def cohort(seed, lost, size):
    result=[]
    for j in range(size):
        p=Panel(draw(seed,j),lost)
        best,_=p.optimum()
        if best<=0:
            raise ValueError("No robust full-rank design")
        result.append((p,best))
    return result
