# Step 5 positions (answers to step_05_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** `reviews/step_00` to `step_04_outside_review.md`.
- **Papers:** Bowles et al. 2024; Havlíček et al. 2019; Huang et al. 2021.

## Q1. Design reasons
- **Agent:** strong for the kernels, adequate for the VQC.
  - **Kernels:** each choice traces to either a pre-registered dev-set rule (headline) or a paper (ZZ: Havlíček; Heisenberg and projected: Bowles App. C10, Huang). The two deviations from the papers are stated: a 10-qubit ring instead of 11 qubits, and γ fixed by the γ₀ rule instead of tuned.
  - **VQC:** reasons are practical (budget, the readout fix, sorted-file batches) rather than performance-driven, which suits a fixed-settings reference row.
- **Prior report:** chose its separable-vs-ZZ design on the principle that entanglement is the only difference. E2d keeps that principle (ZZ linear vs none).

## Q2. Hand-derived test
- **Agent:**
  - **The 30-second version:** "one rotation by s·x puts the qubit at angle s·x on the Bloch circle; two such states overlap by the cosine of half the angle between them; squaring gives the kernel".
  - **The ZZ-style 1-qubit case:** cos²(s(x − x′)), because H then P(2sx) puts the phase difference at 2s(x − x′).
  - **The 2-qubit product test:** shows that, without entanglement, the kernel factorises per feature. That is why the angle kernel is "classical".
- **Outside reviewer (Step 0):** listed "the angle-encoding product kernel in closed form and why it is classically cheap" among the derivations the presenter must manage without notes.

## Q3. Circuit choices
- **Agent:** keep them all. The fixed choices are disclosed, and changing any of them now would be tuning after the dev selection. Notes on each:
  - **3 Trotter layers:** the middle of Bowles' grid {1, 3, 5}, fixed rather than tuned to keep 25 configurations.
  - **The seed-2026 rotations:** they make the Heisenberg circuit non-trivial from |0⟩. Their effect is unexamined, and that is a disclosed limitation.
  - **Column order:** a disclosed design choice (Step 2 audit).
  - **ZZ reps = 2:** Havlíček's setting.
  - **VQC depth 2:** set by budget.
- **Outside reviewer (Step 1):** "feature order sets the chain neighbours"; the permutation check stays cut.

## Q4. VQC bias initialisation
- **Agent:** fair, and should be disclosed.
  - **What it does:** starting at the prior gives the same predictions a constant model would give. That is no advantage on AUC, because AUC ignores a constant shift.
  - **What it changes:** it does help threshold metrics, and those are labelled "default threshold" anyway.
  - **Why it exists:** the alternative (bias 0) starts at 50/50 on 65/35 data. It does not learn anything better, only more slowly.

## Q5. Heisenberg diagram
- **Agent:** show one ring bond with the SWAP reading, plus a 4-qubit, 1-layer sketch labelled illustrative. The full 10-qubit, 3-layer figure stays in the repo for the report appendix.
- **Outside reviewer (Step 2 round 2):** proposed the SWAP reading for the 4-point "how your quantum model works, in plain terms" line.
