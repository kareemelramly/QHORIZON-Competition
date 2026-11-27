# Step 3 review questions (experiment plan, Gate A)

Questions only. Answers are in `step_03_positions.md`. After Gate A passes, the plan changes only through a logged impact check.

## Context you need
- **Competition:** a quantum ML classifier vs classical models; explain where quantum helps or fails and why. At most 10 qubits.
  - Scoring: fair comparison 20 (tiebreaker 1), depth of insight 15 (tiebreaker 2), quantum design 20, working and reproducible 20, code and report 10, presentation 15.
  - Deadline: Sat 28 Nov, 23:59 Cairo.
- **Data:** MAGIC Gamma Telescope (simulated gamma vs hadron showers, 10 features = 10 qubits). The 1000 rows seen while choosing are a development set. Experiments use 1000 different rows drawn from the remaining 17,906 de-duplicated rows.
- **Headline pair:** tuned RBF SVM vs heis-proj, a 10-qubit Heisenberg-Hamiltonian encoding read out as a projected (density) kernel. Reference rows: logistic regression, KNN, and a VQC at fixed settings, never used in significance claims.
- **Common protocol:**
  - **Splits:** 15 paired folds (5-fold × seeds 2026 to 2028).
  - **Budget:** 25 tuning configurations per model, inside training folds only.
  - **Preprocessing:** quantile transform then rescale to [0, π], fitted on training rows. The quantile transform was chosen on the development set by a rule written before the test: +0.0105 AUC for both RBF and heis-proj.
  - **Primary readout:** the 90% confidence interval of the paired AUC difference (Nadeau–Bengio corrected). Measured CI half-width at this size: ±0.010 to ±0.013.
  - **Secondary:** Wilcoxon and TOST ±0.02. Low false-positive metrics: TPR at FPR 0.05 and 0.10, pooled per seed, and partial AUC up to FPR 0.1.
- **Experiments:**

  | ID | Factor | Levels | Hypotheses |
  |---|---|---|---|
  | E1 | model | RBF vs heis-proj | H1, Yu et al. false-positive claim |
  | E2a | kernel type | projected vs fidelity, Heisenberg encoding | H2 |
  | E2b | encoding, projected kernel | Heisenberg vs ZZ vs product twin | H2(g): does the Hamiltonian dynamics add anything? |
  | E2c | encoding, fidelity kernel | angle vs ZZ vs Heisenberg vs amplitude (4 qubits) | H2 |
  | E2d | ZZ entanglement | linear vs ring vs none | H2(c) |
  | E2e | ZZ pair term | full vs without the quadratic term vs constant | is the entangling term used? |
  | E2f | input scale | fixed default vs tuned | the −0.107 concentration result; mechanism only, never a headline |
  | E3 | width | 2, 4, 6, 8, 10 qubits, features chosen by univariate AUC inside each fold | H3: concentration, exact and at 1000 shots for both kernel types |
  | E4 | (1) trainable ZZ embedding; (2) shots ∈ {100, 1000, exact} | (1) kernel alignment, 5 folds only; (2) both kernels | H4 |
  | E6 | Gram used for clustering | spectral clustering on quantum vs RBF Grams | H6 |
  | E5 | learning curve | — | cut |

- **Measured costs** (development set, one nested fold of 800 training rows):

  | Model | Seconds per fold |
  |---|---|
  | RBF | 2.3 |
  | heis-proj | 12.4 |
  | ZZ | 4.5 |
  | VQC, per epoch | 11.8 |

  Estimated total: about 50 minutes, against a 60-minute cap.
- **Found while measuring:**
  - The MAGIC file is sorted by class. That caused the earlier VQC divergence and a fake alignment value, so every subsample must now be random and every batch shuffled.
  - Running two simulations at once on the 2-core laptop slowed one 30-fold, so jobs run one at a time.
- **Cut list, in order:**
  1. learning curve (cut);
  2. depolarizing noise (cut);
  3. **VQC reference row** (new wording; dropping it leaves the "VQC is MUST" requirement unmet);
  4. amplitude level;
  5. clustering (E6);
  6. E4 shots;
  7. E4 trainable kernel.

  Option: E3 on one seed only.

## Q1. Does every experiment vary exactly one factor?
Look especially at E2 (six sub-experiments, each one factor from the headline model) and E3 (width, with features chosen by a rule).

## Q2. Is anything included only to look impressive?
Candidates to question: E6 clustering, E4 trainable kernel, the amplitude level, the VQC reference row.

## Q3. Is the cut-list order right?
In particular: may the VQC row be cut first if time runs short, even though it is a MUST in the technical requirements?

## Q4. Is N = 1000 the right experiment size?
- **Larger N** narrows the confidence interval (about ±0.013 now) but roughly quadruples kernel-SVM cost per doubling.
- **Smaller N** frees time for E2 to E6.

## Q5. Anything missing or risky in the common protocol?
For example: the quantile transform, the grids, the positive-class convention (labels hadron = 1; the low-FPR metrics treat gamma as positive, so FPR = hadrons accepted as gammas, as UCI recommends), or the handling of noisy Gram matrices (non-PSD matrices are clipped and the clip is reported).

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
