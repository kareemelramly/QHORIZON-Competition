# Step 4 positions (answers to step_04_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** `reviews/step_00` to `step_03_outside_review.md`.

## Q1. Leakage and shuffled labels
- **Agent:** convinced for the preprocessing path.
  - **What the leakage test shows:** it would catch the notebook-09 mistake, because it fails on purpose for that pipeline.
  - **Hyperparameter search:** it runs inside `model.fit` on outer-training rows only (GridSearchCV with its own inner splits). Inner folds reuse the outer-train preprocessing. That touches no test rows and applies to every model; it was disclosed in Phase B.
  - **Duplicates:** removed from the pool and tested.
  - **Not yet tested:** the quantum Gram path (test-vs-train kernel built only from training states) and the γ₀ rule of the projected kernel, which must use training rows only. Both belong to Step 5's tests.
- **Prior report:** used the same rule (fit on training folds only) and a hash-checked loader.

## Q2. Baseline numbers
- **Agent:** sensible.
  - **RBF over LogReg (+0.033):** consistent with MAGIC being nonlinear. UCI describes elongated shower images, and the Phase B ordering (RBF > KNN > LogReg) held there too.
  - **KNN's specificity (0.39):** a threshold effect at the default 0.5 cut on 65/35 data. Its AUC is fine, and this is why ROC-AUC is primary.
  - **Sample spread:** about ±0.006 across pool samples, so the headline must use paired differences.
- **Outside reviewer (Step 1):** expected the gap between the tuned quantum and classical kernels to close. These baselines give the target that heis-proj must match: 0.908.

## Q3. One test a judge would understand
- **Agent's pick:** the leakage test.
  - **In one sentence:** "we fit the scaling only on training rows, and we proved the test catches the opposite by running it on a deliberately broken pipeline that fits on test rows, which it flags".
  - **Why this one:** it answers the most common judge question about fairness.

## Q4. Grid-edge rule
- **Outside reviewer (Gate A):** "log whether the selected configuration lands on a grid edge … a fair-comparison issue for whichever model it affects".
- **Agent:** fair as applied. Confidence: high.
  - **Direction:** the change strengthened the classical baseline, so if anything it makes a quantum tie harder.
  - **Symmetry:** the same rule now binds every quantum model in E1 to E4.
  - **Residual concern:** it was triggered after seeing experiment folds, so it is disclosed.

## Q5. Sample gap
- **Agent:** no change needed. Confidence: moderate.
  - **Why the quantum choice still holds:** choosing models on a harder sample does not favour any model. All dev candidates were compared on the same harder rows, with paired differences.
  - **What it does change:** the numbers listed as "seen" in PREDICTIONS.md cannot be read as expected E1 values. A note now says so.
