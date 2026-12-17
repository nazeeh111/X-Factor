"""Closed decimal enclosures for these calculations only. No binary floats or powers."""
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal

DOWN = Context(prec=55, rounding=ROUND_FLOOR)
UP = Context(prec=55, rounding=ROUND_CEILING)
NEAR = Context(prec=55)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def point(value):
    require(isinstance(value, (Decimal, int, str)), "nondecimal endpoint")
    d = Decimal(value)
    require(d.is_finite(), "nonfinite endpoint")
    return d


def box(value):
    return value if isinstance(value, I) else I(value)


class I:
    """Outward enclosures. Comparisons are strict and must separate entire intervals."""
    __slots__ = ("hi", "lo")

    def __init__(self, lo, hi=None):
        self.lo = point(lo)
        self.hi = self.lo if hi is None else point(hi)
        require(self.lo <= self.hi, "reversed bounds")

    def __repr__(self):
        return f"[{self.lo}, {self.hi}]"

    def endpoints(self):
        return self.lo, self.hi

    def __lt__(self, other):
        return self.hi < box(other).lo

    def __gt__(self, other):
        return self.lo > box(other).hi

    def __neg__(self):
        return I(self.hi.copy_negate(), self.lo.copy_negate())

    def __add__(self, other):
        b = box(other)
        return I(DOWN.add(self.lo, b.lo), UP.add(self.hi, b.hi))

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-box(other))

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        b = box(other)
        p = [(x, y) for x in self.endpoints() for y in b.endpoints()]
        return I(min(DOWN.multiply(x, y) for x, y in p),
                 max(UP.multiply(x, y) for x, y in p))

    __rmul__ = __mul__

    def reciprocal(self):
        require(self > 0 or self < 0, "denominator may vanish")
        return I(DOWN.divide(Decimal(1), self.hi), UP.divide(Decimal(1), self.lo))

    def __truediv__(self, other):
        return self * box(other).reciprocal()

    def __rtruediv__(self, other):
        return self.reciprocal() * other

    def _monotone(self, op):
        # exp, ln and sqrt are rounded to nearest. Widen each endpoint one neighbor.
        return I(NEAR.next_minus(op(self.lo)), NEAR.next_plus(op(self.hi)))

    def exp(self):
        return self._monotone(NEAR.exp)

    def ln(self):
        require(self > 0, "log domain")
        return self._monotone(NEAR.ln)

    def sqrt(self):
        require(self > 0, "positive discriminant needed")
        return self._monotone(NEAR.sqrt)

    def split(self):
        mid = NEAR.divide(NEAR.add(self.lo, self.hi), Decimal(2))
        require(self.lo < mid < self.hi, "subdivision stalled")
        return I(self.lo, mid), I(mid, self.hi)

    def report(self, places=13):
        # Directly rounded decimal *bounds*, also for tiny quantities.
        q = Decimal("1e-" + str(places))
        return [str(DOWN.quantize(self.lo, q)), str(UP.quantize(self.hi, q))]
