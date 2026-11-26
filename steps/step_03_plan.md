Version: 2
Changed in Step 0: plan includes E6 clustering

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
