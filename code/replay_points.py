"""Replay the five rational-point certificates with the compiled exact evaluator point_eval.

usage: replay_points.py PACKAGE_ROOT POINT_EVAL_BINARY WORKDIR OUT.json
WORKDIR receives the regenerated transfer files (up to 41 MB each; not shipped)."""
import sys, json, subprocess, hashlib, time
if sys.flags.optimize:
    raise SystemExit("refusing to run under python -O")
from pathlib import Path
HERE = Path(__file__).resolve().parent
POINTS = [(390, 32, 39, 10, 1057), (395, 36, 79, 20, 972), (399, 40, 399, 100, 939),
          (401, 40, 401, 100, 1290), (405, 44, 81, 20, 1227)]
root, binary, work, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
work.mkdir(parents=True, exist_ok=True)
res = []
for label, N, a, b, T in POINTS:
    t = time.time()
    tf = work / f'transfer{N}.txt'
    if not tf.exists():
        subprocess.run([sys.executable, '-I', str(HERE / 'export_transfer_indep.py'), str(N), str(tf)], check=True)
    pf = work / f'point{label}-replay.txt'
    subprocess.run([str(binary), str(tf), str(a), str(b), str(T), str(pf)], check=True, stderr=subprocess.DEVNULL)
    got = pf.read_text().split(); ref = (root / 'data' / 'points' / f'point{label}.txt').read_text().split()
    ok = got[:5] == ref[:5] and got[5] == ref[5] and int(got[4]) == T and got[5].startswith('-')
    res.append({'q': f'{a}/{b}', 'N': N, 'first_negative_T': int(got[4]), 'final_value_negative': got[5].startswith('-'),
                'identical_to_shipped_record': ok,
                'final_value_sha256': hashlib.sha256(got[5].encode()).hexdigest()})
    print(json.dumps(res[-1]), flush=True)
    print(f'  ({label}: {time.time() - t:.1f} s)', file=sys.stderr, flush=True)
    if not ok:
        raise SystemExit('point replay mismatch')
out.write_text(json.dumps(res, indent=1) + '\n')
