"""Certify the crossing counts using exact rational matrices."""
from fractions import Fraction as F

alpha = F(4, 125)
speeds = ("1.033632282409", "1.033632282410",
          "5.680851854246", "5.680851854247", "20")


def forms(i, j):
    """D, B, R, M on curvatures x**i and x**j."""
    d = i + j
    D = F(1, d+1)
    B = D - F(9, 5*(d+2)) + F(27, 25*(d+3)) - F(27, 125*(d+4))
    R = F(31, d+3) - F(10, d+4) - F(37, d+5) + F(16, d+6)
    R /= 80 * (i+1) * (j+1)
    M = F(1, d+5) - F(3, 5*(d+6))
    M /= (i+1) * (i+2) * (j+1) * (j+2)
    return D, B, R, M


def matrices(s, K):
    N = K + 5
    Q, G, H = [], [], []
    for i in range(N):
        Q.append([])
        G.append([])
        H.append([])
        for j in range(N):
            D, B, R, M = forms(i, j)
            G[i].append(B + s*s*R - alpha*D)
            H[i].append(alpha*D - 16*s*s*M)
            Q[i].append(G[i][-1] + H[i][-1])
    W = [[-c for c in G[i][:K]] + G[i] for i in range(K)]
    W += [G[i][:K] + H[i] for i in range(N)]
    return Q, W


def pivots(matrix):
    """Return signs of scalar pivots in congruence elimination."""
    A = [row[:] for row in matrix]
    n = len(A)
    if any(A[i][j] != A[j][i] for i in range(n) for j in range(i)):
        raise ArithmeticError("asymmetric matrix")
    signs = ''
    for i in range(n):
        d = A[i][i]
        if d == 0:
            raise ArithmeticError("zero pivot")
        signs += '+' if d > 0 else '-'
        # Update only the lower triangle of the Schur complement.
        for j in range(i+1, n):
            ratio = A[j][i] / d
            for k in range(i+1, j+1):
                A[j][k] -= ratio*A[k][i]
    return signs


def bounds(speed, K):
    s = F(speed)
    delta = F(1, (2*K-1)*(2*K-3))
    if not (K >= 2 and 0 < s <= 20 and 16*20**2*delta**2 < alpha <= F(4, 125)):
        raise ArithmeticError("invalid parameters for the tail bound")
    Q, W = matrices(s, K)
    u, w = pivots(Q), pivots(W)
    if w[:K] != '-'*K:
        raise ArithmeticError("incorrect leading signs of W")
    lo, hi = u.count('-'), w.count('-')-K
    print(f"{speed:15} {u}  {w[K:]}  {lo}  {hi}")
    return lo, hi


def main():
    x = list(map(F, speeds))
    if not (0 < x[0] < x[1] < x[2] < x[3] < x[4] == 20):
        raise ArithmeticError("invalid endpoint order")
    if not x[1]-x[0] == x[3]-x[2] == F(1, 10**12):
        raise ArithmeticError("unexpected enclosure width")
    print("speed           Q pivots                   W pivots after first K    lo hi")
    counts = [bounds(speed, 20) for speed in speeds]
    if counts != [(j, j) for j in (0, 1, 1, 2, 2)]:
        raise ArithmeticError("count certificate failed")
    print("Coarser diagnostic, K=15:")
    if bounds(speeds[2], 15) != (1, 2):
        raise ArithmeticError("unexpected coarse bounds")


if __name__ == "__main__":
    main()
