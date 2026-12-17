"""Probe: is the closure vector b_N(k) an eigenvector of M_N(k) at k=2,3,4,5? Exact integers."""
import sys
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing
def ev(p, q): return sum(c * q**j for j, c in enumerate(p))
for N in (4, 8, 12, 16, 20):
    start, order, rules = reachable(N)
    for k in (2, 3, 4, 5):
        b = {s: ev(pairing((s[0],) + s[1]), k) for s in order}
        Mb = {s: sum((c0 + c1 * k) * b[t] for t, (c0, c1) in rules[s].items()) for s in order}
        ratios = set()
        ok = True
        for s in order:
            if b[s] == 0:
                ok = ok and Mb[s] == 0
            else:
                ratios.add(__import__('fractions').Fraction(Mb[s], b[s]))
        print(f"N={N} q={k} states={len(order)} eigenvector={ok and len(ratios)==1} ratios={sorted(ratios)[:4]}{'...' if len(ratios)>4 else ''} b(start)={b[start]}")
# Scalar test: a pure exponential A_T = c r^T forces A_0 A_2 = A_1^2.
# A_{N,T}(k) = e M^T b evaluated exactly for T = 0, 1, 2.
for N in (4, 8, 12, 16, 20):
    start, order, rules = reachable(N)
    for k in (2, 3, 4, 5):
        v = {s: ev(pairing((s[0],) + s[1]), k) for s in order}
        A = [v[start]]
        for _ in range(2):
            v = {s: sum((c0 + c1 * k) * v[t] for t, (c0, c1) in rules[s].items()) for s in order}
            A.append(v[start])
        det = A[0] * A[2] - A[1] ** 2
        print(f"N={N} q={k} A0,A1,A2={A[0]},{A[1]},{A[2]} A0*A2-A1^2={det} pure_exponential_possible={det == 0}")
        if k in (2, 3):
            assert det == 0, 'integer identity violated'
        else:
            assert det != 0, 'scalar non-exponential claim violated'
