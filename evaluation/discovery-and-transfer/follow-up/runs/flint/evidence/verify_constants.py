from fractions import Fraction as Q

b = Q(101, 200)
d = 5 * b**2 - 1
assert 2 - 5 * b**2 > Q(1, 2)
t = b
for _ in range(3):
    t = (Q(1, 2) - 3 * b**2) / (2 * b) + d / (2 * b - t)
    assert 0 < t < b
cutoff = Q(46, 1000)
assert t < cutoff
assert 5 * cutoff * (2 * b - cutoff) < d

h_squared = 2 * (Q(1, 2) + Q(19, 1000))**2
s = Q(3, 40)
a = Q(5, 6)
assert h_squared <= Q(20, 37)
assert 1 - h_squared > Q(1, 4)
assert 1 - 1 / (2 * h_squared) <= s
f0 = (2 * a - s) / 4 - a**2 * s
assert f0 == Q(83, 240)
assert Q(1, 2) + a**2 - 2 * a * s >= 0
assert 2 * a - s >= 0
assert (1 - s) * (1 + a)**2 / f0 == Q(4477, 498) < 9
print("All exact arithmetic checks passed.")
