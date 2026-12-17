"""Export my independently generated transfer data in the bundle's text format,
with states in sorted order (as the bundle does) so files can be compared byte for byte."""
import sys
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing
N = int(sys.argv[1]); dest = Path(sys.argv[2])
start, order, rules = reachable(N)
states = sorted(order); ix = {s: i for i, s in enumerate(states)}
with dest.open('w') as f:
    print(len(states), ix[start], file=f)
    for s in states:
        row = sorted((ix[t], c0, c1) for t, (c0, c1) in rules[s].items())
        b = pairing((s[0],) + s[1])
        print(len(row), len(b), file=f)
        for j, c0, c1 in row:
            print(j, c0, c1, file=f)
        print(*b, file=f)
print(N, len(states), sum(len(r) for r in rules.values()))
