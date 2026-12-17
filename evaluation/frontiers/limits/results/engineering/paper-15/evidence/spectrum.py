"""Verify the order-50 spectral certificate exactly, with the standard library."""
from math import comb

# Row entries are (c_0,...,c_6, low-band adjustment, high-band adjustment).
ROWS = [
    (-2, 103, 292, 243, 25, -30, -7, 0, -2482),
    (-18, -102, -194, -48, 67, 3, -5, -998, 533),
    (-529, -2079, -1910, 452, 325, -34, -19, 2923, 5813),
]

# Each band lies in the union of two intervals with these endpoint numerators.
D = 20
BANDS = ((-60, -56, -48), (-20, -10, 0), (40, 45, 50))

def coefficients(p, a, b):
    """Coefficients of [D(1+s)]^6 p((a+b*s)/(D(1+s))) by binomial expansion."""
    out = [0] * 7
    for k, c in enumerate(p):
        for j in range(k+1):
            term = c * D**(6-k) * comb(k,j) * a**(k-j) * b**j
            for h in range(7-k):
                out[j+h] += term * comb(6-k,h)
    return out

def check():
    if not (48**2 < 6*D*D < 50**2):
        raise ArithmeticError("Invalid outer endpoints")
    # Moments on the complement of the all-ones direction.
    moments = [t-4**j for j,t in enumerate((50,0,200,0,1400,0))]
    f = [-3,-6,1,1]
    square = [0]*7
    for i,x in enumerate(f):
        for j,y in enumerate(f):
            square[i+j] += x*y
    moments.append(150-9-sum(x*y for x,y in zip(square,moments)))
    print("Moments", moments)
    possible = {(l,h) for l in range(50) for h in range(50-l)}
    for row in ROWS:
        p,low,high = row[:7],row[7],row[8]
        maxima = []
        for (a,b,c),extra in zip(BANDS,(low,0,high)):
            q = (p[0]+extra,) + p[1:]
            for left,right in ((a,b),(b,c)):
                coeff = coefficients(q,left,right)
                if max(coeff) >= 0:
                    raise ArithmeticError("Failed sign check",q,left,right,coeff)
                maxima.append(max(coeff))
        constant = sum(x*y for x,y in zip(p,moments))
        possible = {(l,h) for l,h in possible if constant+low*l+high*h < 0}
        print("Largest coefficients", maxima)
        print("Inequality",constant,low,high,"survivors",len(possible))
    if possible:
        raise ArithmeticError("No exclusion", possible)
    print("All integer band counts excluded.")

if __name__ == "__main__":
    check()
