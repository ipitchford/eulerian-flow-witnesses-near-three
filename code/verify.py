"""One-command verifier for the package. Run from anywhere:

  uv run --no-project --python 3.12 --with python-flint==0.7.1 python3 -I -B code/verify.py [--full]

Default (about 2-3 minutes): brute-force check of the recurrence, rebuild and exact sign
certificates for N = 12, 16, 20, both near-integer spectral certificates (q near 3 and near 2),
exact threshold table, integer eigenvector probe.  --full adds N = 24 and 28 (about 40 minutes
and about 3 GB of memory for N = 28).  Point replays need the compiled C++ evaluator; see README.
Results are written to results/; timings go to the terminal only."""
import sys, subprocess, json
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O: checks carry proof obligations")
from pathlib import Path
CODE = Path(__file__).resolve().parent
ROOT = CODE.parent
RES = ROOT / 'results'
RES.mkdir(exist_ok=True)
py = [sys.executable, '-I', '-B']
def run(args, out=None):
    print('>>', ' '.join(Path(str(a)).name if i == 0 else str(a) for i, a in enumerate(args)), flush=True)
    r = subprocess.run(py + [str(a) for a in args], capture_output=True, text=True)
    sys.stderr.write(r.stderr)
    if r.returncode != 0:
        print(r.stdout); raise SystemExit('FAILED: ' + str(args))
    if out:
        (RES / out).write_text(r.stdout)
    return r.stdout
run([CODE / 'bruteforce_check.py'], 'bruteforce_check.txt')
Ns = ['12', '16', '20'] + (['24', '28'] if '--full' in sys.argv else [])
run([CODE / 'verify_intervals.py', ROOT, RES / ('intervals_full.json' if '--full' in sys.argv else 'intervals.json')] + Ns)
for k, rnum, rden, rho_num, rho_den in ((3, 1, 10**12, 171, 10), (2, 1, 10**12, 20, 1)):
    run([CODE / 'near_integer_cert.py', 'verify', k, ROOT / 'data' / 'certificates' / f'basis_k{k}.json',
         rnum, rden, rho_num, rho_den, RES / f'near{k}_certificate.json'])
    run([CODE / 'near_integer_cert.py', 'negative-control', k, ROOT / 'data' / 'certificates' / f'basis_k{k}.json',
         rnum, rden, rho_num, rho_den], f'near{k}_negative_controls.txt')
run([CODE / 'theorem_constants.py', RES], 'theorem_constants.json')
run([CODE / 'near_sign_check.py'], 'near_sign_check.txt')
run([CODE / 'threshold_table.py', RES / 'threshold_table.json'])
run([CODE / 'integer_probe.py'], 'integer_probe.txt')
# the figure data file must agree with the freshly computed threshold table
import csv
fresh = json.loads((RES / 'threshold_table.json').read_text())
look = {(r['k'], r['j'], r['side']): r['first_negative_T'] for r in fresh}
with open(ROOT / 'data' / 'threshold_table.csv') as f:
    for row in csv.DictReader(f):
        j = int(row['j'])
        assert (int(row['k3plus']), int(row['k3minus']), int(row['k2plus']), int(row['k2minus'])) == \
            (look[(3, j, '+')], look[(3, j, '-')], look[(2, j, '+')], look[(2, j, '-')]), 'figure data differs'
print('figure data file data/threshold_table.csv agrees with results/threshold_table.json')
print('ALL REQUESTED CHECKS PASSED')
