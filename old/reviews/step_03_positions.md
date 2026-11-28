# Step 3 positions (answers to step_03_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** `reviews/step_00` to `step_02_round2_outside_review.md`.
- **Papers:** Bowles et al. 2024; Yu et al. 2026; Thanasilp et al. 2024.

## Q1. One factor each?
- **Agent:** yes, with one caveat.
  - **E2:** each sub-experiment changes one thing from heis-proj, and paired circuit printouts will prove it.
  - **E2c's amplitude level** also changes the qubit count (4 instead of 10) as a consequence of the encoding; this is reported, not hidden (kit Step 3 note).
  - **E3** varies width, and features change with it by a pre-registered rule. That coupling is unavoidable and stated.
- **Prior report:** its plan was "E1 to E5, one factor varied each", the same principle.
- **Outside reviewer:** asked for the product-projected twin, which E2b adds, as the clean single-factor answer to Bowles' question.

## Q2. Anything only to look impressive?
- **Agent:** the weakest items are E4's trainable kernel and the amplitude level. Both answer a pre-registered hypothesis, but neither changes the main story. That is why they sit low on the cut list.
  - **E6** stays because the reviewer asked for an unsupervised experiment and it costs about 2 minutes.
  - **The VQC row** is there for TR-V1, not for insight.
- **Outside reviewer (Step 2 round 2):** "an untuned VQC against tuned classical models is the same tuned-vs-untuned comparison we rejected". Hence the label and no significance claim.
- **Bowles et al. 2024:** QNN-type models generally trailed kernel methods, so the VQC row is not expected to add insight.

## Q3. Cut-list order
- **Agent:** the order is right, but cutting the VQC row first is **not** the agent's call: it drops a MUST. Recommendation:
  - approve it as item 3 (it frees about 15 minutes, the largest single saving);
  - or move it below E6 if you want TR-V1 protected.
- **Prior report:** cut the VQC from the start.
- **Outside reviewer (Step 0):** keep the VQC because it is a MUST.

## Q4. N = 1000
- **Agent:** keep it. Confidence: moderate.
  - **What it buys:** a ±0.013 CI half-width, which is enough to show equivalence at ±0.02 if the true gap is under about 0.007. The dev set suggested a gap of +0.001.
  - **Larger N:** doubling to 2000 would take E1's kernel part from about 4 to about 15 minutes and push E2 and E3 past the 60-minute cap, so cuts would be needed.
- **Outside reviewer (Step 2):** gave the Hanley–McNeil SE of about 0.025 per fold at about 200 test rows. That is consistent with this choice.

## Q5. Protocol risks
- **Agent:** three to watch.
  - **Quantile transform:** it was chosen on the dev set and helps both models equally (+0.010 and +0.011). It changes the Phase B setup and is recorded as a deviation.
  - **Positive class:** labels are hadron = 1. The first draft read the low-FPR metrics with hadron as positive, which measures the wrong error. Corrected: the low-FPR metrics treat gamma as positive, so FPR is the fraction of hadrons accepted as gammas, the error UCI says matters. ROC-AUC is unaffected.
  - **Non-PSD clipping:** reported with the minimum eigenvalue before clipping.
    - The outside reviewer predicts negative eigenvalues at 100 and 1000 shots (H4, Step 2).
- **Prior report:** used the same Nadeau–Bengio plus TOST statistics on Pima; its ±0.02 margin came from that session.
