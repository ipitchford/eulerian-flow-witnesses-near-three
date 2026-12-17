"""Independent interval sign check: Q(x)=(1+x)^d P((a+bx)/(1+x)) = sum_j c_j (a+bx)^j (1+x)^(d-j).
All coefficients strictly negative => P<0 on the closed interval [a,b]."""
import sys
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
from fractions import Fraction
import flint

def transformed(coeffs, a, b):
    a, b = Fraction(a), Fraction(b)
    num = flint.fmpq_poly([flint.fmpq(a.numerator, a.denominator), flint.fmpq(b.numerator, b.denominator)])
    one_x = flint.fmpq_poly([1, 1])
    d = len(coeffs) - 1
    denpow = [flint.fmpq_poly([1])]
    for _ in range(d):
        denpow.append(denpow[-1] * one_x)
    Q = flint.fmpq_poly(0)
    npow = flint.fmpq_poly([1])
    for j, c in enumerate(coeffs):
        if c:
            Q += c * npow * denpow[d - j]
        npow = npow * num
    return Q

def all_negative(coeffs, a, b):
    """True only if Q has full degree d (so Q's leading coefficient P(b) is non-zero)
    and every one of its d+1 coefficients is strictly negative."""
    cs = transformed(coeffs, a, b).coeffs()
    return len(cs), len(cs) == len(coeffs) and all(c < 0 for c in cs)
