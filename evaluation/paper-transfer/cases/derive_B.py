"""Private reference for B. Work in supplied integer units, with centered data."""
from decimal import Decimal as D, ROUND_CEILING, localcontext
import math


def _dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def _cholesky(V):
    n = len(V)
    L = [[D(0)]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            d = V[i][j] - _dot(L[i][:j], L[j][:j])
            L[i][j] = d.sqrt() if i == j else d/L[j][j]
    return L


def _inverse_action(L,b):
    # Solve LL^T x = b.
    x = []
    for i,v in enumerate(b):
        x.append((v-_dot(L[i],x))/L[i][i])
    for i in reversed(range(len(b))):
        x[i] = (x[i]-sum(L[k][i]*x[k] for k in range(i+1,len(b))))/L[i][i]
    return x


def _fit(V,y,extra=0):
    A = [row.copy() for row in V]
    for j,row in enumerate(A):
        row[j] += extra*extra
    L = _cholesky(A)
    a = _inverse_action(L, [D(1)]*len(y))
    I = sum(a)
    w = [x/I for x in a]
    mean = _dot(w,y)
    residual = [x-mean for x in y]
    Py = _inverse_action(L,residual)
    return mean, 1/I.sqrt(), _dot(residual,Py), w, L, a, Py


def _tail(x,df):
    # Gamma upper probability at x/2, shape df/2 by half-integer recurrence.
    z = x/2
    if df % 2:
        p = math.erfc(math.sqrt(z))
        a = 0.5
    else:
        p = math.exp(-z)
        a = 1.0
    while a < df/2:
        p += math.exp(a*math.log(z) - z - math.lgamma(a+1)) if z else 0
        a += 1
    return p


def solve(data):
    with localcontext() as ctx:
        ctx.prec = 42
        obs = data['obs']
        n = len(obs)
        offset = D(obs[0][0])
        y = [D(x)-offset for x,_ in obs]
        s = [D(u) for _,u in obs]
        V = [[D(0)]*n for _ in obs]
        for i,value in enumerate(s):
            V[i][i] = value*value
        for a,b,r in data['links']:
            i,j = a-1,b-1
            V[i][j] = V[j][i] = D(str(r))*s[i]*s[j]
        mean,u,Q,w,L,a,Py = _fit(V,y)
        z = [(x-mean)/v for x,v in zip(y,s)]
        k = max(10, int((5*max(map(abs,z))).to_integral_value(rounding=ROUND_CEILING)))
        f = D(k)/10
        df = n-1
        adjusted = Q/(f*f)
        rb = (adjusted/df).sqrt()
        p = _tail(float(adjusted),df)
        shift,score = [],[]
        for i in range(n):
            unit = [D(int(j==i)) for j in range(n)]
            pii = _inverse_action(L,unit)[i]-w[i]*a[i]
            shift.append(-w[i]*Py[i]/pii)
            score.append(Py[i]/pii.sqrt())

        if Q <= df:
            tau = D(0)
        else:
            lo,hi = D(0),max(s)
            while _fit(V,y,hi)[2] > df:
                hi *= 2
            for _ in range(56):
                mid = (lo+hi)/2
                if _fit(V,y,mid)[2] > df:
                    lo = mid
                else:
                    hi = mid
            tau = (lo+hi)/2
        alt,ua = _fit(V,y,tau)[:2]
        return {'fit': [float(offset+mean),float(u)],
                'weights': list(map(float,w)), 'residuals': list(map(float,z)),
                'tenths': k, 'expanded': [float(u*f),float(adjusted),float(rb),p],
                'shift': list(map(float,shift)), 'score': list(map(float,score)),
                'floor': [float(tau),float(offset+alt),float(ua)]}
