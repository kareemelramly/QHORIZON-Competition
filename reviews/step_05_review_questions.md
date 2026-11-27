# Step 5 review questions (quantum module)

Questions only. Answers are in `step_05_positions.md`.

## Context you need
- **Project:** MAGIC Gamma Telescope (gamma-ray vs cosmic-ray showers, 10 features = 10 qubits, the competition limit). Headline: tuned RBF SVM (0.908 AUC on the experiment rows) vs a 10-qubit quantum kernel. Reference rows include a variational quantum classifier (VQC) at fixed settings.
- **Step 5 built the quantum code and its tests.**
- **Encodings** (features rescaled to [0, π]; s or t is a tuned input scale):

  | Encoding | What it does |
  |---|---|
  | angle | RY(s·x) on each qubit; no entanglement |
  | ZZ (Havlíček et al. 2019) | Hadamard, phase 2s·x, then neighbour couplings with angle 2(π − s·xᵢ)(π − s·xⱼ), twice. Options: linear chain, ring, or none; plus two diagnostic variants of the coupling (without its quadratic term; constant) |
  | amplitude | 10 features normalised into 16 amplitudes on 4 qubits |
  | **Heisenberg (headline)** | fixed random single-qubit rotations, then 3 layers of exp(−i(t/3)·xⱼ·(XX+YY+ZZ)) on a ring of neighbours. Each feature sets how much two neighbouring qubits swap states. Adapted from Bowles et al. 2024, who use 11 qubits; a ring keeps it at 10 |
  | trainable ZZ (for E4) | ZZ plus a learnable rotation layer |

- **Kernels:**
  - **Fidelity:** overlap of full 10-qubit states, |⟨ψ(x)|ψ(x′)⟩|². One circuit per pair of samples.
  - **Projected (headline):** measure X, Y, Z on each qubit (30 numbers per sample), then an RBF on those numbers, with γ set by a fixed rule from training rows. One circuit per sample per measurement basis.
- **Noise options:**
  - **Shots:** fidelity entries are sampled from a binomial; noisy training Grams are clipped to valid (PSD) and the minimum eigenvalue is logged. Projected features are sampled per measurement and stay valid automatically.
  - **Global depolarizing:** closed form v²K + (1 − v²)/2ⁿ.
- **Search:** each scale value's quantum states are computed once on the training rows; the inner CV then chooses C on that Gram. Test rows are compared only against stored training states.
- **VQC:**
  - **Circuit:** RY encoding, 2 layers of rotations plus CNOTs (linear, ring or none).
  - **Readout:** weighted sum over all 10 qubits plus a bias.
  - **Training:** cross-entropy, Adam lr 0.01, 5 epochs, batch 32, class-balanced shuffled batches, 800-row random subsample.
  - **Initialisation:** small random weights, bias at the class prior.
  - **Cost:** 11.5 s per epoch at 10 qubits, and the loss falls each epoch.
- **Circuit cost at 10 qubits** (logical, before compiling for hardware):

  | Model | Gates | Two-qubit gates | Depth | Circuits per Gram |
  |---|---|---|---|---|
  | Heisenberg projected | 100 | 90 | 91 | 3 per sample |
  | Heisenberg fidelity | 200 | 180 | 182 | 1 per pair |
  | ZZ fidelity | 188 | 72 | 74 | 1 per pair |

- **Tests (43 pass in total):**
  - **Kernel properties:** kernels symmetric, positive semidefinite, unit diagonal (six encoding/kernel pairs).
  - **Hand-derived values:**
    - 1-qubit angle kernel = cos²(s(x − x′)/2);
    - 1-qubit H+phase kernel = cos²(s(x − x′));
    - 2-qubit product formula.
  - **Correctness checks:**
    - statevector and compute-uncompute routes agree to 1e-10 on 10×10 blocks at 10 qubits;
    - amplitude kernel = squared cosine similarity;
    - product-state Pauli features = (sin, 0, cos);
    - depolarizing closed form = explicit density-matrix result;
    - shot models unbiased;
    - noisy projected Grams stay PSD;
    - "no entanglement" circuits have zero two-qubit gates;
    - trainable ZZ at zero equals fixed ZZ.
  - **Rule guards:**
    - every encoding raises an error above 10 qubits, including the VQC;
    - a 2-qubit Heisenberg ring is rejected as degenerate.
  - **VQC checks:**
    - loss falls on toy data and on 200 MAGIC rows at 10 qubits;
    - with no entanglement, changing any single feature changes the output.
  - **Leakage:** randomising test rows leaves the quantum model's selection and outputs bit-identical, for both heis-proj and zz-fid.

## Q1. Are the design reasons strong enough to defend to a judge?
The design decisions are logged in DECISIONS.md, Step 5 rows: encoding, readout, search, shots, VQC architecture and initialisation.

## Q2. Can you follow the hand-derived kernel test?
For one qubit, RY(s·x)|0⟩ = cos(s·x/2)|0⟩ + sin(s·x/2)|1⟩. Their overlap is cos(s(x − x′)/2), so the kernel is cos²(s(x − x′)/2). Could you explain this in 30 seconds?

## Q3. Anything in the circuit choices you would change?
For example: 3 Trotter layers, the fixed random rotations (seed 2026), the file's column order for neighbour couplings, ZZ reps = 2, VQC depth 2.

## Q4. (Agent) The VQC starts with its bias at the class prior
That makes its starting loss sensible and avoids the earlier divergence. Is that a fair fixed setting, or does it give the untuned VQC an advantage that should be disclosed?

## Q5. (Agent) The Heisenberg diagram is unreadable at slide size
For the "how it works in plain terms" slide: draw a 4-qubit, 1-layer version labelled as illustrative, or show only one ring bond with the SWAP reading?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
