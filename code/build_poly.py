"""Build A_{N,T}(q) as an exact integer polynomial with python-flint, compare to a stored file."""
import sys, json, time, hashlib
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
sys.set_int_max_str_digits(0)
from pathlib import Path
import flint
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing

def build(N, T):
    start, order, rules = reachable(N)
    ix = {s: i for i, s in enumerate(order)}
    q = flint.fmpz_poly([0, 1])
    vec = [flint.fmpz_poly(list(pairing((h,) + P))) for (h, P) in order]
    rows = [[(ix[t], c0, c1) for t, (c0, c1) in rules[s].items()] for s in order]
    for _ in range(T):
        new = []
        for row in rows:
            acc = flint.fmpz_poly(0)
            for j, c0, c1 in row:
                if c0: acc += c0 * vec[j]
                if c1: acc += c1 * (q * vec[j])
            new.append(acc)
        vec = new
    return len(order), vec[ix[start]]

if __name__ == '__main__':
    N, T, stored = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    t = time.time()
    dim, A = build(N, T)
    coeffs = [int(c) for c in A.coeffs()]
    if stored.endswith('.json'):
        ref = [int(v) for v in json.loads(Path(stored).read_text())]
    else:
        vals = [int(v) for v in Path(stored).read_text().split()]
        assert vals[0] == len(vals) - 2
        ref = vals[1:]
    ok = coeffs == ref
    digest = hashlib.sha256((' '.join(map(str, coeffs))).encode()).hexdigest()
    print(json.dumps({'N': N, 'T': T, 'states': dim, 'degree': len(coeffs) - 1,
                      'matches_stored_file': ok, 'coeff_sha256': digest,
                      'seconds': round(time.time() - t, 1)}))
    assert ok, 'MISMATCH'
