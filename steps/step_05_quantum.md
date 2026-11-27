Version: 5
Changed in Step 0: VQC readout is a trainable linear combination of all <Z_i> plus bias (reviewer FIX: <Z0> alone ignores features under no or shallow entanglement); test added
Changed in Step 1: VQC loss diverged in the Phase B timing run (lr 0.05, random init): tune lr and init, test loss decreases at 10 qubits
Changed in Step 2: add Heisenberg (Trotter, ring, 10 qubits) encoding and projected (density) kernel; headline model is heis-proj
Changed in Step 2: 11-qubit guard covers heis-proj; VQC readout fix confirmed in scope

### Goal
Build a reusable, tested quantum module (QHack 2021 winners' pattern: a general module, not one-off cells).
### Scope and deliverables
1. quantum_kernels.py: fidelity kernel computed by the statevector route (Section 10.2) with a `route="compute_uncompute"` reference option; feature map options: encoding {angle, ZZ, amplitude}, reps {1,2,3}, n_qubits ≤ 10 (asserted), entanglement {none, linear, ring}; encoding also {heisenberg}: fixed random Rot per qubit (seed 2026), then L Trotter layers of exp(-i (t/L) x_j (XX+YY+ZZ)) on ring pairs (j, j+1 mod n) (Bowles et al. 2024, App. C10, adapted from d+1 to d qubits); kernel type {fidelity, projected}: projected = exp(-γ Σ_k Σ_P (tr[Pρ_k(x)] − tr[Pρ_k(x′)])²) from 1-RDM Pauli expectations, γ = 1/(Var(ϕ)·dim ϕ) on training rows (Huang et al. 2021); the headline model is heisenberg + projected (Step 2 dev selection); optional trainable parameters (E4); optional finite shots (binomial model, Section 6); optional global depolarizing visibility v (closed form v²K + (1−v²)/2ⁿ). Test-vs-train kernel uses the same cached training states. sklearn-compatible estimator wrapping SVC(kernel="precomputed"). A `circuit_cost()` helper returns qubits, depth, total gates and two-qubit gates from `qml.specs`.
2. vqc.py: angle encoding + L trainable layers (entanglement options incl. none), readout = trainable weighted sum Σᵢ wᵢ⟨Zᵢ⟩ + b over all qubits, same for every entanglement option (or one-vs-rest if multiclass). Reason: with ⟨Z0⟩ alone, entanglement "none" makes the output depend only on feature 0, and shallow linear entanglement only on features inside qubit 0's light cone (checked in Step 0 round 2), Adam, cross-entropy, fixed epochs; `lightning.qubit` with `diff_method="adjoint"`; sklearn-compatible; records loss curve and gradient norms; parameters initialised from the run seed.
3. Circuit diagrams exported to figures/ (`qml.draw_mpl`).
4. tests/: kernel symmetric, PSD (min eigenvalue ≥ −1e-8), diagonal ≈ 1; one 1- or 2-qubit kernel value matched to a hand-derived formula; statevector and compute-uncompute routes agree to 1e-10 on a 10×10 block; amplitude kernel equals squared cosine similarity; Pauli features of a product RY state equal (sin x, 0, cos x); projected Gram symmetric PSD with unit diagonal; depolarizing closed form matches the explicit density-matrix calculation on 2 qubits; shot model mean within 3 standard errors of K; entanglement "none" has zero two-qubit gates; constructing 11 qubits raises, for every encoding including heisenberg (Bowles' d+1 layout would need 11); VQC loss decreases on a toy set and on 200 MAGIC training rows at 10 qubits (the Phase B timing run diverged from 0.664 to 2.899 at lr 0.05, random init); with entanglement "none", changing any single feature changes the VQC output (no ignored features).
### Constraints
- Cite PennyLane docs/tutorials used. Log each design choice (encoding, ansatz, optimizer, learning rate) with a reason in DECISIONS.md.
### Acceptance criteria
- All tests pass; report time for a 200-sample × 4-qubit kernel.
### Review questions
1. Are the design reasons in DECISIONS.md strong enough to defend to a judge?
2. Can you follow the hand-derived kernel test?
3. Anything in the circuit choices you would change?
