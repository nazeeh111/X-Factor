"""Reader's exact checks of numerical endpoints, independent of submitted code.
Monotonicity and the derivations are checked in ARGUMENTS.md. The finite
rational floor probes here are diagnostics, not an extrapolation.
"""
from fractions import Fraction as R
from math import floor,ceil,gcd
from itertools import product
def check(label,margins):
    assert all(x>0 for x in margins),(label,margins)
    print(label,'strictly positive test margins',len(margins),'minimum',min(margins))
def early():
    # Deficit in a short segment of length ell at depth divisible by three.
    for q in range(40,101,1):
        h=q//3
        for ell in range(2,q+1):
            if (ell-1)*(h-3)>=2*(q+1-h):continue
            maximum=R(ell*(h+q+1)-2,2)
            assert 2*q*ell-3*maximum>=-ell
    print('04 segment expense check at advertised depths passed')
    # Count reflection-group deficits without assuming order within equal K.
    cases=0
    for n in range(1,5):
        types=[(k,l) for k in range(2,5) for l in range(k+1,6)]
        for data in product(types,repeat=n):
            if tuple(sorted(data))!=data:continue
            if any(sum(t[1] for t in data[:j+1])>5*(data[j][0]-1) for j in range(n)):continue
            assert n<=3
            density=7 if n==3 and min(t[1] for t in data)==5 else max(t[1] for t in data)
            assert sum(l-k for k,l in data)<=density
            cases+=1
    print('11 and 23 surviving group profiles',cases)
    # The terminal width/depth exclusions, including the first strict integer.
    check('09 11 18 23',[7*435-66*(43+3),23*24//2-6*45,71*72//2-29*88,21*22//2-6*36])
    for d in range(2,7):
        for r in range(2,111):
            for n in range(10,107):
                if r>=n-1+d:continue
                V=sum((i%r)*(n-i) for i in range(n))
                assert 12*V>=n*(n-1)*(r+1)
    print('07 and 16 block weights checked in terminal range')
def analytic():
    # 02 and 17
    T=R(229)
    def err(b):return b*b/(4*T)+(b*b+b**3)/(8*T*T)+(1+b/T)/(12*T)
    def density(b):return 1+(3*T+R(b,4)+2)*b/T**2
    margins=[R(3,2)*109/112-R('1.45'),R('1.14')-density(10),R('1.02')-density(R('1.018')),
        R(1,6)-err(2)-31/T,R(1,9)-err(R(3,2))-R(93,4)/T,
        R('0.12')-err(R(4,3))-R(77,3)/T,
        R('0.29')-err(R(9,8))-R(63,4)/T-R(27,128)]
    # Dividing the large-B error by B leaves a convex function.
    margins += [R(1,12)-err(b)/b-14/T for b in [2,10]]
    for n,x in [(0,R(1,10)),(0,1),(1,0),(1,1)]:
        margins.append(R('1.45')*(n+x)-R('1.02')*n-R('1.018')*(max(0,2*x-1)+R('.071'))-R('.054'))
    check('02 and 17',margins)
    # 06 and 20 
    g=[2*Q+1-3*ceil2sqrt(Q) for Q in range(11,256)]
    assert min(g)>0 and all(g[Q-11]>=Q for Q in range(40,256))
    def right(c,r):return (28+R(5,4)*c+c*c/(3*r))/248
    margins=[R(223)-R('.87')*256,
        R('.14')-right(R('3.4'),2),R('.30')-right(R(17),4),
        R(1,3)-R(39,127),R(3)*256/(256+R('3.3'))-R('2.9')]
    margins.extend(R('2.9')*z-R('2.05')*(max(0,2*z-1)+R('.06'))-R(24,127) for z in (R(1,4),R(1,2),1))
    margins.append(R('2.1')-2*(1+R(3,127))*R(256*255)/(256-R('1.1'))**2)
    check('06 and 20',margins)
    # 14
    margins=[R(17,5)-sum(R(1,k) for k in range(1,17)),
        R(5,34)*54**2-17-6*62,17*(63-18)-12*63,
        14*(R('127.5')-15)-12*R('127.5'),
        R(3,4)*R('120.5')**2*R('.87')-R('.57')*128**2,
        R('.048')-R(6*129,128**2),R('.52')-R(128**2+5*128+2,2*128**2)]
    for x in [R('.2'),1]:
        margins.append(R('.57')*x-R('.048')-R('.52')*(R('.13')+R('.87')*x)**2)
    check('14',margins)
    # 19
    n=R(200);q=n-1
    def nphi(w):return n*(R(1,4)-R(1,4)/w-R(1,8)/(w*w))-R(5,12)*w
    check('19',[q*q/36-6-4*n,nphi(2)-17,nphi(7)-17,nphi(n/2)-5,
        3*(n-11)**2/4-12-R('.6')*n*n,
        3*(n-11)**2*(n-2)/(4*n)-6-R('.65')*n*n,
        R('.115')*n*n-6*(2*q-3),n*n/24-4*n])
def ceil2sqrt(Q):
    k=0
    while k*k<4*Q:k+=1
    return k
def ties():
    ntrial=0
    for q in (128,129,199,200,229,230,254,255,256,305):
        Q=q+1
        for z in (R(0),R(1,9),R(1,4),R(1,2),R(999,1000),R(1),R(101,100)):
            U=Q-z
            for h in (1,2,3,4):
                for s in (R(-1,100000),R(0),R(1,100000)):
                    lam=h-(z%1)+s
                    r=U/(U-lam)
                    actual=[ceil(U-j*r) for j in range(ceil(U/r))]
                    missed=sorted(set(range(1,Q+1))-set(actual))
                    Z=z%1
                    pred=[Q] if z>=1 else []
                    pred += [1+floor(U-(i-Z)*U/lam) for i in range(1,floor(lam+Z)+1)]
                    assert sorted(pred)==missed
                    if z<=1:
                        f=[floor(k-(k-z)/r) for k in range(1,Q+1)]
                        left=sum(v*(3*v-2*Q-1)//2 for v in actual)
                        right=sum(t*(3*k-2*Q-1) for k,t in enumerate(f,1))
                        assert left==right
                    ntrial+=1
    print('independent exact skip-boundary probes',ntrial)
if __name__=='__main__':
    early();analytic();ties()
