Version: 3
Changed in Step 3: MAGIC pipeline (quantile → MinMax [0,π]); pool and 1000-row sample; class-sorted file: random subsampling and shuffle tests; no classical_ceiling at native width; seeds 2026-2028, inner 5151
Changed in Step 3: Gate A: gamma = 1 recoded at load; positive-class unit test; 65/35 class-ratio test for every subsample and training batch

### Goal
Build the shared evaluation harness and the classical baselines, so fairness is enforced by code.
### Scope and deliverables
1. data.py, preprocess.py: SHA-checked MAGIC loader; experiment pool (minus screened rows and their duplicates, de-duplicated: 17,906 rows) and the seed-2026 stratified 1000-row sample saved to results/exp_sample_indices.csv; Pipeline median impute → QuantileTransformer(uniform, 500) → MinMax [0, π] → clip, refit inside each fold. The raw file is sorted by class, so every subsample is random and stratified.
2. evaluate.py: `run_experiment(model_factory, config)` running stratified 5-fold × 3 seeds, inner-fold search with fixed budget, all planned metrics, appending rows (config, seed, fold, timings) to results/<experiment>.csv.
3. classical.py: SVC(RBF) (headline), LogisticRegression and KNN (reference rows) on the same 10 features, grids per EXPERIMENT_PLAN.md; no classical_ceiling (no reduction, so the head-to-head features are the full features); SVC(poly, degree 2, coef0 0) on L2-normalised features labelled `classical_twin_amplitude` for E2c.
4. tests/: labels recoded at load to gamma = 1 (positive) and hadron = 0, with a test that AUC(gamma positive) equals AUC from the original labels with negated scores; experiment sample disjoint from the dev set and from duplicates of it; class ratio of every random subsample and every VQC training batch near the pool's 65/35 (catches class-ordered slicing); leakage (preprocessor fit only on train indices), split identity across models, determinism (two runs equal), shuffled labels (balanced accuracy at chance ± 0.1). The leakage test must fail on a deliberately wrong pipeline that refits the scaler on test data (the starter notebook 09 pattern), proving the test can detect it.
### Acceptance criteria
- All tests pass; classical table printed for the planned k and the ceiling.
### Verification
- Compare classical numbers with the Step 1 probe; explain any large difference before proceeding.
### Review questions
1. Do the leakage and shuffled-label results convince you?
2. Do the baseline numbers look sensible?
3. Pick one test: can you explain what it proves to a judge?
