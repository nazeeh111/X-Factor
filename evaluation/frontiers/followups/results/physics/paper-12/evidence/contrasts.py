# Independent check via pairwise differences and Gauss-Jordan inversion.
from fractions import Fraction as F
from json import load
if not __debug__:
    raise RuntimeError("Run without optimization, so all assertions execute")

with open("support/observations.json") as file:
    inp = load(file, parse_float=str)
obs = inp["archive"]["obs"]
y = inp["current_estimates"]
a = inp["apparatus_id"]-1
z = [p for p,d in obs] + y
s = [d for p,d in obs] + [F(y[i]*inp["relative_uncertainty_tenths_ppm"][i], 10**7) for i in range(4)]
M = [[F(i==j) for j in range(20)] for i in range(20)]
for i,j,r in inp["archive"]["links"]:
    M[i-1][j-1] = M[j-1][i-1] = F(r)
for i in range(4):
    for j in range(4):
        M[16+i][16+j] = F(inp["correlation_hundredths"][i][j],100)
for i in range(20):
    for j in range(20):
        M[i][j] *= s[i]*s[j]
b = [F(k,10**6) for k in (7431879185,2919719589,19396840647,7503311791)]
for k in range(4):
    M[a][16+k] = M[16+k][a] = b[k]

def quad(Y, mat):
    P = [row + [F(v)] for row,v in zip(mat,Y)]
    for i in range(len(Y)):
        pivot = P[i][i]
        assert pivot > 0
        P[i] = [t/pivot for t in P[i]]
        for j in range(len(Y)):
            if i != j:
                P[j] = [r-P[j][i]*u for r,u in zip(P[j],P[i])]
    return sum(v*row[-1] for v,row in zip(Y,P))

def diff(n):
    # Subtract observation 1 from each of observations 2 through n.
    # This contrast basis spans all row vectors orthogonal to the constant.
    data = [v-z[0] for v in z[1:n]]
    Cov = [[M[i][j]-M[i][0]-M[0][j]+M[0][0] for j in range(1,n)] for i in range(1,n)]
    return quad(data,Cov)

qa = diff(16)
q = diff(20)
T = [row[-4:] for row in M[-4:]]
r2 = quad(b,T)/M[a][a]
def p2(q):
    return (17*q-15*qa)**2 * qa**15/(4*q**17)
assert F('0.507214001666215038')**2 < r2 < F('0.507214001666215039')**2
assert F('355.121365871039') < q < F('355.121365871040')
assert p2(q) < F('0.04999999999813')**2
m = F('6674266.2425941')
l = F('0.50721400166')
ay = quad([v-m for v in y], T)
n = F('6.816571179864708763035591')
assert ay < n**2
a0 = (z[a]-m)/s[a]
aq = quad([v-m for v in z[:16]], [row[:16] for row in M[:16]])
# Use the slightly looser bound from replacing the norm in the intact square.
bound = aq-a0*a0+ay+(a0+l*n)**2/(1-l*l)
assert bound < F('355.121365868247')
assert p2(bound) > F('0.05000000000069')**2
print('Independent rational check by contrasts passed')
