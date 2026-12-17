"""Exact scalar lower and upper certificates. Uses only rational arithmetic."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
import json


# u+v*sqrt(3/19). The nontrivial sign comparisons square rational numbers.
D = F(3,19)


@dataclass(frozen=True)
class Number:
    u: F
    v: F = F(0)

    def __add__(self, y):
        y = element(y)
        return Number(self.u+y.u,self.v+y.v)

    __radd__ = __add__

    def __neg__(self):
        return Number(-self.u,-self.v)

    def __sub__(self, y):
        return self+(-element(y))

    def __rsub__(self, y):
        return element(y)+(-self)

    def __mul__(self, y):
        y = element(y)
        return Number(self.u*y.u+D*self.v*y.v,self.u*y.v+self.v*y.u)

    __rmul__ = __mul__

    def __truediv__(self, y):
        y = element(y)
        t = y.u*y.u-D*y.v*y.v
        return self*Number(y.u/t,-y.v/t)

    def __rtruediv__(self, y):
        return element(y)/self

    def __lt__(self,y):
        z = self-y
        if z.u >= 0:
            return z.v < 0 and z.u*z.u < D*z.v*z.v
        return z.v <= 0 or z.u*z.u > D*z.v*z.v

    def export(self):
        return [str(self.u),str(self.v)]


def element(x):
    if isinstance(x,Number):
        return x
    if type(x) not in (int,F):
        raise TypeError("Expected an exact value")
    return Number(F(x))


def need(ok,text):
    if not ok:
        raise ArithmeticError(text)


def certificate():
    a = Number(F(0),F(1))
    delta = (6-8*a)/13
    one = element(1)
    powers = [13,7,1]
    pooled = one+sum(powers)//3
    target = element(F(9,8))
    index = range(3)
    identity = [[element(int(i==j)) for j in index] for i in index]
    def loss(w):
        return one-sum(w[i][i] for i in index)/3

    def test(w):
        for column in zip(*w):
            need(sum(column)==one and not min(column)<0,"Allocation")
        h = [(1+sum(z*p for z,p in zip(row,powers)))/pooled for row in w]
        return h, sum(1/z for z in h)/3

    # Feasible upper certificate and an infeasible allocation with less sharing.
    directed = [row[:] for row in identity]
    directed[0][0] -= delta
    directed[2][0] += delta
    h,mean = test(directed)
    need(h==[1+a,one,1-a] and mean==target,"Primal")
    need(target < test(identity)[1] and loss(identity)<loss(directed),"Negative control")
    need(test([[one/3]*3 for _ in index])[1]==one,"Uniform columns")

    # The supporting tangent implies sum_i B_i H_i >= 27/8 at every feasible H.
    b = [one/(s*s) for s in h]
    need(sum(u*z for u,z in zip(b,h))==3*target,"Tangent normalization")
    price = pooled/(powers[0]*(b[-1]-b[0]))
    need(element(0)<price,"Multiplier")
    constant = price*(sum(b)/pooled-3*target)
    costs = [[int(i==j)+price*powers[i]*b[j]/pooled for j in index] for i in index]
    winners = [[j for j in index if row[j]==max(row)] for row in costs]
    need(winners==[[0,2],[1],[2]],"Strict off-support slack")
    best = constant+sum(max(row) for row in costs)
    floor = 1-best/3
    need(floor==loss(directed)==delta/3,"No duality gap")
    # Check each vertex of the product of simplices as a separate finite test.
    for chosen in product(index,repeat=3):
        w=[[element(int(chosen[i]==j)) for i in index] for j in index]
        candidate,_ = test(w)
        bound = 3*(1-loss(w))+price*(sum(u*z for u,z in zip(b,candidate))-3*target)
        need(not best<bound,"Extreme allocation")
    t = 4*a/3
    symmetric = [[z*t+(1-t)/3 for z in row] for row in identity]
    need(test(symmetric)==(h,target),"Common contrast")
    ratio=loss(symmetric)/floor
    need(ratio==element(F(13,3)),"Sharing ratio")
    return dict(field="u+v*sqrt(3/19)",powers=powers,penalty=1,
                allowed_inverse=target.export(), minimum=floor.export(),
                transfer=delta.export(), price=price.export(),
                common=loss(symmetric).export(),ratio=ratio.export(),vertices=27)


if __name__=="__main__":
    print(json.dumps(certificate(),indent=2))
