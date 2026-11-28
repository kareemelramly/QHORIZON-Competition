# Step 4 review questions (harness and classical baselines)

Questions only. Answers are in `step_04_positions.md`.

## Context you need
- **Project:** MAGIC Gamma Telescope (10 features = 10 qubits). Headline comparison: tuned RBF SVM vs a 10-qubit projected quantum kernel (heis-proj), on 1000 experiment rows never used while choosing models. 15 paired folds (5-fold × seeds 2026 to 2028). Gamma is the positive class for every metric.
- **Step 4 built the shared harness that every model will go through:**
  - **Data:** a checksum-verified loader that recodes labels to gamma = 1.
  - **Experiment sample:** 1000 rows drawn at random from a 17,906-row pool that excludes the development rows and their duplicates, saved in random order.
  - **Preprocessing:** median impute → quantile transform → rescale to [0, π], fitted on training rows only.
  - **Evaluation:** a function that runs every model on identical splits with the same metrics (ROC-AUC, partial AUC up to FPR 0.1, accuracy, balanced accuracy, F1, sensitivity, specificity, training time, parameter count) and saves per-fold rows and test scores.
  - **Statistics:** Nadeau–Bengio corrected CI, TOST, Wilcoxon, TPR at fixed FPR.
- **Tests (12 pass):**

  | Test | What it checks |
  |---|---|
  | Labels | gamma count 12,332, hadron count 6,688, matching UCI |
  | AUC convention | AUC is identical under both class codings |
  | Sample hygiene | experiment sample disjoint from development rows and their duplicates; no duplicates inside it |
  | Class order | the sample's class ratio matches the pool and its first 100 rows are not class-sorted |
  | Batches | training batches keep the 65/35 ratio even when the input is sorted |
  | **Leakage** | the preprocessor is fitted only on training rows; the same test **fails** on a deliberately wrong pipeline that fits on test rows (the starter notebook 09 pattern) |
  | Split identity | two different models see identical test folds |
  | Determinism | two runs give identical results |
  | Shuffled labels | on shuffled labels, AUC and balanced accuracy sit at chance (within 0.1 of 0.5) |

- **Classical baselines on the experiment sample** (15 folds, 25 tuning configurations each):

  | Model | ROC-AUC | Balanced accuracy | Sensitivity (gamma) | Specificity (hadron) | Partial AUC (FPR ≤ 0.1) |
  |---|---|---|---|---|---|
  | RBF SVM | 0.9079 ± 0.0203 | 0.816 | 0.943 | 0.689 | 0.734 |
  | LogReg | 0.8749 ± 0.0266 | 0.786 | 0.909 | 0.664 | 0.669 |
  | KNN | 0.8676 ± 0.0260 | 0.683 | 0.973 | 0.392 | 0.692 |

- **Two findings:**
  1. **Grid edge:** RBF first chose the smallest γ in its grid in all 15 folds, which means it was under-tuned. A rule now applies to every model: if a grid edge is chosen in more than half the folds, the grid shifts one step past it and the model reruns. RBF then chose interior values; AUC 0.9074 → 0.9079. This was decided after seeing experiment-sample folds, but it can only help the classical side.
  2. **Sample gap:** all models score about 0.03 higher here than on the development rows. Three other random pool samples give RBF 0.899, 0.911 and 0.903, so the development sample (0.878) is the harder one. Absolute AUCs do not carry over between samples; only paired differences on the same rows count.

## Q1. Do the leakage and shuffled-label results convince you?
Is anything untested that could still leak (e.g. hyperparameter search, the quantile transform, duplicates)?

## Q2. Do the baseline numbers look sensible?
Consider the RBF lead over LogReg (+0.033), KNN's low specificity at the default threshold, and the sample-to-sample spread.

## Q3. Pick one test: can you explain what it proves to a judge?

## Q4. (Agent) Is the grid-edge rule fair as applied?
It was triggered after seeing experiment-sample folds for RBF. It applies to every model, and it can only help whichever model hits an edge.

## Q5. (Agent) Does the sample gap change anything?
The development set was used to choose the quantum model and the preprocessing. Its rows are harder than the experiment rows, but both are random samples of the same data.

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
