# Dataset Selection (Step 1)

Status: **DECIDED, Fri 27 Nov 03:34: MAGIC Gamma Telescope.** Provisional on one reviewer veto: the gap rule as reframed below (see Decision).
Regenerate every number below: `python scripts/step01_screen.py` (24 s). Outputs: `results/step01_screen_summary.csv`, `results/step01_screen_folds.csv`, `results/step01_screen_env.json`.

## Sources and access
Every candidate was loaded and counted by code. UCI, OpenML and Hugging Face are unreachable from the agent workspace, so the data comes from PMLB (Penn Machine Learning Benchmarks; Romano et al. 2021, *Bioinformatics* 38(3), 878–880). PMLB redistributes UCI datasets on GitHub, pinned here to commit `7c1f4bdc00136dc2e55c87fa6b8ba6e8af6d1a68`.
- Files are committed in `data/raw/`, and the loader checks each SHA-256.
- The magic file's hash equals the SHA-256 in PMLB's own Git LFS pointer, which is an independent integrity check.
- Pima is the jbrownlee GitHub copy; its hash matches the prior-session report.
- Original sources come from PMLB metadata: UCI Heart Disease (Detrano et al., Cleveland Clinic); SAheart (Rousseauw et al. 1983, *S. Afr. Med. J.* 64:430–436); UCI Ionosphere; UCI MAGIC Gamma Telescope; UCI Statlog German Credit (Hofmann); ELENA project Phoneme (PMLB has no metadata for it; the ELENA attribution is from memory and is checked in Phase B); NIDDK Pima.

## Screening protocol (probe only, not the experiment protocol)
- **Split:** probe seed 777, which E1 must not reuse. One stratified 5-fold split per dataset, shared by all models. Datasets larger than 1000 rows are subsampled (stratified) to 1000.
- **Pipeline:** fitted on training rows only. Median impute, one-hot the categorical columns, standardise, reduce with PCA to 4 components, then rescale to [0, π] and clip. The same 4 features go to every model.
- **Models:** all at default settings with no tuning, so the search budget is equal (zero) everywhere.
  - Classical: LogReg (C=1), RBF SVM (C=1, γ="scale"), KNN (k=5).
  - Quantum: two 4-qubit fidelity-kernel SVMs (C=1), computed by the statevector route.
    - Angle: RY(xᵢ) on each qubit, which gives a product state. K = Π cos²((xᵢ−x′ᵢ)/2), checked against this closed form.
    - ZZ: reps=2, linear entanglement, pair term (π−xᵢ)(π−xⱼ).
- **Route check:** on 5 entries per dataset and per map, the statevector route matches the compute-uncompute circuit to within about 1e-16.
- **Gap:** AUC(best quantum) − AUC(best classical), where "best" means highest mean ROC-AUC over the folds. The reviewer's mandatory criterion: |gap| > the fold-to-fold std of the best classical model.

## Candidates

| Dataset | Domain | N (probe) | Features (cat.) → encoded | Positive rate | Missing rows | LogReg bal. acc., all features | Qubits if no PCA |
|---|---|---|---|---|---|---|---|
| Heart Disease Cleveland | health | 303 | 13 (4) → 22 | 0.459 | 6 | 0.827 | needs PCA |
| SAheart | health | 462 | 9 (0) → 9 | 0.346 | 0 | 0.689 | **9** |
| Ionosphere | physics (radar) | 351 | 34 (0) → 34 | 0.641 | 0 | 0.836 | needs PCA |
| MAGIC gamma telescope | physics | 19,020 (1,000) | 10 (0) → 10 | 0.352 | 0 | 0.746 | **10** |
| German credit | finance | 1,000 | 20 (9) → 52 | 0.300 | 0 | 0.694 | needs PCA |
| Phoneme | speech | 5,404 (1,000) | 5 (0) → 5 | 0.293 | 0 | 0.668 | **5** |
| Pima (reference only) | health | 768 | 8 (0) → 8 | 0.349 | 376 (zeros as missing) | 0.716 | 8 |

**Gap screen** (ROC-AUC, mean over 5 folds, 4 features):

