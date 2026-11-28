# Step 1 review questions (dataset selection, Phase A)

Questions only. The answers from the agent and the prior-session report are in `step_01_positions.md`.

## Context you need
- **Competition (Q//Horizon 2026):** build a quantum ML classifier on a public classification dataset, compare it fairly with classical models, and explain where quantum helps or fails and why. Beating classical is not required.
  - At most 10 qubits; simulators allowed.
  - Scoring: fair comparison 20 (tiebreaker 1), depth of insight 15 (tiebreaker 2), quantum design 20, working and reproducible 20, code and report 10, presentation 15.
  - Deadline: Sat 28 Nov, 23:59 Cairo.
- **The project:** fidelity quantum kernels and a variational quantum classifier (VQC) in PennyLane, compared against logistic regression, RBF SVM and KNN.
  - Experiments: E1 head-to-head; E2 encoding and entanglement; E3 qubit count and kernel concentration; E4 trainable kernel and shot noise; E6 quantum-kernel clustering.
- **The dataset is a joint decision** between the agent and the reviewer (Kareem, solo team). Step 0 already settled two things:
  1. The reviewer's mandatory rule, which overrides other criteria: the dataset must show a quantum-vs-classical difference larger than the fold-to-fold spread, in either direction.
  2. Pima Indians Diabetes is a reference only. An earlier session showed every model tying on it, at about 0.83 to 0.84 ROC-AUC.
- **Phase A, what was done:** 7 public datasets loaded by code from PMLB (Penn ML Benchmarks, a GitHub redistribution of UCI datasets pinned to one commit), each file checked by SHA-256. One screening run per dataset:
  - **Folds:** stratified 5-fold with one fixed seed, which the main experiment will not reuse.
  - **Size:** datasets above 1000 rows subsampled to 1000.
  - **Features:** pipeline fitted on training rows only, ending in PCA to 4 features rescaled to [0, π].
  - **Models:** every model at default settings, with no tuning.
  - **Quantum kernels:** two 4-qubit kernels.
    - Angle: one rotation per qubit, no entanglement. Mathematically this is a classical cosine kernel.
    - ZZ: Havlíček et al. 2019, with entanglement between neighbouring qubits.
  - **Gap:** ROC-AUC of the best quantum model minus that of the best classical model.

| Dataset | Domain | N | Best classical AUC | Angle AUC | ZZ AUC | Gap | Classical fold sd | Passes rule |
|---|---|---|---|---|---|---|---|---|
| Heart Disease Cleveland | health | 303 | 0.904 (LogReg) | 0.906 | 0.741 | +0.002 | 0.032 | no |
| SAheart (South African heart) | health | 462 | 0.762 (LogReg) | 0.740 | 0.640 | −0.021 | 0.033 | no |
| Ionosphere | physics (radar) | 351 | 0.914 (RBF) | 0.883 | 0.857 | −0.031 | 0.046 | no |
| MAGIC gamma telescope | physics | 19,020 | 0.809 (RBF) | 0.803 | 0.772 | −0.006 | 0.017 | no |
| German credit | finance | 1,000 | 0.733 (LogReg) | 0.742 | 0.653 | +0.008 | 0.044 | no |
| Phoneme | speech | 5,404 | 0.860 (RBF) | 0.822 | 0.792 | −0.038 | 0.036 | yes, narrowly |
| Pima (reference) | health | 768 | 0.815 (LogReg) | 0.823 | 0.714 | +0.008 | 0.026 | no |

- **Native feature counts:** without PCA, these fit the qubit limit directly: Phoneme 5, Pima 8, SAheart 9, MAGIC 10. The others need reduction.
- **ZZ kernel:** at default scale its kernel values between different samples average about 0.09, against 0.45 to 0.75 for angle. Its kernel matrix is nearly the identity ("concentrated").
- **Excluded or not loaded:**
  - ILPD (Indian Liver Patient), named by the outside reviewer: blocked from the agent's workspace.
  - BUPA liver disorders: UCI says its usual label is a train/test split marker, not a diagnosis.
  - Breast Cancer Wisconsin and banknote: too easy.

## Q1. Which candidates interest you, and why?
Consider the story you can tell on stage in 5 minutes and defend in Q&A, plus the mandatory gap rule.

## Q2. Any candidate to add or remove?
Should ILPD be added? That needs someone to download UCI dataset 225 into the repo. Is any candidate unsuitable for a reason the table doesn't show?

## Q3. Anything you know about these datasets or domains that should weigh in?
For example: label quality, known leakage, ethical issues, known results in the literature, or how much the medical story matters.

## Q4. Should the gap rule be measured after fair tuning instead of at default settings?
- **The issue:** the screen used default hyperparameters. The ZZ kernel's losses look mainly like an untuned input scale (its kernel is nearly the identity). The main experiment (E1) must tune every model with an equal budget.
- **The proposal:** in Phase B, re-measure the gap with a small equal tuning budget per model (input scale for the quantum kernels, γ for RBF, each crossed with C), at each dataset's native qubit count with no PCA where possible.
- **The risk:** after fair tuning, no dataset may pass. Then "variance" would have to come from differences between quantum configurations (encodings, scale, qubit count) rather than from the quantum-vs-classical headline.
- **Question:** default-settings gap, tuned gap, or both reported? And if nothing passes after tuning, what should happen?

## Q5. Which 3 or 4 datasets go to Phase B (full feasibility probe)?
Phase B runs a tuned probe at native width, times the kernel, and cross-checks kernel values against the reference circuit. Candidates under discussion: Phoneme, MAGIC, Ionosphere, SAheart. Which ones, and why?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
