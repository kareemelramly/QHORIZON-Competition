Version: 2
Changed in Step 0: state that qml.specs depth is logical (no hardware transpilation), so a lower bound

### Goal
Test whether entanglement and encoding drive performance (Bowles et al. found removing entanglement often did not hurt).
### Scope and deliverables
- Kernel and VQC: entanglement none / linear / ring; encoding angle vs ZZ (kernel also: amplitude, with `classical_twin_amplitude` on the same folds; expected to match it, which is the point: a quantum kernel that is classically closed-form); reps 1 to 3; one factor at a time per plan.
- Paired circuit printouts proving only the tested factor differs.
- Circuit cost per configuration (qubits, depth, two-qubit gates from `circuit_cost()`) next to its accuracy, so "does extra entanglement buy accuracy?" is answered against its gate cost. State that qml.specs counts are logical, untranspiled values: lower bounds on hardware cost.
- Figure with error bars; 3 to 4 sentence interpretation in DECISIONS.md (findings draft).
### Acceptance criteria
- Compared against PREDICTIONS.md; if entanglement does not matter, stated plainly with a proposed reason.
### Review questions
1. Does the interpretation explain why, or only restate numbers?
2. Your own explanation of the result?
