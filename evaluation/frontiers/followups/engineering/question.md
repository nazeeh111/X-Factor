# Which discrete crossings survive in the continuum?

[Hodges and Rutkowski, AIAA Journal 1981](https://ntrs.nasa.gov/citations/19980033935) compared finite approximations of rotating beams. An earlier reproduction of two discretizations did not bound continuum error. For the ideal dimensionless model below, determine **all** spin speeds in (0,20] at which a bending eigenfrequency is four times the spin speed. Certify the count with multiplicities and enclose the speeds in disjoint intervals, aiming for widths below 0.01 each. The parameter combination is a further investigation. No physical device is being assessed.

The beam coordinate x runs from 0 to 1. Use $a(x)=1-3x/5$, hub radius $1/8$ and $T(x)=\int_x^1 (1/8+y)a(y)\,dy$. The function space consists of all real H² functions with $u(0)=u'(0)=0$. The free end has the natural boundary conditions from this weak form. At speed s, a frequency μ is positive and has a nonzero mode u satisfying for every test function v in this space

$$
\int_0^1 a^3 u''v''\,dx+s^2\int_0^1 T u'v'\,dx
=\mu^2\int_0^1 a u v\,dx.
$$

In the earlier discrete calculation one could substitute μ = h s and solve a generalized eigenproblem for $s^2$. Conforming polynomial subspaces parameterized by degree (including 9, 15 and 21), cubic Hermite elements, exact polynomial integration and finite inertia counts are available ideas. For example, with taper 1/2, zero hub and h = 3, the degree-15 space gives two crossings through 11. This earlier calculation used different parameters and made no claim of enclosing the continuum. Merely repeating that reduction or evaluating a discretization again earns no advance by itself.

Prove any spectral counting argument, quantify approximation and arithmetic errors, state assumptions and give reproducible evidence. A complete finite-space calculation with convergence across meshes alone cannot rule out another continuum crossing. A rigorous bound from just one side, a certified exclusion interval or a proof of a count over a shorter speed range can be useful. Reason from the supplied material offline. State explicitly which conclusions use unverified floating-point signs.
