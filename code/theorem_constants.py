"""Derive the explicit witness-order bounds of Theorems 2 and 3 from the certificate summaries.

usage: theorem_constants.py RESULTS_DIR   (reads near3_certificate.json, near2_certificate.json)
Exact rational checks that the rounded constants used in the paper are implied by the
certificates, then evaluates the bounds at |q-k| = 10^-12 (and the lower bounds)."""
import sys, json, math
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
from fractions import Fraction as Fr
from pathlib import Path
R = Path(sys.argv[1])
out = {}
for k, h_abs, lam_abs, rho, ratio in ((3, Fr(4), Fr(193, 10), Fr(171, 10), Fr(193, 171)),
                                       (2, Fr(37), Fr(45, 2), Fr(20), Fr(9, 8))):
    c = json.loads((R / f'near{k}_certificate.json').read_text())
    assert c['all_checks_passed']
    # certificate identity: the right integer, family size, radius around k and contour radius
    assert c['k'] == k and c['N'] == 12, 'certificate identifier'
    assert Fr(c['radius']) == Fr(1, 10**12), 'certificate radius around k'
    assert Fr(c['rho']) == rho, 'certificate contour radius'
    hmin = min(abs(Fr(c['h_lower'])), abs(Fr(c['h_upper'])))
    assert Fr(c['h_lower']) * Fr(c['h_upper']) > 0 and hmin > h_abs, 'h constant'
    assert -Fr(c['lambda_upper']) > lam_abs, 'lambda constant'
    assert Fr(c['rho']) == rho and lam_abs / rho == ratio
    C = c['remainder_constant_upper']
    # the constants displayed in Lemma 4 of the manuscript must be exactly these outputs
    shown = {3: ('-19.311305', '-19.311304', '-4.066518', '-4.009035', 759343900),
             2: ('-22.561543', '-22.561542', '37.375682', '37.376107', 2477144)}[k]
    assert (c['lambda_lower'], c['lambda_upper'], c['h_lower'], c['h_upper'], C) == shown, 'paper constants differ from certificate'
    sign_h = 1 if Fr(c['h_lower']) > 0 else -1
    rows = {}
    for side in (+1, -1):
        d = Fr(1, 10**12)
        L = math.log(C / (float(h_abs) * float(d))) / math.log(float(ratio))
        # parity making (q-k) h lambda^T negative: lambda<0, so need sign(side*h)*(-1)^T < 0
        want_odd = (side * sign_h) > 0
        T = math.floor(L) + 1
        while (T % 2 == 1) != want_odd:
            T += 1
        assert T > L and T <= math.floor(L) + 2
        # exact rational confirmation of dominance at this T: h_abs*d*lam_abs^T > C*rho^T
        assert h_abs * d * ratio ** T > C, "dominance fails at the certified T"
        n_upper = T + 3
        # lower bound (Lemma 6): delta (n+1) [4(k+delta)]^n > k-1 ; smallest admissible n
        n = 1
        while not (d * (n + 1) * (4 * (k + d)) ** n > k - 1):
            n += 1
        rows['q=k%s1e-12' % ('+' if side > 0 else '-')] = {'L': round(L, 3), 'certified_T': T,
            'parity': 'odd' if T % 2 else 'even', 'upper_bound_vertices': n_upper, 'lower_bound_vertices': n}
    out[f'k={k}'] = {'remainder_constant_C': C, 'h_abs_lower_used': str(h_abs), 'lambda_abs_lower_used': str(lam_abs),
                     'rho': str(rho), 'ratio': str(ratio), 'at_distance_1e-12': rows}
print(json.dumps(out, indent=1))
