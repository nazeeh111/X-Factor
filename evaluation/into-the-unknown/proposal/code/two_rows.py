"""Two-copy allocations at a fixed frequency, allowing unequal sharing of the rows.

For an algebraic derivation and quantifiers see two_rows.md. The inputs have
two rows and any positive number of atoms in the last two dimensions.
"""
from math import sqrt
import numpy as np


def greatest(x, sigma, epsilon=.125):
    if x.shape[-2]!=2 or x.shape[-1]<1 or not (0<sigma<np.inf and 0<epsilon<np.inf):
        raise ValueError("Two rows, positive penalty and discrepancy budget required")
    beta = sqrt(epsilon/(1+epsilon))
    # Compute G = R R* by SVD. The two normalized row energies and
    # determinant suffice. Avoid subtracting nearly equal Gram products.
    u,s,_ = np.linalg.svd(np.asarray(x,dtype=np.complex128),full_matrices=False)
    values = (s/np.hypot(s,sqrt(2*sigma)))**2
    energy = np.sum(abs(u)**2*values[...,None,:],axis=-1)
    det = values.prod(axis=-1) if values.shape[-1]==2 else np.zeros_like(values[...,0])
    first,second = energy[...,0],energy[...,1]
    p,q = np.maximum(first,second),np.minimum(first,second)
    d = np.divide(det,p*q,out=np.zeros_like(det),where=p*q>0).clip(0,1)
    # If q sqrt(d) exceeds beta both projected energies must equal beta/sqrt(d).
    joint = q*np.sqrt(d)>beta
    small = np.divide(beta,np.sqrt(d),out=np.array(q,copy=True),where=joint)
    large = np.where(joint,small,np.minimum(p,beta*(beta+small)/(beta+d*small)))
    cap = np.where(energy==p[...,None],large[...,None],small[...,None])
    return np.divide(cap,energy,out=np.ones_like(energy),where=energy>0).clip(0,1)
