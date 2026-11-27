Version: 7
Changed in Step 8: Step 7 review diagnostic (t sweep, linear control) and post-hoc D8; edge-rule shifts for angle-fid, prod-proj, zz-ring; heis-fid fixed-t sweep; VQC none on seed 2026
Changed in Step 0: state that qml.specs depth is logical (no hardware transpilation), so a lower bound
Changed in Step 2: factors are encoding {angle, ZZ, Heisenberg} and kernel {fidelity, projected}; ZZ data-dependent-pair diagnostics; angle-RBF Gram correlation
Changed in Step 2: product-projected twin control (Bowles' open question); repeat zz-fixedpair on the experiment pool before using 'present but unused'
Changed in Step 3: Gate A: reference arm per sub-experiment; amplitude moved to a test; E2f re-measured under the quantile pipeline
Changed in Step 5: E2g sensitivity (rotation seeds, column permutation), pre-registered; geometric difference per arm

### Goal
Test whether entanglement and encoding drive performance (Bowles et al. found removing entanglement often did not hurt).
### Scope and deliverables
- Kernel: sub-experiments E2a to E2f exactly as in EXPERIMENT_PLAN.md §2, each against its named reference arm, all at 10 qubits on 10 features; amplitude only as the TR-T8 test against its polynomial twin; E2f re-measures the default-scale result under the quantile pipeline (the Phase B −0.107 is min-max and is not reported as an E2 result); ZZ diagnostics zz-noquad and zz-fixedpair (dev set showed Gram correlations 0.99999 and 0.815); product-projected twin: RY(xᵢ) per qubit, the same 30 Pauli features (sin xᵢ, 0, cos xᵢ), the same RBF step and budget, so heis-proj vs twin isolates the Heisenberg dynamics; zz-fixedpair repeated on the experiment pool, and the wording 'entangling term present but unused' is used only if it holds there; E2g sensitivity per EXPERIMENT_PLAN.md (headline unchanged whatever it shows); Huang geometric difference per arm; Gram geometry d(G|G_RBF) and the angle-vs-RBF Gram correlation at matched γ (H2(f)). VQC (if kept): entanglement none / linear / ring; encoding angle vs ZZ (kernel also: amplitude, with `classical_twin_amplitude` on the same folds; expected to match it, which is the point: a quantum kernel that is classically closed-form); reps 1 to 3; one factor at a time per plan.
- Paired circuit printouts proving only the tested factor differs.
- Circuit cost per configuration (qubits, depth, two-qubit gates from `circuit_cost()`) next to its accuracy, so "does extra entanglement buy accuracy?" is answered against its gate cost. State that qml.specs counts are logical, untranspiled values: lower bounds on hardware cost.
- Figure with error bars; 3 to 4 sentence interpretation in DECISIONS.md (findings draft).
### Acceptance criteria
- Compared against PREDICTIONS.md; if entanglement does not matter, stated plainly with a proposed reason.
### Review questions
1. Does the interpretation explain why, or only restate numbers?
2. Your own explanation of the result?
