"""Independent reconstruction of the four-valent socket transfer recurrence.

Written from the mathematical rules only (no code shared with the bundle).
State: (h, P) with h = sockets on the hub's vertex, P = sorted tuple of the
other positive socket counts. Parts equal to 1 (or h == 1) give zero states.
"""
import sys
from functools import lru_cache
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O: assertions carry proof obligations")

def norm(h, P):
    P = tuple(sorted(x for x in P if x > 0))
    if h == 1 or 1 in P:
        return None
    return (h, P)

def step_rules(s):
    """Linear combination after one round: dict state -> (c0, c1) meaning c0 + c1*q."""
    h, P = s
    out = {}
    def add(t, c0, c1=0):
        if t is None:
            return
        a, b = out.get(t, (0, 0))
        out[t] = (a + c0, b + c1)
    # chosen socket on hub vertex: (h-1) choices, (q-2)(h;P) + (2;P,h-2)
    add(s, -2 * (h - 1), h - 1)
    add(norm(2, P + (h - 2,)), h - 1)
    # chosen socket on another vertex with k sockets: k choices per occurrence
    for idx in range(len(P)):
        k = P[idx]
        R = P[:idx] + P[idx + 1:]
        add(norm(h + k, R), k)
        add(norm(h + 1, R + (k - 1,)), -k)
        add(norm(k + 1, R + (h - 1,)), -k)
        add(norm(2, R + (h - 1, k - 1)), k)
    return {t: v for t, v in out.items() if v != (0, 0)}

def reachable(N):
    start = (4, (4,) * (N // 4 - 1))
    seen = {start: None}
    order = [start]
    i = 0
    rules = {}
    while i < len(order):
        s = order[i]; i += 1
        r = step_rules(s); rules[s] = r
        for t in r:
            if t not in seen:
                seen[t] = None; order.append(t)
    return start, order, rules

@lru_cache(maxsize=None)
def pairing(parts):
    """Sum over perfect matchings of sockets of F; returns integer coefficient list in q.
    Recursion on the smallest part's distinguished socket."""
    parts = tuple(sorted(x for x in parts if x > 0))
    if not parts:
        return (1,)
    if parts[0] == 1:
        return (0,)
    a = parts[0]; rest = parts[1:]
    acc = {}
    def addpoly(p, c, shift=0):
        for j, v in enumerate(p):
            acc[j + shift] = acc.get(j + shift, 0) + c * v
    # partner in same vertex: a-1 choices, loop factor (q-1)
    base = pairing(tuple(rest) + (a - 2,))
    addpoly(base, (a - 1), 1)
    addpoly(base, -(a - 1), 0)
    for idx in range(len(rest)):
        k = rest[idx]; R = rest[:idx] + rest[idx + 1:]
        addpoly(pairing(R + (a + k - 2,)), k)       # contract the new edge
        addpoly(pairing(R + (a - 1, k - 1)), -k)    # delete the new edge
    d = max(acc) if acc else 0
    poly = [acc.get(j, 0) for j in range(d + 1)]
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return tuple(poly)