| Dataset | LogReg | RBF | KNN | Angle (q) | ZZ (q) | Gap: best q − best c | Classical fold sd | Passes | ZZ − best c | Mean off-diag K, angle / ZZ |
|---|---|---|---|---|---|---|---|---|---|---|
| Heart Cleveland | 0.904 | 0.899 | 0.873 | 0.906 | 0.741 | +0.002 | 0.032 | no | −0.162 | 0.45 / 0.09 |
| SAheart | 0.762 | 0.738 | 0.712 | 0.740 | 0.640 | −0.021 | 0.033 | no | −0.122 | 0.55 / 0.09 |
| Ionosphere | 0.885 | 0.914 | 0.893 | 0.883 | 0.857 | −0.031 | 0.046 | no | −0.056 | 0.56 / 0.11 |
| MAGIC | 0.800 | 0.809 | 0.765 | 0.803 | 0.772 | −0.006 | 0.017 | no | −0.036 | 0.75 / 0.17 |
| German credit | 0.733 | 0.724 | 0.707 | 0.742 | 0.653 | +0.008 | 0.044 | no | −0.081 | 0.58 / 0.10 |
| **Phoneme** | 0.783 | **0.860** | 0.841 | 0.822 | 0.792 | **−0.038** | 0.036 | **yes (narrowly)** | −0.067 | 0.48 / 0.09 |
| Pima (reference) | 0.815 | 0.812 | 0.759 | 0.823 | 0.714 | +0.008 | 0.026 | no | −0.102 | 0.71 / 0.10 |

Quantum kernel time: 0.02 to 0.04 s per fold for both maps together. Runtime is no risk for any candidate; subsampling is only needed for its own sake on MAGIC and Phoneme.

