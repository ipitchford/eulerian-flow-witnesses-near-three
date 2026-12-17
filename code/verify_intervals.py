"""Rebuild the interval polynomials A_{N,T} from the recurrence, compare them with the shipped
coefficient files, check exact identities, and certify the sign on each closed interval.

usage: verify_intervals.py PACKAGE_ROOT OUT.json [N ...]   (default N = 12 16 20)"""
import sys, json, time, math
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O: checks carry proof obligations")
sys.set_int_max_str_digits(0)
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_poly import build
from interval_sign import all_negative

CASES = [(12, 401, '2.75', '2.9999999999999', 'A12_401.json'),
         (12, 400, '3.0000000000001', '3.15', 'A12_400.json'),
         (16, 401, '3.1', '3.4', 'A16_401.txt'),
         (20, 400, '3.35', '3.55', 'A20_400.txt'),
         (24, 601, '3.5', '3.7', 'A24_601.txt'),
         (28, 800, '3.65', '3.8', 'A28_800.txt')]

def require(ok, msg):
    if not ok:
        raise ValueError('CHECK FAILED: ' + msg)

def load(path):
    if path.suffix == '.json':
        return [int(v) for v in json.loads(path.read_text())]
    v = [int(x) for x in path.read_text().split()]
    require(v[0] == len(v) - 2, 'degree header mismatch in ' + path.name)
    return v[1:]

def value(c, q):
    return sum(x * q ** j for j, x in enumerate(c))

def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    wanted = {int(x) for x in sys.argv[3:]} or {12, 16, 20}
    res = []
    for N, T, a, b, name in CASES:
        if N not in wanted:
            continue
        t = time.time()
        dim, A = build(N, T)
        c = [int(x) for x in A.coeffs()]
        stored = load(root / 'data' / 'polynomials' / name)
        require(c == stored, f'rebuilt polynomial differs from shipped file {name}')
        require(len(c) - 1 == T + N // 2 and c[-1] == 3 ** (T + N // 4), 'degree / leading coefficient')
        require(value(c, 2) == (N - 1) ** T * math.prod(range(1, N, 2)), 'q=2 identity')
        require(value(c, 3) == 6 ** (N // 4) * math.factorial(N // 2) * (3 * N // 2 - 1) ** T, 'q=3 identity')
        ncoef, neg = all_negative(c, a, b)
        require(neg, f'interval [{a},{b}] not certified')
        res.append({'N': N, 'T': T, 'transfer_states': dim, 'degree': len(c) - 1,
                    'rebuilt_equals_shipped': True, 'identities_q2_q3': True,
                    'interval': [a, b], 'transformed_coefficients': ncoef, 'all_strictly_negative': True,
                    'witness_order_bound': T + N // 4})
        print(json.dumps(res[-1]), flush=True)
        print(f'  (N={N}: {time.time() - t:.1f} s)', file=sys.stderr, flush=True)
    out.write_text(json.dumps(res, indent=1) + '\n')

if __name__ == '__main__':
    main()
