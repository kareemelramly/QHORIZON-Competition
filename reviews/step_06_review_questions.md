# Step 6 review questions (end-to-end smoke run, Gate B)

Questions only. Answers are in `step_06_positions.md`.

## Context you need
- **Project:** MAGIC Gamma Telescope (gamma vs hadron showers; 10 features = 10 qubits). Headline in E1: tuned RBF SVM vs a 10-qubit Heisenberg-encoded projected quantum kernel (heis-proj). A VQC is a fixed-settings reference row.
- **Step 6 goal:** run every model end to end at default settings so a complete working result exists before the deep experiments. These are **not results**: nothing is tuned.
- **What was run:** `notebooks/00_smoke_run.ipynb`, on the 1000 experiment rows, outer seed 2026 only (5 folds), through the same harness as the experiments. Restart & Run All took 83 s in the agent's workspace, with no errors. Gamma is the positive class.

  | Model (defaults) | ROC-AUC | Partial AUC FPR ≤ 0.1 | Balanced accuracy | Specificity | Train time per fold |
  |---|---|---|---|---|---|
  | RBF SVM | 0.902 ± 0.029 | 0.736 | 0.789 | 0.634 | 0.01 s |
  | LogReg | 0.874 ± 0.022 | 0.672 | 0.785 | 0.663 | 0.01 s |
  | KNN | 0.832 ± 0.041 | 0.608 | 0.753 | 0.585 | 0.00 s |
  | heis-proj (t = 1, C = 1) | 0.858 ± 0.022 | 0.677 | 0.747 | 0.582 | 1.9 s |
  | VQC (2 layers, 1 epoch) | 0.662 ± 0.025 | 0.532 | 0.524 | 0.055 | 10.7 s |

  - **VQC:** after one epoch it predicts gamma for almost every row. Its loss falls slowly and noisily (about 0.66 → 0.62); the curve is in `figures/smoke_vqc_loss.png`. E1 trains it for 5 epochs at fixed settings and labels it as such.
- **Not yet done** (both need you):
  1. Tag the repo `working-baseline` (git).
  2. Run the Gate B audit. Open a **new** agent session, paste `steps/gate_B_audit.md`, and let it reproduce the smoke notebook from the README alone and hunt for leakage and unfair comparisons. Its BLOCKER / SHOULD-FIX items come back here as factual [FIX] comments, each of which must be checked with evidence.

## Q1. Does the table look complete and believable?
Every model and metric is present. Do the default-setting levels make sense: the RBF lead, heis-proj untuned at 0.858, and the VQC near the majority-class rule after one epoch?

## Q2. Paste the Gate B auditor's findings.
Run `steps/gate_B_audit.md` in a new session first. It should also try the laptop: Python 3.11 environment, `scripts\setup_env.bat`, then the README commands.

## Q3. (Agent) Is one epoch enough to call the VQC "working" for Gate B?
Its loss falls and its AUC is above 0.5, but it barely separates the classes yet.

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
