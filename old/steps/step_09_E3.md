Version: 6
Changed in Step 9: width-scaled grids (Step 8 review), shots arms tuned under noise, edge-rule shifts per width, Fisher-metric control and VQC loss check as side runs
Changed in Step 1: MAGIC has 10 native features, so the sweep reaches 10; reduction method for n < 10 fixed in Step 3
Changed in Step 2: E3 runs on ZZ-fid (concentration mechanism) and heis-proj (headline); feature order by univariate AUC inside each fold
Changed in Step 2: projected vs fidelity concentration compared at the same finite shot budget as well as exactly (exact comparison favours projected by construction); cite Thanasilp et al. 2024
Changed in Step 3: Gate A: factorial reported with interactions; width claim from concentration metrics; heis-proj at n ≥ 4 (2-qubit ring degenerate)

### Goal
Show how performance, kernel behaviour and cost change with qubit count, giving a mechanism for the results.
### Scope and deliverables
- n_qubits = reduced features ∈ {2, 4, 6, 8, 10} (MAGIC: 10 is native width, no reduction; n < 10 uses the reduction fixed in EXPERIMENT_PLAN.md); all else fixed; classical models on the same k at each level.
- Design: width × scale × kernel type × shots factorial, reported as main effects and interactions; the width claim rests on concentration metrics, AUC only against RBF on the same n features.
- Models: ZZ fidelity (default s = 1 and tuned s) and the headline heis-proj (tuned t; n ∈ {4, 6, 8, 10}, since a 2-qubit ring is degenerate), plus RBF on the same n features. Features for n < 10: top-n by univariate |AUC − 0.5| inside each outer-training fold (pre-registered).
- Kernel concentration: off-diagonal kernel mean and variance vs n_qubits (figure), linked to generalisation; projected vs fidelity concentration compared both exactly and at the same finite shots per circuit (e.g. 1000), since exact simulation lets γ rescale shrinking Pauli features away; do not claim projected kernels avoid concentration (Thanasilp et al. 2024, Nat. Commun. 15:5200, show both can concentrate).
- Shot cost of concentration: from the measured off-diagonal mean K̄ at each n_qubits, the shots per entry needed for 10% relative standard error, (1−K̄)/(0.01·K̄) (Born-rule binomial variance, starter notebook 02). One line in the figure caption; feeds E4 part 2.
- Runtime-scaling figure: kernel time vs training-set size and vs qubits (Durchmusterung), CPU stated.
### Acceptance criteria
- One-sentence takeaway per figure in DECISIONS.md.
### Review questions
1. Does the concentration trend match the accuracy trend?
2. If not, is the mismatch reported plainly?
