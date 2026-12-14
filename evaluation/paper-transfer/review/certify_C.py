"""Rational congruence counts bracket all requested frequencies and roots."""
from fractions import Fraction as F
from math import lcm,comb
import json
from pathlib import Path


def moments(t,h,p):
    # Use monomials for the global space. Use element-local value and
    # derivative coordinates for the piecewise space.
    elements=5 if p=='cubic' else 1
    n=10 if p=='cubic' else p-1
    out=[[[F(0) for _ in range(n)] for _ in range(n)] for _ in range(3)]
    dx=F(1,elements)
    for el in range(elements):
        if p=='cubic':
            terms=[(0,[1,0,-3,2]),(1,[0,dx,-2*dx,dx]),(2,[0,0,3,-2]),
                   (3,[0,0,-dx,dx])]
            base=[(i+2*el-2,v) for i,v in terms if i+2*el>=2]
        else:
            base=[(i,[0]*(i+2)+[1]) for i in range(n)]
        # y in [0,1], x=(el+y)dx. Integrate the mass and lever arm
        # polynomial directly to the tip for each element.
        a=1-t*el*dx
        b=-t*dx
        center=h+el*dx
        tip=elements-el
        linear=[center*a,center*b+dx*a,dx*b]
        tension=[sum(dx*x*tip**(i+1)/(i+1) for i,x in enumerate(linear))]
        tension.extend(-dx*x/(i+1) for i,x in enumerate(linear))
        forms=([a**3,3*a*a*b,3*a*b*b,b**3],tension,[a,b])
        for j,weight in enumerate(forms):
            k=2-j
            pol=base
            for _ in range(k):
                pol=[(r,[i*x/dx for i,x in enumerate(v) if i>0]) for r,v in pol]
            integrals=[sum(c*dx/(i+z+1) for z,c in enumerate(weight))
                       for i in range(2*max(len(c) for _,c in pol))]
            for r,u in pol:
                for s,v in pol:
                    if s>r:
                        continue
                    out[j][r][s]+=sum(x*y*integrals[i+l] for i,x in enumerate(u) if x
                                      for l,y in enumerate(v) if y)
                    out[j][s][r]=out[j][r][s]
    return out


def scaled(forms):
    den=lcm(*(x.denominator for mat in forms for row in mat for x in row))
    return [[[x.numerator*(den//x.denominator) for x in row] for row in f] for f in forms]


def inertia(forms,s2,mu2):
    # Symmetric Bareiss elimination gives leading principal determinants.
    # Sign variations from the leading 1 count negative LDL pivots.
    B,C,M=forms
    n=len(B)
    den=lcm(s2.denominator,mu2.denominator)
    c,m=int(den*s2),int(den*mu2)
    a=[[b*den+c*t-m*u for b,t,u in zip(row,v,w)] for row,v,w in zip(B,C,M)]
    old=1
    count=0
    for k in range(n):
        new=a[k][k]
        assert new!=0
        if (new>0)!=(old>0):
            count+=1
        for i in range(k+1,n):
            for j in range(k+1,i+1):
                a[i][j],rem=divmod(a[i][j]*new-a[i][k]*a[j][k],old)
                assert rem==0
        old=new
    return count


def bracket(data,answers):
    t=F(str(data['taper']))
    h=F(str(data['hub']))
    k=data['harmonic']
    band=F(1,10**12)
    states=0
    for p in ('cubic',9,15,21):
        mats=moments(t,h,p)
        if p!= 'cubic':
            assert all(abs(float(f[0][0])-x)<1e-14 for f,x in zip(mats,answers['probe']))
        forms=scaled(mats)
        speeds=data['speeds']
        spectra=answers.get({'cubic':'cubic',15:'ritz'}.get(p,'none'))
        if spectra is None:
            spectra=[answers['orders'][int(p==21)]]
            speeds=speeds[-1:]
        for s,freq in zip(speeds,spectra):
            s2=F(str(s))**2
            for j,x in enumerate(freq):
                mid=F(str(x))
                assert inertia(forms,s2,(mid-band)**2)==j
                assert inertia(forms,s2,(mid+band)**2)==j+1
                states+=1
        if p==15:
            for j,x in enumerate(answers['crossings']):
                mid=F(str(x))
                for off,r in ((-band,j),(band,j+1)):
                    s2=(mid+off)**2
                    assert inertia(forms,s2,k*k*s2)==r
            cap=F(str(speeds[-1]))**2
            assert inertia(forms,0,0)==0
            assert inertia(forms,cap,k*k*cap)==len(answers['crossings'])
            # Inertia in limit s to infinity.
            n=len(forms[0])
            allpos=inertia([[[0]*n for _ in range(n)],*forms[1:]],1,k*k)
    return states,len(answers['crossings']),allpos


if __name__=='__main__':
    import time
    start=time.process_time()
    expected=json.loads(Path('predictions.json').read_text())['C']
    for name,pred in expected.items():
        info=json.loads(Path('../paper-private/cases/C/'+name+'.json').read_bytes())
        print(name,bracket(info,pred),flush=True)
    print('Exact inertia controls CPU',time.process_time()-start)
