Version: 4
Changed in Step 0: solo Q&A checklist of derivations, not recognition
Changed in Step 2: Q&A: 'Is the projected kernel just an RBF?' and 'Why not more than 10 qubits?'
Changed in Step 2: plain-language line for the Heisenberg gate

### Goal
Slides and a spoken script that fit 5 minutes (presenting within time was rewarded in QHack judging).
### Scope and deliverables
- 6 to 7 slides: why this dataset; how the quantum model works in plain terms (circuit figure); fair-comparison setup; key numbers for both models; the "why" slide (ablation / concentration); honest conclusion; credits.
- Script ≈ 650 words with per-slide timing and speaker per slide.
- 12 likely judge questions with short accurate answers (fairness, leakage, encoding choice, dataset choice, why quantum lost/won, more qubits, AI use). Must include: "Is computing the kernel from statevectors cheating?" (Section 6: it is the exact infinite-shot value of the same ≤10-qubit circuit; shots tested in E4); "Why not use the starter material's Qiskit code or HHL/QBoost?" (Section 10.1, 10.5).
- Plain-language line for 'how the quantum model works': XX+YY+ZZ = 2·SWAP − I, so each data gate is, up to a global phase, cos(2θ)·I − i·sin(2θ)·SWAP with θ = (t/L)·xⱼ: each feature sets how much two neighbouring qubits swap their states (identity verified numerically, Step 2).
- Must-have answers: 'Is the projected kernel just an RBF kernel?' (yes: an RBF on 30 quantum-measured features; the quantum part is the feature map; Bowles et al. 2024 found the same resemblance); 'Why not 11 qubits as in Bowles?' (competition limit 10; ring coupling keeps all 10 features).
- Derivation checklist the presenter can do from scratch without notes: why a fidelity kernel is PSD (Σcᵢ*cⱼ⟨φᵢ|φⱼ⟩ = ‖Σcⱼφⱼ‖² ≥ 0); the angle-encoding product kernel in closed form (cos² of the angle difference, with the convention used) and why it is classically cheap; compute-uncompute (n qubits) vs swap test (2n+1); what kernel concentration looks like in a Gram matrix; why the comparison is fair.
- Question drill: each member answers at least 3 of the 12 aloud; record who covers which.
### Acceptance criteria
- Script ≤ 4:45 at ~140 words per minute.
### Review questions
1. Did the timed rehearsal fit?
2. Which judge questions could your team not answer?
