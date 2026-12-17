# Review record (public)

Subject: "How large must a flow obstruction be near three? Eulerian witnesses with negative flow polynomial, logarithmic size bounds, and the random-cluster bunkbed problem" (candidate of 17 December 2026).

A five-perspective internal review (editorial, methodology and computation, literature, practitioner, adversarial) was run on the incoming draft, followed by one revision round and separate AI-assisted adversarial checks of the proofs, the recurrence and the near-integer certificates. These are internal AI-assisted checks, not external peer review. No reader found a mathematical error; two of the computations were reproduced independently during the review.

## Substantive objections and responses

1. The novelty of the size theorem was overstated: the upper bound is the Beraha-Kahane-Weiss and Jacobsen-Salas mechanism made uniform and explicit, and the lower bound is an elementary mean-value estimate. Response: the claims table and Section 1.6 now credit the mechanism and say exactly what is added (the Eulerian class, a matching lower bound, uniform two-sided constants and an exact counting reason for the vanishing coefficient).
2. Related literature on real flow roots, chromatic roots and planar duality was missing (Jackson; Dong; Haggard, Pearce and Royle on Welsh's conjecture; Perrett and Thomassen). Response: a paragraph on these works was added, stating what each result does and does not give, and that the search was targeted rather than exhaustive.
3. The bunkbed conclusions depend on an unrefereed transfer theorem. Response: stated in the abstract, Theorem 1, the claims table, the status line and the limitations.
4. The order Theta(log 1/|q-3|) is proved for graphs of maximum degree four only. Response: the definition of nu_4 carries the degree bound; the unrestricted question is listed as open, with the weaker lower bound that holds without it.
5. The leading constants differ by a large factor. Response: stated (a factor of about 20) and listed as an open problem.
6. Verification scope: interval transforms should be recomputed by default, integer-point identities checked, a point replay route given, and scripts should refuse python -O. Response: all done; the README gives one default command and a separate point replay.
7. Readability: no figure, no plain-English summary, provenance narrative in the main text. Response: figures, a claims table, a notation table, a roadmap, a plain-English summary and a provenance appendix were added.
8. Attribution of the parameters of Theorem 1. Response: credited to an unpublished note supplied to Evidence Press, in the claims table and the provenance appendix.

## Adversarial checks of the proofs

9. The verifier's acceptance conditions were weaker than some constants printed in the draft. Response: the paper now prints only constants that are exact outputs of the verifier, and `theorem_constants.py` asserts that the printed constants equal the certificate output.
10. An interval sign check could pass if trailing zero coefficients were dropped. Response: the check now requires the transformed polynomial to have full degree; all six shipped certificates already did, so no result changed.
11. Eventual negativity near the integers holds for N = 12, not for every N (the N = 4 family is never negative for q > 2). Response: all near-integer claims are stated for N = 12 only.
12. The eigenvector argument at q = 2 and 3 needed a restriction on sign assignments, and failure of the eigenvector property at q = 4 does not by itself exclude a pure exponential. Response: Section 3 restricts to globally balanced assignments; Proposition 5 now rests on the scalar test A0 A2 != A1^2, checked for N = 4 to 20 at q = 4 and 5.
13. A remark in a proof of the earlier transfer release applies as stated only to one endpoint. Response: checked against that release; the involution defined there covers the other case, so the conclusion stands; recorded in the limitations.

## Extensions

The analogous result near q = 2 (Theorem 3) was added. A closed form at q = 4 was tested and fails (Proposition 5). An explicit witness graph and a bound on the final bunkbed graph were not attempted; both are listed as open.

## Scope

Nothing is proved at q = 3. No continuous range beyond 3.8 is certified. Size bounds concern the Eulerian flow graph of maximum degree four, not the bunkbed graph. Not formalised in a proof assistant.
