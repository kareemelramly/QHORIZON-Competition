Version: 4
Changed in Step 0: plan includes E6 clustering
Changed in Step 1: MAGIC constraints from Phase B: disjoint E1 rows, seeds, no PCA, widened scale grids, VQC epoch cost
Changed in Step 2: experiment pool, skew transform decision, feature order statement, primary comparison fixed

### Goal
Write EXPERIMENT_PLAN.md, the full design of every experiment, frozen before building (Gate A).
### Scope and deliverables
For each experiment E1 to E4, E6 clustering (Step 10 part 4) (and E5 learning curve, optional):
- hypothesis tested; the single factor varied and its levels; everything held fixed
- models; metrics: accuracy, balanced accuracy, F1, ROC-AUC, sensitivity, specificity (or macro equivalents if multiclass), train time, parameter count
- splits: stratified 5-fold × 3 seeds, identical for all models
- hyperparameter search: equal budget per model family, inside training folds (Bowles et al.)
- runtime estimate from a measured micro-benchmark (one kernel matrix by the statevector route, one by compute-uncompute on a small block for cross-check, one VQC epoch on `lightning.qubit` with adjoint differentiation)
- the figure it produces and the report sentence it supports
Step 1 constraints (MAGIC): E1 to E6 use rows disjoint from results/step01_phaseB_subsample_magic.csv; seeds not in {777, 778, 779}; 10 features = 10 qubits, no PCA at full width; scale grids must extend past the Phase B edges (angle selected s = 1.0, the top, in 13/15 folds; give s up to 2; ZZ down to 0.003); size N from a measured benchmark (Phase B: 7 s per outer fold for both quantum maps at N = 1000); the VQC costs 12 s per epoch at 10 qubits on 800 rows, so its epochs and folds must be budgeted explicitly; the E3 reduction method for fewer than 10 qubits (PCA to n or feature subsets) is decided here.
Step 2 constraints: experiment pool = MAGIC rows minus the 1000 screened rows, minus pool rows that duplicate screened rows, then deduplicated; decide (and justify) whether a monotone transform precedes MinMax for the skewed features (FWidth 3.37, FLength 2.01), identical for all models; state the feature order the linear ZZ chain uses; the primary comparison and margin are fixed in PREDICTIONS.md and are not changed here.
Also: the preprocessing pipeline for this dataset (encoding of categoricals, scaling, reduction method and k, rescaling to [0, π]; for the amplitude-encoding level, L2 normalisation of the k reduced features instead of [0, π] rescaling, with zero-vector handling stated); a rubric map (criterion and presentation sub-criterion → experiment/deliverable, and Bronze/Silver/Gold → step that delivers it); confirmation of the cut list. E2 note: for the amplitude level, the factor varied is the encoding at fixed k features; qubit count changes as a consequence (⌈log₂ k⌉) and is reported, not hidden.
### Constraints
- Total compute ≤ 60 min; heavy runs cache to results/*.csv with a RECOMPUTE flag; ≤10 qubits everywhere.
### Acceptance criteria
- Each experiment varies exactly one factor; runtime estimates are measured and fit the budget.
### Verification
- Show the micro-benchmark output.
### Review questions
1. Does every experiment vary exactly one factor?
2. Is anything included only to look impressive?
3. Is the cut-list order right for your team?
Gate A: after PASS, EXPERIMENT_PLAN.md changes only through the Impact Check.
