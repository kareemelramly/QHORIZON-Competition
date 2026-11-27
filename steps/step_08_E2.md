Version: 3
Changed in Step 0: state that qml.specs depth is logical (no hardware transpilation), so a lower bound
Changed in Step 2: factors are encoding {angle, ZZ, Heisenberg} and kernel {fidelity, projected}; ZZ data-dependent-pair diagnostics; angle-RBF Gram correlation

### Goal
Test whether entanglement and encoding drive performance (Bowles et al. found removing entanglement often did not hurt).
### Scope and deliverables
- Kernel: encoding {angle (no entanglement), ZZ, Heisenberg} × kernel type {fidelity, projected}, one factor at a time from the headline heis-proj; ZZ diagnostics zz-noquad and zz-fixedpair (dev set showed Gram correlations 0.99999 and 0.815); Gram geometry d(G|G_RBF) and the angle-vs-RBF Gram correlation at matched γ (H2(f)). VQC (if kept): entanglement none / linear / ring; encoding angle vs ZZ (kernel also: amplitude, with `classical_twin_amplitude` on the same folds; expected to match it, which is the point: a quantum kernel that is classically closed-form); reps 1 to 3; one factor at a time per plan.
- Paired circuit printouts proving only the tested factor differs.
- Circuit cost per configuration (qubits, depth, two-qubit gates from `circuit_cost()`) next to its accuracy, so "does extra entanglement buy accuracy?" is answered against its gate cost. State that qml.specs counts are logical, untranspiled values: lower bounds on hardware cost.
- Figure with error bars; 3 to 4 sentence interpretation in DECISIONS.md (findings draft).
### Acceptance criteria
- Compared against PREDICTIONS.md; if entanglement does not matter, stated plainly with a proposed reason.
### Review questions
1. Does the interpretation explain why, or only restate numbers?
2. Your own explanation of the result?
