"""Independent rational spectral certificate for A_{12,T}(q) near an integer k in {2,3}.

Written from the mathematical argument (not from the earlier package's code). Usage:
  near_integer_cert.py propose K OUT.json
      floating eigenvectors -> rational basis (a proposal only; never used as proof)
  near_integer_cert.py verify K IN.json R_NUM R_DEN RHO_NUM RHO_DEN [SUMMARY.json]
      exact rational verification (python-flint fmpq_mat); no eigensolver is used.

For every complex q with |q-k| <= r it proves
  A_T(q) = (q-k) h(q) lambda(q)^T + R_T(q),  |R_T(q)| <= C rho^T  (all T >= 0),
where lambda(q) is a simple eigenvalue (real for real q) and h(q) is enclosed in an
explicit real interval for real q.  The checks are explicit `require` calls, and the
script refuses to run under python -O.
"""
import sys, json, math
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O: checks carry proof obligations")
from fractions import Fraction as Fr
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from socket_rules import reachable, pairing
import flint

N = 12
SCALE = 10**14


def require(ok, msg):
    if not ok:
        raise ValueError("CERTIFICATE CHECK FAILED: " + msg)


def system():
    start, order, rules = reachable(N)
    states = sorted(order)
    ix = {s: i for i, s in enumerate(states)}
    n = len(states)
    M0 = [[0] * n for _ in range(n)]
    K0 = [[0] * n for _ in range(n)]
    for s in states:
        for t, (c0, c1) in rules[s].items():
            M0[ix[s]][ix[t]] += c0
            K0[ix[s]][ix[t]] += c1
    bpolys = [pairing((s[0],) + s[1]) for s in states]
    return states, ix[start], M0, K0, bpolys


def taylor(poly, k):
    """Coefficients of p(k+d) as a polynomial in d."""
    return [sum(poly[i] * math.comb(i, j) * k ** (i - j) for i in range(j, len(poly)))
            for j in range(len(poly))]


def propose(k, out):
    import numpy as np
    states, i0, M0, K0, b = system()
    M = np.array(M0, float) + k * np.array(K0, float)
    w, V = np.linalg.eig(M)
    order = sorted(range(len(w)), key=lambda j: -abs(w[j]))
    cols, blocks, used = [], [], set()
    for j in order:
        if j in used:
            continue
        if abs(w[j].imag) < 1e-9:
            cols.append(V[:, j].real); blocks.append([[w[j].real]]); used.add(j)
        else:
            if w[j].imag < 0:
                continue
            p = min((x for x in range(len(w)) if x not in used and x != j),
                    key=lambda x: abs(w[x] - w[j].conjugate()))
            used.update((j, p))
            cols += [V[:, j].real, V[:, j].imag]
            a, c = w[j].real, w[j].imag
            blocks.append([[a, c], [-c, a]])
    P = np.column_stack(cols)
    n = len(states)
    D = np.zeros((n, n)); pos = 0
    for blk in blocks:
        m = len(blk); D[pos:pos + m, pos:pos + m] = blk; pos += m
    doc = {'N': N, 'k': k, 'scale': SCALE,
           'P': [[int(round(x * SCALE)) for x in row] for row in P],
           'D': [[int(round(x * SCALE)) for x in row] for row in D],
           'note': 'proposed by a floating eigensolver; verification is exact and does not use it'}
    Path(out).write_text(json.dumps(doc))
    print('proposed basis written to', out, '; leading eigenvalues',
          [complex(round(w[j].real, 6), round(w[j].imag, 6)) for j in order[:3]])


def mat(rows, den=1):
    return flint.fmpq_mat([[flint.fmpq(x, den) for x in r] for r in rows])


def norminf(A):
    return max(sum(abs(A[i, j]) for j in range(A.ncols())) for i in range(A.nrows()))


def vnorm(v):
    return max(abs(v[i, 0]) for i in range(v.nrows()))


def down(x, scale=10**6):
    """Outward rounding to 6 decimals (lower end), returned as an exact decimal string."""
    v = (x * scale).floor()
    return f"{int(v) / scale:.6f}"


def up(x, scale=10**6):
    """Outward rounding to 6 decimals (upper end)."""
    v = (x * scale).ceil()
    return f"{int(v) / scale:.6f}"


def f6(x):
    x = Fr(int(x.p), int(x.q))
    return float('%.6g' % float(x))


