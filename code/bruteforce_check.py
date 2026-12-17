"""Direct check of the recurrence: build every labelled history explicitly for small N, T,
evaluate each flow polynomial from the edge-subset definition, and compare the sum with A_{N,T}."""
import sys, json, itertools
if sys.flags.optimize: raise SystemExit("refusing to run under python -O")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_poly import build

def flow_poly(nv, edges):
    """F(q) = sum_B (-1)^{m-|B|} q^{|B|-n+k(B)} as an integer coefficient list."""
    m = len(edges); coeff = {}
    for mask in range(1 << m):
        parent = list(range(nv))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        comps = nv; size = 0
        for i in range(m):
            if mask >> i & 1:
                size += 1
                a, b = find(edges[i][0]), find(edges[i][1])
                if a != b: parent[a] = b; comps -= 1
        e = size - nv + comps
        coeff[e] = coeff.get(e, 0) + (-1) ** (m - size)
    d = max(coeff)
    return [coeff.get(j, 0) for j in range(d + 1)]

def matchings(items):
    if not items: yield []; return
    a = items[0]
    for i in range(1, len(items)):
        for rest in matchings(items[1:i] + items[i + 1:]):
            yield [(a, items[i])] + rest

def histories(N, T):
    """Yield (n_vertices, edge list). Sockets are (vertex, label)."""
    base = N // 4
    def rec(t, nv, edges, free, hub):
        if t == T:
            for mt in matchings(free):
                yield nv, edges + [(x[0], y[0]) for x, y in mt]
            return
        for s in free:
            if s == hub: continue
            r = nv
            others = [x for x in free if x not in (s, hub)]
            yield from rec(t + 1, nv + 1, edges + [(r, hub[0]), (r, s[0])], others + [(r, 2), (r, 3)], (r, 2))
    free = [(v, l) for v in range(base) for l in range(4)]
    yield from rec(0, base, [], free, (0, 0))

results = []
total = 0
for N, Tmax in ((4, 4), (8, 2), (12, 1)):
    for T in range(Tmax + 1):
        acc = {}; count = 0
        for nv, edges in histories(N, T):
            count += 1
            for j, c in enumerate(flow_poly(nv, edges)):
                acc[j] = acc.get(j, 0) + c
        direct = [acc.get(j, 0) for j in range(max(acc) + 1)]
        while len(direct) > 1 and direct[-1] == 0: direct.pop()
        _, A = build(N, T)
        rec = [int(c) for c in A.coeffs()]
        ok = direct == rec
        total += count
        results.append({'N': N, 'T': T, 'histories': count, 'equal': ok})
        print(json.dumps(results[-1]), flush=True)
        assert ok, 'brute force disagrees with recurrence'
print(json.dumps({'total_histories': total, 'all_equal': True}))
