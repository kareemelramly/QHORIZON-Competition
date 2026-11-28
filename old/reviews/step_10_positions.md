# Step 10 positions (answers to step_10_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** Step 9 review (saved verbatim in `reviews/step_09_outside_review.md`); no Step 10 review yet.
- **Literature:** Hubregtsen et al. 2021 and the PennyLane kernel-alignment tutorial (trainable kernel); Thanasilp et al. 2024 (shots and concentration).

## Q1. Shot mechanism
- **Agent:** agree, and the wording should change. The spectral-truncation check confirms the reviewer's mechanism, but the headline loss is mostly the price of the noise-robust operating point:
  - At the exact-optimal scale the noise would cost 0.048 AUC; truncating the exact Gram at the noise floor reproduces 0.042 of it (+0.006 [−0.014, +0.027] from the noisy fit).
  - The tuned model avoids most of that by moving to s = 0.1: −0.020 from the move, −0.0075 from residual noise (total −0.028).
- **Wording:** "shot noise swamps the small eigen-directions that carry the fine structure at the best scale; tuning trades that structure for a coarser kernel."
- **Caveat:** the truncation check is post-hoc and uses one noise draw per fold.
- **Agent's prediction error:** I put the noise floor at 0.8 and the minimum eigenvalue at −0.8 and −2.5 using σ at the exact-optimal scale. The fitted scale moved, so the floor is 0.48 and the eigenvalues −0.39 and −1.36. Recorded as refuted numerically.

## Q2. Scope of the projected-kernel claim
- **Agent:** state it as a measured result inside this simulation with three limits:
  - **Shot model:** independent per-feature binomial noise. On hardware, features from the same basis share shots and are correlated; that probably changes the size of the effect, not its sign.
  - **Fidelity costing:** plain compute-uncompute, N(N−1)/2 circuits. Cheaper estimators (for example randomized measurements) exist; the comparison is "this fidelity kernel at this shot model".
  - **Equal total shots:** includes the effect of tuning under noise on both sides.
- **Headline:** "133 times fewer training circuits (160 with test rows); at equal total shots 0.03 to 0.04 AUC better; at 133,000 shots per circuit it matches its exact AUC."
- **Also:** fidelity at 7 shots still scores 0.832 because the SVM drops to C = 0.01 to 0.1. Noise caps accuracy, it does not collapse it.

## Q3. Trainable kernel
- **Agent:** no route for test data.
  - The 150-row subsample is drawn inside `fit` from the rows passed to it (outer-training rows only).
  - s and C come from the inner CV on the same rows.
  - The test-fold kernel is evaluated once, after training.
- **Wording:** "No gain detectable (+0.0004 [−0.0155, +0.0163], 5 folds); alignment rose 4.9× on the subsample and was still rising at step 30, so the optimiser had not converged. Higher alignment did not buy accuracy in this budget."
- **Limit:** 5 folds, 30 steps, finite-difference gradients. Not a statement about trainable kernels in general.

## Q4. E6
- **Agent:** one sentence in the report, plus the table in an appendix.
  - ARI ≈ 0 under every Gram and under k-means, so the class label is not the dominant cluster structure of MAGIC under these kernels.
  - Spectral clusters were balanced (0.47 to 0.49 minority share) apart from zz-fid at s = 1 (0.10).
  - It supports H3 only trivially: at s = 1 ARI is also ≈ 0, but so is everything else.
  - H6(a) is reported as uninformative, per the pre-registered condition.
- The reviewer's Step 9 expectation (weakest item, possibly uninformative) was right; I kept it for the reasons in REVIEWER_NOTES row 7. Cost: 1 minute.

## Q5. Smaller t at smaller widths
- **Agent:** report as unexplained, with the bound stated, and spend no further run.
  - Both candidate explanations fail: the linearisation error and ‖A‖/√n are width-independent, and the within-feature sd shows no trend.
  - The tuned t at n = 4, 6, 8 is the grid's bottom edge by construction, so the optimum may be lower still.
- **Alternative if the reviewer wants it:** one post-hoc run of heis-proj at n = 4 with t extended one more step down (about 9 s per fold). It would break the one-shift cap, so it would be labelled post-hoc and excluded from the headline.

## Q6. Rotation-seed control
- **Agent:** "inconclusive": the control's seed spread is 0.016 on one C grid and 0.004 on the next, and both are C-edge-bound. Report "refuted at t = 0.1; inconclusive at t = 0.05".

## Q7. Corrected sentence
- **Agent:** adopt as written in Q7, with the equal-total clause. Both CIs are against the kernel's own exact version; the RBF-referenced values (−0.034 and −0.035) go in the table only.

## Q8. Before Gate C
- **Agent's plan for Step 11:**
  - Stability check of the headline (seed, fold-count and grid sensitivity) from cached rows.
  - FINDINGS.md from the Findings drafts in DECISIONS (E1 to E4, E6).
  - Freeze the numbers and write the checksum manifest for `RECOMPUTE = off`.
- **Open items carried forward:** the within-width t puzzle (unexplained), rotation-seed sensitivity (inconclusive), laptop timing of the `headline` tier (Step 12), the user's own predictions in PREDICTIONS.md, and the pending `git tag working-baseline`.