def verify(k, path, r, rho, summary=None, doc=None):
    if doc is None:
        doc = json.loads(Path(path).read_text())
    require(doc['k'] == k and doc['N'] == N, 'basis file is for a different case')
    states, i0, M0, K0, bpolys = system()
    n = len(states)
    P = mat(doc['P'], doc['scale'])
    D = mat(doc['D'], doc['scale'])
    Mk = mat(M0) + mat(K0) * k
    Pinv = P.inv()
    require(P * Pinv == flint.fmpq_mat(n, n, [1 if i == j else 0 for i in range(n) for j in range(n)]),
            'exact inverse check')
    B0 = Pinv * Mk * P
    Kt = Pinv * mat(K0) * P
    eps, kap = norminf(B0 - D), norminf(Kt)
    eta = eps + r * kap        # ||B(q) - D||_inf <= eta for all complex q, |q-k| <= r
    require(eta < flint.fmpq(1, 100), "perturbation too large")
    a = D[0, 0]
    require(all(D[0, j] == 0 and D[j, 0] == 0 for j in range(1, n)), 'first coordinate not isolated in D')
    require(a < 0, 'isolated eigenvalue centre is not negative')
    # (i) On |z-a| = 1, rows j >= 1 of zI - D are strictly dominant with margin >= 1;
    #     row 0 equals z - a, of modulus 1.  Hence ||(zI-D)^{-1}||_inf <= 1 (Varah).
    marg = [abs(a - D[j, j]) - 1 - sum(abs(D[j, c]) for c in range(n) if c != j) for j in range(1, n)]
    require(min(marg) >= 1, 'contour |z-a|=1 margin < 1')
    # (ii) Gershgorin: row 0 disc lies in |z-a| <= eta; every other disc in |z| <= mu + eta.
    mu = max(sum(abs(D[j, c]) for c in range(n)) for j in range(1, n))
    require(-a - eta > mu + eta, 'isolated disc not separated from the rest')
    require(-a - eta > rho and mu + eta < rho, 'rho does not separate lambda from the rest')
    # (iii) closure vector expansion b(k+d) = sum_j b_j d^j and the eigen-identity M(k) b_0 = c b_0
    deg = max(len(p) for p in bpolys)
    tay = [taylor(list(p) + [0] * (deg - len(p)), k) for p in bpolys]
    bk = [flint.fmpq_mat([[tay[s][j]] for s in range(n)]) for j in range(deg)]
    Mb = Mk * bk[0]
    nonzero = [s for s in range(n) if bk[0][s, 0] != 0]
    ratios = {str(Mb[s, 0] / bk[0][s, 0]) for s in nonzero}
    require(len(ratios) == 1 and all(Mb[s, 0] == 0 for s in range(n) if bk[0][s, 0] == 0),
            'b(k) is not an eigenvector of M(k)')
    cf = Fr(ratios.pop())
    c = flint.fmpq(cf.numerator, cf.denominator)
    require(abs(a - c) > 2, 'closure eigenvalue too close to the contour')
    v = [Pinv * x for x in bk]
    u = Pinv * mat(K0) * bk[0]
    y = [P[i0, j] for j in range(n)]
    Y = sum(abs(x) for x in y)
    # (iv) amplitude: y Pi(q) P^{-1} b(q) = (q-k) h(q), with
    #      |h - h_ref| <= Y (eta V + beta) / (1 - eta)
    V = vnorm(v[1]) + vnorm(u) / (abs(a - c) - 1)
    beta = sum(vnorm(v[j]) * r ** (j - 1) for j in range(2, deg))
    href = y[0] * (v[1][0, 0] + u[0, 0] / (a - c))
    herr = Y * (eta * V + beta) / (1 - eta)
    require(abs(href) > herr, 'amplitude enclosure contains zero')
    # (v) remainder on |z| = rho
    m_rho = min(abs(rho - abs(D[j, j])) - sum(abs(D[j, cc]) for cc in range(n) if cc != j) for j in range(n))
    require(m_rho - eta > 0, 'remainder contour not dominant')
    bnorm = sum(vnorm(v[j]) * r ** j for j in range(deg))
    C = Y * bnorm * rho / (m_rho - eta)
    lam_lo, lam_hi = a - eta, a + eta
    res = {'k': k, 'N': N, 'radius': str(r), 'rho': str(rho),
           'closure_eigenvalue_at_k': str(c), 'closure_at_start': int(bk[0][i0, 0]),
           'lambda_lower': down(lam_lo), 'lambda_upper': up(lam_hi),
           'other_spectrum_radius_upper': up(mu + eta),
           'h_lower': down(href - herr), 'h_upper': up(href + herr),
           'remainder_constant_upper': int(C.floor()) + 1,
           'all_checks_passed': True}
    out = json.dumps(res, indent=1, sort_keys=True)
    print(out)
    if summary:
        Path(summary).write_text(out + '\n')
    return res


def negative_controls(k, path, r, rho):
    """Each deliberately broken input must be rejected by an explicit check."""
    base = json.loads(Path(path).read_text())
    cases = []
    bad = json.loads(json.dumps(base)); bad['P'][0][0] += bad['scale'] // 100
    cases.append(('basis entry perturbed by 1%', bad, r, rho))
    bad = json.loads(json.dumps(base)); bad['D'][0][0] = bad['D'][0][0] // 2
    cases.append(('isolated eigenvalue centre halved', bad, r, rho))
    cases.append(('remainder radius below the subdominant spectrum', base, r, flint.fmpq(16, 1)))
    cases.append(('radius around k enlarged to 1e-3', base, flint.fmpq(1, 1000), rho))
    for name, doc, rr, rh in cases:
        try:
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                verify(k, path, rr, rh, None, doc)
        except ValueError as exc:
            print(f'negative control rejected ({name}): {exc}')
            continue
        raise SystemExit(f'NEGATIVE CONTROL ACCEPTED: {name}')
    print('all negative controls rejected')


if __name__ == '__main__':
    mode, k = sys.argv[1], int(sys.argv[2])
    if mode == 'negative-control':
        negative_controls(k, sys.argv[3], flint.fmpq(int(sys.argv[4]), int(sys.argv[5])),
                          flint.fmpq(int(sys.argv[6]), int(sys.argv[7])))
    elif mode == 'propose':
        propose(k, sys.argv[3])
    else:
        r = flint.fmpq(int(sys.argv[4]), int(sys.argv[5]))
        rho = flint.fmpq(int(sys.argv[6]), int(sys.argv[7]))
        verify(k, sys.argv[3], r, rho, sys.argv[8] if len(sys.argv) > 8 else None)
