# Obstruction for the hot target

The goal here is a global proof that m>0 forces b to be strictly decreasing toward zero for t>=1/10, after orienting f so f2>f1. Write x=x2,y=x3,L=x4, q=(1,r,s,w), p=1-r. The plus residual for each triple is positive even on the minus branch, because there d_jk>d_ik and d_ij>d_ik. In either branch d_jk>d_ik.

In the q-orthogonal basis given by taking f_k=1, f_{i<k}=-q_k/sum_{j<k}q_j and all later entries zero for k=2,3,4, the restriction of -M^T has strictly negative off-diagonals by d_jk>d_ik. The smallest eigenvector has positive coordinates, giving f1<0, f4>0 and f3 above the q-mean of the first two. Rescale and translate to (-1,1,v,z), so v,z>-1. For the decay rate lambda, write d_ij=lambda/sum(q)-U_i dot U_j via a Gram representation of the positive semidefinite remainder of -M^T on removing lambda times the mean-zero projection. Hence sum q_i U_i=sum q_i f_i U_i=0. Put X=sU3+wU4 and Y=svU3+wzU4. Then U1=(Y-X)/2 and U2=-(Y+X)/(2r). With H=(U1+U2)/2 and D=U1-U2, both D dot U_i and (U_i-H) dot Y are positive for i=3,4 by monotonicity and the plus residuals.

The key intended bounds are
* 0<v<=1 implies z>=v s/(s+2r)-wp/(12r).
* v>=1 implies z>0 and z>=v/3-v(1-s)w/(2s).

Let A,B,C be the thermal weights at x,y,L and E their mean energy including the ground state. T=C(L-E). Then -Z b'=D2+v D3+zT where D2=Ax+(1-A)E and D3=B(y-E). Jensen gives E<=(x+y)/3+1/(1-t) for t>=.1, implying D3+s/(s+2r) T>0. For v>=1 and E>y, D3+T/3>=By/3 whereas (1-s)wT/s<=By/e. Thus these bounds suffice. The complete proof with the algebraic steps follows in the final version.
