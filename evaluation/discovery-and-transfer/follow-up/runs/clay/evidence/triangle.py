from fractions import Fraction as F
from itertools import combinations

# Each row (a,b) means a dot y <= b. Coordinates are ordered absolute
# values. The final row is 2*y1+2*y2+y3 <= 37/10.
rows = []
for i in range(4):
    row = [0]*5
    row[i], row[i+1] = -1, 1
    rows.append((row, 0))
rows.extend([
    ([0,0,0,0,-1],0),
    ([1,0,0,0,0],1),
    ([0,1,0,1,0],1),
    ([1,0,0,0,1],1),
    ([2,2,1,0,0],F(37,10)),
])

def intersection(group):
    m = [[F(x) for x in (*a,b)] for a,b in group]
    for j in range(5):
        pivot = next((i for i in range(j,5) if m[i][j]), None)
        if pivot is None:
            return None
        m[j], m[pivot] = m[pivot], m[j]
        x = m[j][j]
        m[j] = [v/x for v in m[j]]
        for i in range(5):
            if i != j and m[i][j]:
                x = m[i][j]
                m[i] = [u-x*v for u,v in zip(m[i],m[j])]
    return [row[-1] for row in m]

vertices = set()
for group in combinations(rows, 5):
    x = intersection(group)
    if x is not None and all(sum(u*v for u,v in zip(a,x)) <= b for a,b in rows):
        vertices.add(tuple(x))
assert vertices
maximum = max(sum(v*v for v in x) for x in vertices)
print(len(vertices), maximum)
assert maximum < 2
