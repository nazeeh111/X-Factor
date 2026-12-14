"""Check the published local update independently using augmented least squares."""
if not __debug__:
    raise RuntimeError("Run without optimization so assertions are checked")
import numpy as np
from envelope import bounded
from channel import copies

# Independent scalar bisection on the common normalized inverse response.
g=3
eps=.125
lo,hi=0.,1.
for _ in range(60):
    mid=(lo+hi)/2
    if (1/(1+2*mid)+2/(1-mid))/3-1 > eps:
        hi=mid
    else:
        lo=mid
beta=lo
# Grid edges include the predicted optimum. Each trial puts all energy in one row.
for i,t in enumerate([1/3,2/3,1.]):
    j=beta/t
    u=j/(1-j)
    cols=np.array([(a,b,9-a-b) for a in range(10) for b in range(10-a)])/9.
    gap=(1+u)*np.mean(1/(1+g*cols*u),axis=1)-1
    feasible=cols[gap<=eps+1e-14]
    opt=feasible[feasible[:,i]==feasible[:,i].max()]
    assert opt.shape==(1,3) and np.allclose(opt[0],(1-t)/3+t*np.eye(3)[i])
    print('grid winner',i,opt)

def batch(x):
    return x.reshape(1,1,1,*x.shape)

# Check nontrivial, nonuniform complex copies, including the local target,
# against direct weighted normal equations using coefficient-space solves.
rng=np.random.default_rng(297631)
n=0
worst=0
for sigma in (.3,2.2,6.):
    for m in (1,4,8):
        for _ in range(12):
            def rand(shape):
                return rng.standard_normal(shape)+1j*rng.standard_normal(shape)
            x=rand((3,m))*np.array([[.1],[.45],[1.]])
            s=rand((3,1))
            q,chord=bounded(batch(x),sigma)
            t=q.ravel()
            n+=int(np.ptp(t)>1e-8)
            W=np.eye(3)*t+(1-t)/3
            H=sigma*np.eye(m)+x.conj().T@x/3
            L=np.linalg.cholesky(H)
            avg=np.zeros_like(H)
            z=rand((m,1))
            cost=0
            for w,(a,b) in zip(W,copies(batch(x),batch(s),q)):
                a,b=a[0,0,0],b[0,0,0]
                d=rand((m,1))
                sol=np.linalg.lstsq(np.vstack([a,np.sqrt(sigma)*np.eye(m)]),
                                    np.vstack([b,np.sqrt(sigma)*d]),rcond=None)[0]
                ref=np.linalg.solve(sigma*np.eye(m)+x.conj().T@(w[:,None]*x),
                                    sigma*d+x.conj().T@(w[:,None]*s))
                assert np.max(abs(ref-sol))<1e-11
                avg+=np.linalg.solve(sigma*np.eye(m)+a.conj().T@a,L)/3
                cost+=np.linalg.norm(a@z-b)**2
            assert abs(cost-np.linalg.norm(x@z-s)**2)<1e-10
            vals=np.linalg.eigvalsh(L.conj().T@avg-np.eye(m))
            assert min(vals)>-1e-11 and t.mean()>=chord.item()-1e-12
            worst=max(worst,max(vals))
assert worst<eps+1e-11 and n>0
print('108 bins, nonuniform',n,'worst',worst)

# Branch boundary with two capped-vs-uncapped choices tied in total contrast.
c=.4
B=1/beta-1
a=np.sqrt(3*(3/(2+c*c)-2/(2+c))/B)
print('analytic tie amplitude',a)
x=batch((.7754032467488263*np.array([1.,1.,c]))[:,None])
qs=[]
stable=[]
resp=[]
for k in range(3):
    y=np.roll(x,k,axis=3)
    q,chord=bounded(y,1.)
    qs.append(np.roll(q.ravel(),-k))
    stable.append(np.roll(np.where(q.mean()>chord+32*g*np.finfo(float).eps,q,chord).ravel(),-k))
    h=1+np.linalg.norm(y)**2/3
    f=h*sum(1/(1+np.linalg.norm(z)**2) for z,_ in copies(y,y,q))/3-1
    assert -1e-14<=f<=eps+1e-14
    resp.append(f)
print('aligned contrasts',np.array(qs),'relative inverse gaps',np.array(resp))
print('maximum contrast change',np.ptp(qs,axis=0).max(),'with margin',np.ptp(stable,axis=0).max())
assert np.ptp(qs,axis=0).max()<1e-12
assert np.ptp(stable,axis=0).max()<1e-12
