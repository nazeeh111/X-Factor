"""Primal and dual estimates for minimum sharing on measured residual rows.

Each input is one (rows, atoms) matrix or a batch of such matrices. The
only fitted quantity is the nonnegative column-stochastic mass matrix.
See directed.md for the affine cone, dual bound and exact family.
"""
import numpy as np


def adj(a):
    return a.swapaxes(-2,-1).conj()


def sym(a):
    return (a+adj(a))/2


def diag(a):
    return np.diagonal(a,axis1=-2,axis2=-1).real


def require(valid,label):
    if not valid:
        raise ArithmeticError(label)


def residual_frame(x, sigma):
    """Rows in a small coordinate system for the normalized outer products."""
    g = x.shape[-2]
    left, s, _ = np.linalg.svd(x,full_matrices=False)
    return left*(s/np.hypot(s,np.sqrt(g*sigma)))[...,None,:]


def system(rows, epsilon):
    n, g, r = rows.shape
    # K has one copy of the row factor per block. The cone is
    # A0 + g K* diag(vec(W)) K. Flatten W by copy then input.
    k = (np.eye(g)[None,:,None,:,None]*rows[:,None,:,None,:]).reshape(n,g*g,g*r)
    mix = np.eye(g)-np.ones((g,g))/(g*(1+epsilon))
    return k, sym(np.kron(mix,np.eye(r))-adj(k)@k)


def cone(w,k,a0,g):
    return sym(a0 + g*(adj(k)@(w[...,None]*k)))


def directions(g):
    # One variable moves mass from the owning copy to an alternative.
    basis = np.eye(g*g).reshape(g,g,-1)
    return np.array([basis[b,i]-basis[i,i] for b in range(g) for i in range(g) if i!=b]).T


def dual(w,k,a0,g,mu):
    """Y=mu*A(w)^(-1). Return an upper bound on the attainable retained trace."""
    a=cone(w,k,a0,g)
    inv=sym(np.linalg.inv(a))
    h=sym(k@inv@adj(k))
    phi=(g*mu[:,None]*diag(h)).reshape(-1,g,g)+np.eye(g)
    bound=phi.max(axis=1).sum(axis=1)+mu*np.einsum("bij,bji->b",a0,inv).real
    return bound,a,h


def project(rows, epsilon=.125, tolerance=8e-6):
    """Batch log-det barrier. Every accepted row has a checked objective gap.

    Keep the original primal point and its multiplier, so the dual may be
    reconstructed without saving a dense witness for each Fourier mode.
    """
    n,g,r=rows.shape
    if n<1 or g<2 or r<1 or not (0<epsilon<np.inf and 0<tolerance<.1):
        raise ValueError("Nonempty row systems and positive finite tolerances required")
    k,a0=system(rows,epsilon)
    eye=np.eye(g).reshape(-1)
    move=directions(g)
    w=np.tile(eye,(n,1))
    mu=np.zeros(n)
    gap=np.zeros(n)
    steps=np.zeros(n,dtype=int)
    active=np.flatnonzero(np.linalg.eigvalsh(cone(w,k,a0,g))[:,0]<0.)
    w[active]=1/g
    for penalty in (.1,.02,.004,.0008,.00016,.000032,.0000064,.00000128,.000000256,.0000000512):
        mu[active]=penalty
        todo=active
        for _ in range(35):
            if len(todo)==0:
                break
            v=w[todo]
            bound,a,h=dual(v,k[todo],a0[todo],g,mu[todo])
            score=v@eye
            delta=(bound-score)/g
            gap[todo]=delta
            require(delta.min()>-1e-9,"Inconsistent bounds")
            # Concave objective tr(W)+mu*(sum(log W)+logdet A).
            # The derivative of each matrix entry direction is rank one.
            grad=(1/v+g*diag(h))@move-1/penalty
            curvature=(move.T@(g*g*abs(h)**2)@move+
                       move.T@((1/v**2)[...,None]*move))
            scale=1/np.sqrt(diag(curvature))
            direction=np.linalg.solve(scale[:,:,None]*curvature*scale[:,None,:],
                                      (grad*scale)[...,None])[...,0]*scale
            diff=direction@move.T
            ascent=np.sum(grad*direction,axis=1)
            require(np.isfinite(ascent).all(),"Nonfinite Newton direction")
            todo_mask=(delta>tolerance) & (ascent>1e-15)
            if not todo_mask.any():
                break
            slopes=diff[todo_mask]
            go=todo[todo_mask]
            original=v[todo_mask]
            # Work in coordinates whitened by the *current* matrix. Comparing
            # logdet(A_new) and logdet(A_old) separately loses accuracy near
            # the edge of the cone. Use log1p on the relative eigenvalues.
            basis=k[go]@adj(np.linalg.inv(np.linalg.cholesky(a[todo_mask])))
            relative=g*sym(adj(basis)@(slopes[...,None]*basis))
            shifts=np.linalg.eigvalsh(relative)
            ratios=slopes/original
            limit=np.maximum(-shifts[:,0],-np.min(ratios,axis=1))
            alpha=1/np.maximum(1.,limit/.99)
            rate=ascent[todo_mask]
            todo=go
            for _ in range(65):
                delta_log=np.log1p(alpha[:,None]*ratios).sum(axis=1)
                delta_log+=np.log1p(alpha[:,None]*shifts).sum(axis=1)
                change=alpha*(slopes@eye)/penalty+delta_log
                ok=change >= (.01*alpha*rate-1e-11)
                w[go[ok]]=original[ok]+alpha[ok,None]*slopes[ok]
                steps[go[ok]]+=1
                if ok.all():
                    break
                keep=~ok
                go,alpha=go[keep],alpha[keep]/2
                original,slopes=original[keep],slopes[keep]
                rate,shifts,ratios=rate[keep],shifts[keep],ratios[keep]
            else:
                raise ArithmeticError("Line search failed")
        # Test all live rows, including the final update before the cap.
        if not len(active):
            break
        v=w[active]
        bound,a,_=dual(v,k[active],a0[active],g,mu[active])
        gap[active]=(bound-v@eye)/g
        active=active[gap[active]>tolerance]
        if not len(active):
            break
    require(not len(active),f"Gap tolerance missed on {len(active)} rows: {gap.max()}")
    w=w.reshape(n,g,g)
    require(np.max(abs(w.sum(axis=1)-1))<=1e-10 and w.min()>=0,"Column sums")
    require(np.min(gap)>=-1e-9 and np.max(gap)<=tolerance,"Invalid intervals")
    return w, mu, gap, steps


def minimize(x, sigma, epsilon=.125, tolerance=8e-6):
    x=np.asarray(x,dtype=np.complex128)
    if x.ndim<2 or not (0<sigma<np.inf and np.isfinite(x).all()):
        raise ValueError("Finite row system and positive penalty required")
    front=x.shape[:-2]
    g,m=x.shape[-2:]
    factors=residual_frame(x.reshape(-1,g,m),sigma)
    w,mu,gap,steps=project(factors,epsilon,tolerance)
    return w.reshape(*front,g,g),mu.reshape(front),gap.reshape(front),steps.reshape(front)


def allocate(x, sigma, even, epsilon=.125):
    """Return the fitted matrices with conjugate frequencies kept in sync."""
    w,mu,width,steps=minimize(x,sigma,epsilon)
    for j in ([0,-1] if even else [0]):
        opposite=np.roll(w[::-1,j],1,axis=0)
        w[:,j]=(w[:,j]+opposite)/2
    require(np.max(abs(w.sum(axis=-2)-1))<1e-10 and w.min()>=0,"Invalid allocation")
    return w, width, steps
