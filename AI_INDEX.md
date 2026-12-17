# AI index

Machine-readable orientation for automated readers. Human readers should start with [README.md](README.md) and [manuscript.pdf](manuscript.pdf).

## Main claims and where they are checked

| Claim | Statement (short) | Proof location | Executable check |
|---|---|---|---|
| Theorem 1 | Negative flow value of a simple 4-regular 4-edge-connected graph at every q in [2.75, 3.8] except 3, and at 3.9, 3.95, 3.99, 4.01, 4.05; bunkbed failure there, conditional on the transfer theorem of DOI 10.5281/zenodo.23063182 | Sections 2, 5, 7 | [code/verify_intervals.py](code/verify_intervals.py), [code/replay_points.py](code/replay_points.py), [data/polynomials](data/polynomials), [data/points](data/points) |
| Theorem 2 | nu_4(q) = Theta(log 1/abs(q-3)) with explicit constants for 0 < abs(q-3) <= 1e-12 | Sections 4-6, Appendix A | [code/near_integer_cert.py](code/near_integer_cert.py), [code/theorem_constants.py](code/theorem_constants.py), [results/near3_certificate.json](results/near3_certificate.json) |
| Theorem 3 | Same near q = 2 | Sections 4-6 | [results/near2_certificate.json](results/near2_certificate.json) |
| Theorem 4 | A_{N,T}(2) = (N-1)^T (N-1)!!, A_{N,T}(3) = 6^{N/4} (N/2)! (3N/2-1)^T | Section 3 (counting proof) | [code/integer_probe.py](code/integer_probe.py), [code/verify_intervals.py](code/verify_intervals.py) |
| Proposition 5 | A_{N,T}(4) and A_{N,T}(5) are not single exponentials (A_0 A_2 != A_1^2) for N <= 20 | Section 3 | [code/integer_probe.py](code/integer_probe.py) |
| Lemma 7 | Minimal witnesses for q > 2 are simple, 4-regular, 4-edge-connected | Section 5 | proof only |
| Lemma 8 | Mean-value lower bound near any integer | Section 6 | proof only |

## Definitions

- Flow polynomial: F_H(q) = sum over edge subsets B of (-1)^{|E|-|B|} q^{|B|-|V|+k(B)}.
- nu_4(q): least number of vertices of a connected loopless graph with all degrees even and at most four, with F_H(q) < 0.
- A_{N,T}(q): sum of F_H(q) over the (N-1)^T (N-1)!! labelled histories of the socket construction with N sockets and T rounds; equals e M_N(q)^T b_N(q).

## Status and scope

- Not peer reviewed; not formalised. Two independent implementations agree on every computed object.
- The bunkbed statements depend on an unrefereed earlier release.
- Nothing is proved at q = 3. No interval beyond 3.8 is certified. Size bounds concern the flow graph, not the bunkbed graph.

## Replay

One command: `uv run --no-project --python 3.12 --with python-flint==0.7.1 python3 -I -B code/verify.py` (add `--full` for N = 24, 28). Do not use `python -O`. Driver: [code/verify.py](code/verify.py).

Release: version 0.1.0-candidate, DOI 10.5281/zenodo.25349269 (concept DOI 10.5281/zenodo.25349268), repository https://github.com/ipitchford/eulerian-flow-witnesses-near-three. Release records: [RESEARCH_GATES.json](RESEARCH_GATES.json) (prior-art and limitation records), [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md) (release replay), [REVIEW.md](REVIEW.md) (internal review record), [ENVIRONMENT.txt](ENVIRONMENT.txt), [CITATION.cff](CITATION.cff).
