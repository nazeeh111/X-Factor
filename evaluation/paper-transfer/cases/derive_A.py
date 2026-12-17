"""Private reference for A. A bit at x represents membership of x."""
from math import gcd


def _adjoin(S, generator, width, mask):
    # After the jth pass, 0,...,2^j-1 copies are included.
    k = generator
    while k < width:
        S |= (S << k) & mask
        k += k
    return S


def solve(data):
    G, min_slack = data['max_genus'], data['min_slack']
    # c <= 2G and m <= G+1. No integer above c+m-1 is queried.
    F = 2*G
    low = [(1 << j)-1 for j in range(F+G+2)]
    stats, near = {}, []
    for m in range(2, G+2):
        width = F+m
        mask = low[width]
        M = sum(1 << k for k in range(0, width, m))
        for a in range(m+1, F-2):
            # There will be at least one more gap, c-1. Gap count is monotone.
            if a - (M & low[a]).bit_count() >= G:
                break
            if (M >> a) & 1:
                continue
            A = _adjoin(M, a, width, mask)
            for b in range(a+1, F-1):
                g0 = b - (A & low[b]).bit_count()
                if g0 >= G:
                    break
                if (A >> b) & 1:
                    continue
                H = _adjoin(A, b, width, mask)
                # Each successive gap d>b gives the conductor d+1 and
                # adds exactly one gap. The truncated tail is implicit.
                gaps = (~H) & (low[F] ^ low[b+1])
                nonunit = int(gcd(m, a, b) > 1)
                for g in range(g0+1, G+1):
                    if not gaps:
                        break
                    bit = gaps & -gaps
                    gaps ^= bit
                    c = bit.bit_length()
                    q = (c+m-1)//m
                    slack = q*m-c
                    if slack < min_slack:
                        continue
                    ell = c-g
                    d = ((H >> c) & low[m]).bit_count()
                    p = 3+m-d
                    E = 3*ell-q*d+slack
                    W = p*ell-c
                    if q not in stats:
                        stats[q] = [0, 0, E, 0, W, 0, (m,a,b,c)]
                    row = stats[q]
                    row[0] += 1
                    row[1] += nonunit
                    if E < row[2]:
                        row[2:4] = [E, 1]
                        row[6] = (m,a,b,c)
                    elif E == row[2]:
                        row[3] += 1  # enumeration order is already lexical
                    if W < row[4]:
                        row[4:6] = [W, 1]
                    elif W == row[4]:
                        row[5] += 1
                    if E < 0:
                        near.append([g,m,a,b,c,ell,p,E,W])

    return {'census': [[q, *stats[q][:2]] for q in sorted(stats)],
            'minima': [[q, *stats[q][2:6]] for q in sorted(stats)],
            'witness': [[q, *stats[q][6]] for q in sorted(stats)],
            'near': sorted(near)}
