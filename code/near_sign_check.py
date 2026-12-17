"""Exact sanity check of signs of A_{12,T}(k +/- 1e-12) near k=2,3 (rational arithmetic)."""
import sys, json, math
if sys.flags.optimize: raise SystemExit("refusing -O")
from fractions import Fraction as Fr
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing
start, order, rules = reachable(12)
def seq(q, T):
    v = {s: sum(c*q**j for j, c in enumerate(pairing((s[0],)+s[1]))) for s in order}
    out = [v[start]]
    for _ in range(T):
        v = {s: sum((c0 + c1*q)*v[t] for t, (c0, c1) in rules[s].items()) for s in order}
        out.append(v[start])
    return out
d = Fr(1, 10**12)
res = {}
for k, Tmax in ((2, 340), (3, 400)):
    for sgn in (1, -1):
        a = seq(k + sgn*d, Tmax)
        neg = [T for T, x in enumerate(a) if x < 0]
        res[f"k={k} q=k{'+' if sgn>0 else '-'}1e-12"] = {'first_negative_T': neg[0] if neg else None,
            'parity_of_negatives': sorted({T % 2 for T in neg if T >= (neg[0] if neg else 0)})}
print(json.dumps(res, indent=1))
