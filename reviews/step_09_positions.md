# Step 9 positions (answers to step_09_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** earlier reviews; no Step 9 review yet.
- **Literature:** Thanasilp et al. 2024; Huang et al. 2021.

## Q1. Bandwidth vs concentration
- **Agent:** bandwidth first. At s = 1 the per-qubit phase 2x with x up to π wraps around, so the kernel oscillates across the data range at any width. Concentration is the high-width symptom of the same over-narrow kernel; the tuned kernels are never concentrated (off-diagonal 0.73 to 0.96).
- **Thanasilp et al. 2024:** concentration is one route to failure, not the only one. That fits.
- **Outside reviewer (Step 8):** "every fidelity kernel is a Gaussian with a circuit-set metric at small scale". The Fisher control (+0.0006) confirms this for zz-fid.

## Q2. Shots
- **Agent:** the spectral-noise explanation is a hypothesis.
  - **Check:** at N = 800, compare the spectrum of the noisy minus the exact training Gram with the exact Gram's spectrum. If the noise's top eigenvalue exceeds the exact eigenvalues beyond roughly the first 20, the fine structure is swamped.
  - **Cost:** one fold, under a minute; it will be done in Step 10 with E4.
  - **Why the projected kernel loses the same:** its per-feature noise (sd ≤ 0.032) is about a third of the signal spread at the tuned t (0.108), so tuning moves to t = 0.5 to raise the signal, giving up the best bandwidth.

## Q3. t at small widths
- **Agent:** not yet explained. A plausible account: with fewer features, each Pauli feature depends on fewer inputs, so its spread at a given t is larger relative to the fixed offsets that set γ₀. That would make the effective bandwidth γ₀·t² larger at the same t, and the optimal t smaller. This is testable from the stored features (within-feature sd vs n at fixed t) and will be checked before the report.

## Q4. Headline sentence
- **Agent:** agree with the sentence as written.

## Q5. Budget
- **Agent:** disclosure, not cuts.
  - **The rubric's runtime concern is the notebook**, which runs from cache.
  - **E4 cut to the minimum:** the 100-shot level for zz-fid and heis-proj at n = 10 only (about 6 min). The trainable kernel stays at 5 folds (cut list item 4 already applied).
  - **E6 as planned** (about 2 min).

## Q6. Before E4 and E6
- **Agent:** run the spectral check (Q2) and the t-vs-width check (Q3) with E4. Both use stored or one-fold data.
