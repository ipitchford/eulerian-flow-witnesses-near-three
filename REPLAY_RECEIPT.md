# Release replay

One replay of the frozen candidate bytes (before the DOI was added), from a fresh extraction, 17 December 2026, on macOS
(Apple silicon) with one thread and uv 0.10.4. Only release metadata changed afterwards: the version and DOI line of
`manuscript.tex` and `manuscript.pdf`, two paragraphs of `README.md`, a release line at the end of `AI_INDEX.md`,
`SHA256SUMS`, and the new files `CITATION.cff`, `.zenodo.json`, `ENVIRONMENT.txt`, `RESEARCH_GATES.json`, `REVIEW.md`,
`REPLAY_RECEIPT.md` and `.github/workflows/verify.yml`.

## Programs

- `code/verify.py` (default mode) from the top folder, CPython 3.12.11 with python-flint 0.7.1: exit 0, "ALL REQUESTED CHECKS
  PASSED", about 128 seconds of wall-clock time and about 250 MB of memory. It rewrites `results/`; afterwards every
  file of the extraction was byte-identical to the shipped copy (brute-force check of 131,088 histories, interval certificates
  for N = 12, 16, 20, both near-integer certificates with their negative controls, theorem constants, threshold table and
  integer probe). `SHA256SUMS` was verified before the run.
- Point certificates (Table 4): `code/point_eval.cpp` compiled with Apple clang (`-O2 -std=c++17`) and GMP 6.3, then
  `code/replay_points.py` on a separate copy: exit 0 in about 220 seconds; all five values identical to
  `data/points/` and negative. No shipped file changed; the run leaves a Python bytecode cache in `code/__pycache__/`
  (`replay_points.py` starts its helper without `-B`).
- The optional `--full` mode (N = 24 and 28) was not rerun at release; its two polynomials are shipped and were reproduced
  during the review by the independent implementation described in Section 9 of the paper.

## Negative controls

Each in its own extraction; each run stopped with exit status 1.

- `verify_intervals.py` (N = 16) with one coefficient of `data/polynomials/A16_401.txt` increased by 1: the rebuilt polynomial
  differs from the shipped file.
- `verify.py` with one value of `data/threshold_table.csv` changed: the figure-data check fails.
- All 14 Python scripts in `code/` refuse to run under `python -O`.

## Manuscript

`tectonic` 0.17.0 of the frozen `manuscript.tex` reproduced the text of the frozen PDF. After the version and DOI line was
added the PDF was rebuilt the same way; every page was inspected.

## Continuous integration

GitHub Actions (`.github/workflows/verify.yml`, ubuntu-24.04): `SHA256SUMS`, `code/verify.py` and the point replay with
assertions enabled, `results/` unchanged afterwards, `-O` refusal of every script and the altered polynomial coefficient.
