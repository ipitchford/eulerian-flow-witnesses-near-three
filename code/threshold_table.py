"""First T at which the N=12 aggregate A_{12,T}(k +/- 10^-j) is negative (exact rationals),
for k = 2, 3 and j = 1..12. Output is used for the threshold figure; values are exact integers."""
import sys, json
if sys.flags.optimize: raise SystemExit("refusing to run under python -O")
from fractions import Fraction as Fr
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing
import flint
start, order, rules = reachable(12)
ix = {s: i for i, s in enumerate(order)}
rows = [[(ix[t], c0, c1) for t, (c0, c1) in rules[s].items()] for s in order]
bp = [pairing((s[0],) + s[1]) for s in order]
def first_negative(q, Tmax=600):
    q = flint.fmpq(q.numerator, q.denominator)
    v = [sum((c * q**j for j, c in enumerate(p)), flint.fmpq(0)) for p in bp]
    if v[ix[start]] < 0: return 0
    for T in range(1, Tmax + 1):
        v = [sum(((c0 + c1 * q) * v[j] for j, c0, c1 in row), flint.fmpq(0)) for row in rows]
        if v[ix[start]] < 0: return T
    return None
out = []
for k in (2, 3):
    for j in range(1, 13):
        for sgn in (1, -1):
            q = k + sgn * Fr(1, 10**j)
            out.append({'k': k, 'j': j, 'side': '+' if sgn > 0 else '-', 'first_negative_T': first_negative(q)})
            print(json.dumps(out[-1]), flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
