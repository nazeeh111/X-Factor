"""Semigroup census by missing endpoint. No external dependencies."""
from collections import defaultdict
from math import gcd


def census(G, lo):
    # c <= 2*G, m <= G+1, so every required bit is below 3*G+1.
    mask = (1 << (3 * G + 1)) - 1
    search = (1 << (2 * G)) - 1

    def adjoin(bits, k):
        while k <= 3*G:
            bits |= bits << k
            k *= 2
        return bits & mask

    def eligible(bits, n):
        # Generate candidate next primitives, then the last gap itself.
        prefix = (1 << (n+1)) - 1
        count = n+1 - (bits & prefix).bit_count()
        holes = search & ~bits & ~prefix
        while holes and count < G:
            first = holes & -holes
            yield first.bit_length()-1
            count += 1
            holes ^= first

    rows = defaultdict(lambda:[0, 0, 10**12, 0, 10**12, 0, ()])
    neg = []
    for m in range(2, G+2):
        one = adjoin(1,m)
        for a in eligible(one,m):
            two = adjoin(one,a)
            for b in eligible(two,a):
                three = adjoin(two,b)
                nontrivial = int(gcd(m,a,b) > 1)
                # g below the newly adjoined b.
                genus = b - (three & ((1 << b)-1)).bit_count()
                holes = search & ~three & ~((1 << (b+1))-1)
                while holes and genus < G:
                    lowest = holes & -holes
                    holes ^= lowest
                    c = lowest.bit_length()
                    genus += 1
                    slack = (-c) % m
                    if slack < lo:
                        continue
                    q = (c+slack)//m
                    ell = c-genus
                    d = ((three >> c) & ((1 << m)-1)).bit_count()
                    p = 3 + m - d
                    E = 3*ell + slack - q*d
                    W = p*ell - c
                    r = rows[q]
                    r[0] += 1
                    r[1] += nontrivial
                    if E < r[2]:
                        r[2:4] = [E, 1]
                        r[6] = (m,a,b,c)
                    elif E == r[2]:
                        r[3] += 1
                    if W < r[4]:
                        r[4:6] = [W, 1]
                    elif W == r[4]:
                        r[5] += 1
                    if E < 0:
                        neg.append([genus,m,a,b,c,ell,p,E,W])
    return {
        'census':[[q,*rows[q][:2]] for q in sorted(rows)],
        'minima':[[q,*rows[q][2:6]] for q in sorted(rows)],
        'witness':[[q,*rows[q][6]] for q in sorted(rows)],
        'near':sorted(neg),
    }


def answer(data):
    return census(data['max_genus'],data['min_slack'])


if __name__ == '__main__':
    import json
    from pathlib import Path
    print(json.dumps(answer(json.loads(Path('input.json').read_text()))))
