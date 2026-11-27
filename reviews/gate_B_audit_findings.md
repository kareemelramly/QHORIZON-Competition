Verdict: Gate B passes. I found no blocker and no data leakage into outer test folds. There are 3 SHOULD-FIX items and 7 MINOR. I ran everything on a copy in my workspace, because the shell on your computer wouldn't start (it needs about 17 GB of free disk). Nothing in your folder was changed.

1. Reproduction

I followed the README's own steps on Python 3.11 with the pinned versions, then ran the README's nbconvert command.

Smoke notebook: it ran in 82 s (the README says 83 s). All 25 rows in smoke_folds.csv and all 5,000 test scores in smoke_scores.csv match the committed files exactly, apart from timings. The VQC loss traces match too. The only difference in smoke_env.json is the Python patch version (3.11.15 committed, 3.11.18 here).
Tests: all 45 pass in 2 min 07 s.
E1 classical results: I reran them with recompute switched on. RBF, logistic regression and KNN match the committed e1_folds.csv exactly once saved and reloaded as CSV the same way: AUC, pAUC, balanced accuracy, chosen settings and split hashes.
Experiment sample: regenerating it from seed 2026 gives exactly the saved exp_sample_indices.csv. It shares no rows with the 1,000-row development set, contains no duplicates of development rows, and lies inside the 17,906-row pool.
2. Leakage

The only code that fits anything (fit_fold in evaluate.py) fits preprocessing and the model on outer-training rows only. I checked this beyond the existing tests: I replaced the outer-test rows with random features and shuffled labels, and heis-proj with shots, zz-fid with shots and the VQC all came out identical. Those three paths were not tested before. No PCA or feature selection exists yet. E3's top-n feature ranking isn't built, so it needs this same audit at Gate D.

3. Fairness
Splits: identical for every model. E1 has a single split signature, and the smoke run's seed-2026 split hashes equal E1's.
Features: every model gets the same preprocessing.
Search budget: 25 settings per model, except the VQC (SHOULD-FIX 2 below).
4. Problems

SHOULD-FIX

qhorizon/evaluate.py:105-108. When cached results exist for a model name, run_experiment returns them without checking seeds, pre_factory, the grid or the code version. For example, run_experiment(..., seeds=(2026,)) returns all 15 cached rows. After a grid change like the one at classical.py:128, a rerun without --recompute would silently report the old numbers. scripts/step04_classical.py:107 uses the cache by default.
qhorizon/vqc.py:26 and EXPERIMENT_PLAN.md:39. The VQC uses 1 fixed setting while every other model gets 25. The plan calls it a reference model, but no quantum vs classical claim that includes the VQC is budget-matched. The report has to say so wherever the VQC is compared.
Inner-CV contamination (not outer test). Preprocessing is fitted on all outer-training rows before the inner CV (evaluate.py:92-94). That affects every model equally. Two parts affect quantum models only:
the projected-kernel γ₀ comes from all outer-training rows, including each inner validation fold (quantum_kernels.py:222, used at :236);
with shots, clip_psd runs on the whole outer-training Gram matrix before the inner split (:235).
The effect is probably very small, and outer AUC is not affected. However, the "training rows only" claim is true only at the outer level, so the report should say that.

MINOR
4. scripts/step03_skew_test.py:38-50. The quantile preprocessing was chosen on the development set using only RBF and heis-proj, then applied to all models (zz, angle, VQC). This is not leakage, but the choice was tuned for two models.
5. qhorizon/classical.py:128. The edge rule moved the RBF grid after it was run on the experiment sample. The rule only looks at inner-CV choices, so this is legitimate. The quantum models must get the same rule once they run E1, and the logs should show it.
6. qhorizon/classical.py:130. KNN picks k between 43 and 49 in 7 of 15 folds but hits the top edge in only 2, so the rule doesn't trigger. The grid looks too narrow at the top.
7. EXPERIMENT_PLAN.md:9. It says "positive (hadron) rate 0.3475", but line 45 makes gamma the positive class. The measured gamma rate in the pool is 0.6525.
8. EXPERIMENT_PLAN.md:39 and vqc.py:58. The "random stratified 800-row subsample" does nothing, because outer-training sets have exactly 800 rows.
9. quantum_kernels.py:217 and :256. The shot-noise seeds are fixed (shot_seed, shot_seed+1) for every fold and every scale. Noise therefore lines up by row position across folds, which can make the fold results correlated.
10. Notebook cells 2 and 4. Rerunning the notebook overwrites the committed results/smoke_*.csv and figures/smoke_vqc_loss.png, and nothing compares the new numbers with the committed ones. Smaller issue: 20 of the 29 pytest warnings are n_quantiles warnings in the tests (500 quantiles requested for 60 to 240 rows). They are harmless but drown out real warnings.

Confidence: high on items 1, 2 and the reproduction results, which I checked by running them. Item 3's effect size is my judgement; I didn't measure it.