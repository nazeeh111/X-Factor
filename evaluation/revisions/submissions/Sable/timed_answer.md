The corrected update at (h=1/12) fails to converge to the initial spatial mean for every real initial state. The Laplacian has inertia **[1, 1, 5]**, and **no positive step size** restores all-state convergence.

With the corrected weight (w_{26}=-5/3), the mean-zero vector (x=(0,0,1,0,0,0,-1)) has energy
[
x^	op Lx=2+rac54+rac32+rac54-rac53(2)^2=-rac23.
]
On the five-dimensional subspace defined by (sum_i x_i=0) and (x_2=x_6), the negative edge contributes zero. The remaining positive edges contain the seven-site cycle, so the energy is strictly positive on every nonzero vector in that subspace. Together with the negative witness and (Lmathbf 1=0), this gives the stated inertia.

The maximum degree from positive weights is (17/4). Applying ((x_i-x_j)^2le 2(x_i^2+x_j^2)) to the positive edges gives (lambda_{max}(L)le17/2). Thus at (h=1/12), each positive mode has multiplier in ([7/24,1)). The negative mode has multiplier greater than one for every (h>0). The mean-zero initial states that converge are exactly the **five-dimensional span of the positive-eigenvalue modes**.

**Checkpoint.** Retain C1 because symmetry and zero row sums conserve the total. Retain C3 because the kernel consists of constants. Revise C2 and C4 because the negative mode grows.
