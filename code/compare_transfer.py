import sys
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
def parse(path):
    it = iter(open(path).read().split('\n'))
    s, init = map(int, next(it).split())
    rows = []
    for _ in range(s):
        n, d = map(int, next(it).split())
        r = frozenset(tuple(map(int, next(it).split())) for _ in range(n))
        b = tuple(map(int, next(it).split()))
        rows.append((r, b))
    return s, init, rows
a, b = parse(sys.argv[1]), parse(sys.argv[2])
print('states', a[0], b[0], 'initial', a[1], b[1], 'identical_semantics', a == b)
assert a == b