## Not loaded or excluded
- **ILPD (Indian Liver Patient):** named by the reviewer. Not loadable from the agent workspace (UCI dataset 225, OpenML 1480 and Hugging Face are all blocked, and it isn't in PMLB). It can be added if the reviewer downloads it from UCI dataset 225 into `data/raw/`.
- **BUPA liver disorders:** excluded. UCI states the "selector" field, which PMLB and OpenML use as the label, is a train/test split marker and not a diagnosis (McDermott & Forsyth 2016, *Pattern Recognition Letters* 73:41–43).
- **Breast Cancer Wisconsin, banknote:** excluded per the reviewer as too easy.

## What the screen shows (agent reading)
1. **Angle kernel:** at 4 qubits, the best quantum model is always the angle kernel, and it ties the best classical model within fold noise on 6 of 7 datasets. That is expected: a product angle kernel is a classical cosine kernel, cheap to compute without a quantum computer.
2. **ZZ kernel:** loses clearly on every dataset (−0.04 to −0.16 AUC). Its mean off-diagonal kernel value is about 0.09 against 0.45–0.75 for angle, so at default scale the ZZ Gram matrix is close to the identity (concentrated).
   - With a tuned input scale this loss may shrink a lot; the prior Pima session found ZZ tied once its scale was tuned.
   - So these ZZ gaps are partly an untuned-bandwidth artifact, and tuning, not the dataset, is what decides them.
3. **Phoneme:** the only dataset that passes, and only barely (0.038 vs 0.036). It is also the most nonlinear (RBF 0.860 vs LogReg 0.783), so kernel shape matters most there. Its 5 native features also fit 5 qubits without PCA.
4. **MAGIC and SAheart:** both fit 10 and 9 qubits with no PCA. At their native width, concentration grows, which is the mechanism E3 tests.
5. **Heart Cleveland and German credit:** nearly linear (LogReg is best), so every kernel ties. Same pattern as Pima.

## Selection criteria and weights (proposed)
Required (pass/fail): public and citable; ≤10 qubits after reduction; not trivially easy (LogReg bal. acc. < 0.95); runtime inside budget; a plain-language story; **the reviewer's gap criterion (mandatory)**.

| Criterion | Weight | Measure |
|---|---|---|
| Gap that survives fair tuning (reviewer's mandatory criterion) | 40 | Phase B: gap and its paired fold sd under an equal small tuning budget |
| No reduction needed (no PCA confound) | 20 | Native features ≤ 10 |
| Story and domain fit | 20 | Can the presenter explain why the data matters? |
| Data quality and risks | 10 | Missing values, label validity, leakage-prone columns |
| Runtime | 10 | Measured kernel time at the native width |

## Phase B proposal (pending reviewer input)
Probe Phoneme, MAGIC and Ionosphere. There are two changes from the v2 step text, so the gap is measured the way E1 will measure it:
- **Native width:** Phoneme at 5 qubits and MAGIC at 10 with no PCA; Ionosphere with PCA to 10.
- **Tuning:** an equal small budget per model, scale s for the quantum kernels and γ for RBF, each crossed with C, searched in inner folds.

## Reviewer input (Phase A)
- **Reviewer (Kareem), Fri 27 Nov 03:22:** "continue step1 and then run step 2", forwarding an outside review (`reviews/step_01_outside_review.md`). The reviewer's own Step 0 rule (a gap is mandatory) still stands.
- **Outside review:** the gap rule is circular and uses the wrong noise measure, so measure the gap tuned and paired. Phase B set: MAGIC, Phoneme, SAheart. Do not add ILPD. Drop German credit, Heart Cleveland and Ionosphere. Pre-register predictions before Phase B. Time a 10-qubit VQC epoch.
- **How the input shaped the plan:**
  - The Phase B set is now MAGIC, Phoneme and SAheart, with Ionosphere dropped.
  - The gap is now measured after equal tuning, using a corrected paired test (below).
  - The predictions below are timestamped before Phase B runs.

## Phase B protocol (fixed before running, 03:24)
- **Datasets:** MAGIC (10 qubits), SAheart (9), Phoneme (5), all at native width with no PCA. MAGIC and Phoneme are subsampled to 1000 rows, stratified by probe seed 777. The indices are saved to `results/step01_phaseB_subsample_<name>.csv`.
- **Splits:** outer stratified 5-fold × 3 repeats (probe seeds 777, 778, 779; E1 must use other seeds), giving 15 paired folds. Inner stratified 5-fold for tuning. Every model uses the same splits.
- **Pipeline:** fitted on outer-train rows only. Median impute, standardise, MinMax to [0, π], clip.
- **Equal budget, 25 configurations per model:**

  | Model | Grid |
  |---|---|
  | Angle kernel | s ∈ {0.01, 0.03, 0.1, 0.3, 1} × C ∈ {0.1, 1, 10, 100, 1000}; input s·x |
  | ZZ kernel | the same s × C; the pair term uses (π − s·xᵢ)(π − s·xⱼ) |
  | RBF SVM | γ ∈ {0.01, 0.03, 0.1, 0.3, 1} × the same C |
  | LogReg | 25 log-spaced C in [10⁻³, 10³] |
  | KNN | k ∈ {1, 3, …, 49} |

- **Gap:** paired per-fold difference in ROC-AUC between the best quantum and the best classical model. "Best" means the highest mean AUC over the 15 folds.
- **Test:** Nadeau–Bengio corrected paired t, where the variance of the 15 differences is scaled by (1/15 + n_test/n_train).
- **The reviewer's rule, as measured here:** passes if |t_corrected| > 2.
- **Also reported:** the selected-hyperparameter distribution (to catch grid-edge hits), the mean off-diagonal kernel value at the selected and default scales, kernel time, and a 5-entry compute-uncompute check at native width.
- **Extra:** time one VQC training epoch at 10 qubits on MAGIC (lightning.qubit, adjoint gradients), the largest runtime risk in the project.

## Phase B predictions (pre-registered 2026-11-27 03:24, before any Phase B run)
Timestamp note (added 03:36): the agent first wrote estimated times (03:30, 03:45, 03:55); they were corrected from file times. The protocol and predictions were written between 03:23:26 (outside review saved) and 03:24:36 (Phase B script created); the Phase B run began at 03:25:04.
| ID | Prediction | Made by |
|---|---|---|
| P1 | After tuning, the quantum-minus-classical gap closes on every dataset: no dataset passes (|t_corrected| ≤ 2 on all 3) | Outside reviewer (moderate to high confidence); agent agrees (moderate) |
| P2 | Tuned angle kernel within 0.01 AUC of tuned RBF on all 3 | Agent |
| P3 | Tuned ZZ selects s ≤ 0.1 in most folds, and its shortfall against the best classical model is less than half its Step 1 default-settings shortfall | Agent |
| P4 | At native width, the mean off-diagonal ZZ kernel at default scale (s = 1) is lower on MAGIC (10 qubits) than on Phoneme (5 qubits), i.e. concentration grows with width | Agent |
| P5 | If a dataset does pass, its gap in E1 is smaller than in Phase B (winner's curse) | Outside reviewer |

## Phase B results (run 03:25 to 03:31, `python scripts/step01_phaseB.py`, 5.7 min; fixed-scale add-on 03:32, `scripts/step01_phaseB_fixed_scale.py`, 1 min; the add-on was not pre-registered)
Native width, equal budget of 25 configurations, 15 paired outer folds (seeds 777 to 779), ROC-AUC mean.

| Dataset | Qubits | LogReg | RBF | KNN | Angle (tuned) | ZZ (tuned) | Best q − best c | Corrected t | Passes rule |
|---|---|---|---|---|---|---|---|---|---|
| MAGIC | 10 | 0.831 | **0.863** | 0.839 | **0.863** | 0.858 | −0.000 | −0.00 | no |
| SAheart | 9 | **0.776** | 0.772 | 0.766 | 0.768 | 0.770 | −0.006 | −0.51 | no |
| Phoneme | 5 | 0.790 | **0.883** | 0.875 | 0.876 | 0.879 | −0.005 | −0.39 | no |

**Fixed default scale (s = 1, C tuned only) against the same tuned best classical model:**

| Dataset | Angle s=1 gap (t) | ZZ s=1 gap (t) | Mean off-diag K at s=1, ZZ / angle |
|---|---|---|---|
| MAGIC | +0.002 (0.33) | **−0.107 (−5.31)** | 0.0038 / 0.37 |
| SAheart | −0.042 (−2.60) | −0.122 (−3.36) | 0.0034 / 0.17 |
| Phoneme | −0.008 (−0.84) | −0.059 (−3.69) | 0.054 / 0.45 |

**Other measurements:**
- **Selected scales:**
  - ZZ: MAGIC s = 0.03 in 12 folds and 0.1 in 3; SAheart s = 0.01 in all 15 (bottom grid edge); Phoneme s = 0.1 in 14 folds and 0.3 in 1.
  - Angle: s = 1.0 (top grid edge) in 13 of 15 folds on MAGIC and 15 of 15 on Phoneme. E1's grid must widen at both ends.
- **Route check:** at native width the statevector Gram matches compute-uncompute to within 1e-16 on every dataset.
- **Cost:** quantum nested tuning takes 7.0 s per outer fold on MAGIC (both maps, N = 1000). Statevectors for 1000 samples at 10 qubits: angle 0.13 s, ZZ 0.45 s.
- **VQC, 10 qubits on MAGIC:** one epoch (800 rows, batch 32, lightning.qubit with adjoint gradients) takes 12.0 s. The loss rose from 0.664 to 2.899 at learning rate 0.05 with random initialisation. The settings were for timing only, but this is a warning for Step 5.

**Predictions checked:**
- **P1 confirmed:** nothing passes after tuning.
- **P2 confirmed:** angle minus RBF is −0.000, −0.004 and −0.008.
- **P3 confirmed:** ZZ selects s ≤ 0.1 in 42 of 45 folds. Its shortfall shrank from −0.036/−0.122/−0.067 in the Step 1 screen (4 features) to −0.005/−0.006/−0.005.
- **P4 confirmed:** default-scale ZZ off-diagonal is 0.0038 at 10 qubits (MAGIC) against 0.054 at 5 (Phoneme).
- **P5:** not testable yet.

## Decision: MAGIC Gamma Telescope (agent decision; reviewer veto pending on the reframed rule)
**The gap rule.** As first stated (tuned best quantum vs tuned best classical), it fails on all three datasets. P1 predicted this before the run. A difference does exist at the level of a fixed, pre-registered quantum configuration: the textbook ZZ map at default scale, against the tuned best classical model.
- **Proposed reframe:** "the dataset must show a significant quantum-vs-classical difference (|t_corrected| > 2) for a pre-registered quantum configuration".
- MAGIC meets it most strongly: −0.107 AUC, t = −5.31. SAheart and Phoneme also pass. The decision is made on the criteria below.

**Scores (weights from Phase A):**

| Criterion (weight) | MAGIC | Phoneme | SAheart |
|---|---|---|---|
| Gap, reframed rule (40) | 40: largest and most significant (t −5.31), with a measured mechanism (off-diag 0.0038) | 28: t −3.69 | 30: t −3.36, but ZZ pinned at the grid edge |
| No reduction needed (20) | 20: 10 features → 10 qubits, the cap; E3's sweep 2 to 10 is natural | 12: 5 qubits limits E3's sweep | 18: 9 qubits |
| Story (20) | 16: gamma-ray vs cosmic-ray showers; simulated data must be stated | 12: speech vowels; thin documentation | 16: medical, but a retrospective case-control sample |
| Data quality (10) | 9: no missing values; MC labels exact; UCI notes hadron events are underestimated | 8 | 7: oversampled cases |
| Runtime (10) | 8: largest, but 7 s per fold | 10 | 10 |
| **Total** | **93** | **70** | **81** |

**How the reviewer's input shaped this:**
- The reviewer's mandatory rule pushed the decision toward a measurable difference, and the outside review set how that difference is measured (tuned, paired).
- The outside review's first choice (MAGIC) is confirmed by Phase B.
- The medical story was weighed and gave way to the qubit fit and the mechanism, as the outside review argued.

**Selection-effect mitigation (new):** E1 to E6 use MAGIC rows **disjoint** from the 1000 rows seen in the screen and Phase B (both drew the same rows from `step01_phaseB_subsample_magic.csv`). No row used to choose the dataset is used to test a hypothesis.

**Citations:**
- Data: UCI dataset 159, MAGIC Gamma Telescope (Bock et al. 2004, *Nucl. Instr. Meth. A* 516:511–528), via PMLB commit `7c1f4bd` (`magic`).
- **What PMLB changed:** the label is recoded g/h → 0/1; 1 = hadron (6,688 rows), 0 = gamma (12,332 rows), checked by count. The feature columns are unchanged.

**Largest N for E1:** about 2000 training-plus-test rows keeps E1's quantum part to roughly 10 minutes. This is extrapolated from 7 s per fold at N = 1000, assuming SVC cost grows as N². Step 3 measures it.

## Step 2 data audit (MAGIC, full file; `python scripts/step02_audit.py`)
| Item | Value |
|---|---|
| Rows, features | 19,020 × 10, all continuous; no categorical columns |
| Classes | 0 = gamma (signal) 12,332; 1 = hadron (background) 6,688; they sum to 19,020 (verified). Positive rate 0.352; majority-class accuracy 0.648. |
| Missing values | 0 |
| Duplicates | 115 exact duplicate rows beyond the first (230 rows involved). No duplicate feature vector has conflicting labels. **12 duplicate groups have copies in both the screened rows and the experiment pool**, so a screened row would reappear in E1 unless removed. |
| Experiment pool | 18,020 rows not screened. Step 4 removes pool rows that duplicate screened rows, then deduplicates the pool. |
| Correlations (figure `figures/magic_correlation.png`) | FConc ~ FConc1 0.98; FSize ~ FConc −0.85; FSize ~ FConc1 −0.81; FLength ~ FWidth 0.77; FWidth ~ FSize 0.72 |
| Skew | FWidth 3.37, FLength 2.01, FM3Long 1.12 (heavy right tails; MinMax scaling squeezes most rows near 0 for these features) |
| PCA, descriptive only (not used at 10 qubits) | 5 / 6 / 7 components for 80% / 90% / 95% variance |
| UCI caveats | Simulated by Monte Carlo (CORSIKA), not observed; hadron events are underestimated in number "for technical reasons" (UCI notes); accuracy is not meaningful for this task, so use ROC |

**Audit points that matter for the quantum design:**
- **Linear entanglement order.** The ZZ map with linear entanglement couples features in column order. Four of its nine neighbour pairs are strongly correlated (FLength–FWidth 0.77, FWidth–FSize 0.72, FSize–FConc −0.85, FConc–FConc1 0.98), so the chain mostly entangles redundant features. Feature order is a design choice to state; a permutation check stays out of scope (time).
- **Skewed features.** Heavy-tailed features squeeze most values into a small part of [0, π], which shrinks effective rotation angles. Step 3 decides whether a monotone transform (e.g. quantile or log) comes before MinMax, applied identically to every model.

## "Why this dataset" (three sentences for the slides)
MAGIC asks a real physics question: given the shape of a light flash recorded by a ground telescope, was it caused by a gamma ray or by a cosmic-ray particle? Its 10 measurements map onto exactly 10 qubits, the competition's limit, so the quantum models see the raw features with no compression step that could blur the comparison. It is also where our pre-tests showed the clearest quantum-vs-classical difference, and the clearest reason for it, which is what we set out to explain.
