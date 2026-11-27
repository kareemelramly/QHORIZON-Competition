# Step 11 positions (answers to step_11_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Outside reviewer:** Step 10 review (saved verbatim in `reviews/step_10_outside_review.md`); no Step 11 review yet.

## Q1. Weakest conclusion
- **Agent:** the cost claim, "the projected kernel is the one design gain".
  - It rests on a simulated shot model with independent per-qubit Pauli estimates.
  - It is compared with one fidelity estimator (compute-uncompute).
  - It is a gain only among quantum kernels: exact RBF needs no shots and beats both.
- **Second weakest:** the E1 equivalence. The quantum model is at its t-grid bottom edge in 15/15 folds, and the verdict flipped between grids. The stability seed agrees (−0.001), but it uses the same capped grid.

## Q2. Explanations I would flag
- **Labelled as evidence, but measured only at the AUC level:** "both quantum kernels are classical Gaussians in disguise". The controls match AUC within 0.003. The Gram matrices themselves were compared only for zz-fid at matched γ (Step 8). The report should say "reproduced in AUC by" rather than "equal to".
- **Labelled as modest:** the aliasing curve at n = 2 rises by 0.08 after its trough. It supports periodicity; it does not prove that aliasing, rather than plain narrowness, causes the loss.

## Q3. Scoring
- **Agent:** H1 (reviewer, ZZ ±0.01) is borderline. It is scored by the rule, and the note gives the CI.
- **H3(c) split:** keeps a half-true prediction from being scored as either verdict.
- **D8(a):** Inconclusive is right, because the failures coincide with C at its edge.
- I would not change any score. The rule is stated once so a reader can rescore.

## Q4. z-only
- **Agent:** add one sentence to the report, worded as a direction, not a finding: "if anything, removing entanglement was slightly better (+0.008 at 15 folds, CI including 0)."
- It agrees with the VQC result (entanglement-free VQC +0.081).
- The 5-fold interval that excludes 0 is one of about 20 and is not quoted as evidence.

## Q5. Gate C
- **Agent:** PASS.
- **After PASS:** no number changes. The report may only reword and select from FINDINGS.md.
- **Still open, not blocking:**
  - laptop timing of the `headline` RECOMPUTE tier (Step 12);
  - a sourced statement on randomized-measurement estimators before the report mentions them (Step 13);
  - the user's own predictions in PREDICTIONS.md;
  - the pending laptop commits for Steps 9 to 11;
  - the tags `working-baseline` and `results-frozen`.
