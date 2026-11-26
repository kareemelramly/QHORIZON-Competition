Version: 1

### Goal
Build the shared evaluation harness and the classical baselines, so fairness is enforced by code.
### Scope and deliverables
1. data.py, preprocess.py: sklearn Pipeline implementing the preprocessing in EXPERIMENT_PLAN.md, ending with rescaling to [0, π], refit inside each fold.
2. evaluate.py: `run_experiment(model_factory, config)` running stratified 5-fold × 3 seeds, inner-fold search with fixed budget, all planned metrics, appending rows (config, seed, fold, timings) to results/<experiment>.csv.
3. classical.py: SVC(RBF), LogisticRegression, KNN (Durchmusterung's baseline set) on the same k reduced features; SVC(RBF) on all original features labelled `classical_ceiling`; SVC(poly, degree 2, coef0 0) on L2-normalised k features labelled `classical_twin_amplitude` (only if the amplitude level is in the plan).
4. tests/: leakage (preprocessor fit only on train indices), split identity across models, determinism (two runs equal), shuffled labels (balanced accuracy at chance ± 0.1). The leakage test must fail on a deliberately wrong pipeline that refits the scaler on test data (the starter notebook 09 pattern), proving the test can detect it.
### Acceptance criteria
- All tests pass; classical table printed for the planned k and the ceiling.
### Verification
- Compare classical numbers with the Step 1 probe; explain any large difference before proceeding.
### Review questions
1. Do the leakage and shuffled-label results convince you?
2. Do the baseline numbers look sensible?
3. Pick one test: can you explain what it proves to a judge?
