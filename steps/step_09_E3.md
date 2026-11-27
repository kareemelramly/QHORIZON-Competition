Version: 2
Changed in Step 1: MAGIC has 10 native features, so the sweep reaches 10; reduction method for n < 10 fixed in Step 3

### Goal
Show how performance, kernel behaviour and cost change with qubit count, giving a mechanism for the results.
### Scope and deliverables
- n_qubits = reduced features ∈ {2, 4, 6, 8, 10} (MAGIC: 10 is native width, no reduction; n < 10 uses the reduction fixed in EXPERIMENT_PLAN.md); all else fixed; classical models on the same k at each level.
- Kernel concentration: off-diagonal kernel mean and variance vs n_qubits (figure), linked to generalisation.
- Shot cost of concentration: from the measured off-diagonal mean K̄ at each n_qubits, the shots per entry needed for 10% relative standard error, (1−K̄)/(0.01·K̄) (Born-rule binomial variance, starter notebook 02). One line in the figure caption; feeds E4 part 2.
- Runtime-scaling figure: kernel time vs training-set size and vs qubits (Durchmusterung), CPU stated.
### Acceptance criteria
- One-sentence takeaway per figure in DECISIONS.md.
### Review questions
1. Does the concentration trend match the accuracy trend?
2. If not, is the mismatch reported plainly?
