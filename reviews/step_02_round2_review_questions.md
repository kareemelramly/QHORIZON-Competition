# Step 2, round 2 review questions (headline models and open decisions)

Questions only. Answers are in `step_02_round2_positions.md`.

## Context you need
- **Competition:** a quantum ML classifier vs classical models on a public dataset; explain where quantum helps or fails and why. At most 10 qubits.
  - Scoring: fair comparison 20 (tiebreaker 1), depth of insight 15 (tiebreaker 2), quantum design justified 20 (encoding, circuit and training setup), working and reproducible 20, code and report 10, presentation 15.
  - Deadline: Sat 28 Nov, 23:59 Cairo.
- **Dataset:** MAGIC Gamma Telescope. 10 features means 10 qubits. Simulated gamma-ray vs cosmic-ray showers, 19,020 rows.
  - The 1000 rows looked at while choosing the dataset now serve as a **development set**, used only to choose models.
  - All experiments use the other rows.
- **The reviewer asked for:** one classical model and one 10-qubit quantum model (more only if they add real reasoning); a model above 10 qubits only if it beats classical; and a test of encodings (including a Hamiltonian one) and of fidelity vs density (projected) kernels.
- **Development-set comparison:** run under a selection rule written before the run. 15 paired folds; 25 tuning configurations per model; Nadeau–Bengio corrected t-test.

  | Model (10 qubits) | Encoding | Kernel | AUC | vs RBF | t |
  |---|---|---|---|---|---|
  | RBF SVM | classical | — | 0.8626 | — | — |
  | **heis-proj** | Trotterised Heisenberg Hamiltonian (Bowles et al. 2024; ring of 10 instead of their 11 qubits) | projected: RBF on the 30 single-qubit Pauli expectations | **0.8639** | +0.0013 | 0.17 |
  | angle-fid | one rotation per qubit, no entanglement | fidelity | 0.8626 | −0.0000 | 0.00 |
  | heis-fid | Heisenberg | fidelity | 0.8614 | −0.0012 | −0.27 |
  | zz-proj | ZZ (Havlíček) | projected | 0.8607 | −0.0019 | −0.29 |
  | zz-fid (previous primary) | ZZ | fidelity | 0.8580 | −0.0046 | −0.79 |

  - The rule (highest AUC; zz-fid kept only if within 0.005 of the top) selects **heis-proj**. Every difference is within noise.
  - Low false-positive operating point (TPR at FPR 0.05, the region UCI recommends): RBF 0.597; best quantum 0.617 (zz-proj); no significance test.
- **Mechanism checks on ZZ:**
  - Removing the tiny s²-order interaction term changes nothing (Gram correlation 0.99999).
  - Replacing the whole data-dependent entangling term with a constant changes the kernel (Gram correlation 0.815) but not the AUC (−0.002).
  - Interpretation: the entanglement is data-dependent but the classifier does not use it.
- **Gap rule:** the reviewer's original rule ("the dataset must show a quantum-vs-classical difference") is not met by any dataset after fair tuning.
  - The only significant difference is the ZZ kernel at its default input scale (−0.107 AUC).
  - The outside reviewer argued this is untuned vs tuned, and that "default scale" depends on our own preprocessing. The agent agrees.
- **VQC:** the technical requirements (TR-V1) mark a variational quantum classifier as MUST.
  - It costs about 12 s per epoch at 10 qubits, so roughly 1 to 1.5 hours of compute in E1.
  - The reviewer now prefers one quantum model.

## Q1. Accept heis-proj (Hamiltonian encoding + density kernel) as the headline quantum model?
- **What it is:** heis-proj is an RBF kernel applied to 30 quantum-measured features, which a judge may question.
- **What it offers:** it needs O(N) circuits instead of O(N²), and it is the model Bowles et al. found closest in behaviour to the classical SVM.
- **The alternative:** keep zz-fid, the textbook entangled fidelity kernel. It is 0.006 lower, also within noise.
- **Question:** which should lead the report, and why?

## Q2. VQC: keep or drop?
- **Options:**
  - (a) Drop it. The kernel SVM is the quantum classifier; deviate from TR-V1 and say so.
  - (b) Keep it only as a secondary model in E1, untuned (cut-list item 3).
  - (c) Keep it fully.
- **Question:** which, considering the 20-point "quantum design justified (encoding, circuit and training setup)" line and the time left?

## Q3. Gap rule: report as not met, or keep the reframe?
- **Options:**
  - (a) Report honestly that the rule was not met after fair tuning, and use the −0.107 default-scale result in E2/E3 as concentration evidence.
  - (b) Keep the reframed rule ("a significant difference for a pre-registered configuration") as the headline.

## Q4. Predictions for the new headline (heis-proj vs RBF)
The agent predicts the 90% CI of AUC(heis-proj) − AUC(RBF) lies inside ±0.02, and the dev gap (+0.0013) does not grow in E1. What do you predict?

## Q5. Anything in the mechanism story you disagree with?
The current story:
1. Tuned quantum kernels behave like RBF kernels.
2. Entanglement is present but unused.
3. At default scale the entangled kernel concentrates and fails.
4. The density (projected) kernel avoids the O(N²) circuit cost.

Is anything overclaimed or missing?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
