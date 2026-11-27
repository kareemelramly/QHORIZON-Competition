# Experiment Plan (Step 3, Gate A)
Written 2026-11-27 04:36 EET. **FROZEN at Gate A PASS (2026-11-27 04:44); changes only through the Impact Check (brief §5).**
Hypotheses and predictions live in PREDICTIONS.md (pre-registered 03:36, Revisions 2 and 3). This file says how each one is tested.

## 0. Common protocol (all experiments)
**Data**
- **Source:** MAGIC (UCI 159, PMLB commit 7c1f4bd), SHA-256 checked.
- **Development set (model selection only, never scored here):** the 1000 screened rows, `results/step01_phaseB_subsample_magic.csv`.
- **Experiment pool:** all other rows, minus pool rows that duplicate a screened row, then de-duplicated. 17,906 rows; hadron rate 0.3475, so gamma (the positive class) rate 0.6525 (measured, `results/step03_benchmark.json`).
- **Experiment sample:** N = 1000 rows drawn stratified from the pool with seed 2026. Indices saved by Step 4 to `results/exp_sample_indices.csv`. All of E1 to E6 use these rows.
  - **Why 1000:** at N = 1000 the dev-set paired differences give a Nadeau–Bengio corrected 90% CI half-width of ±0.013 (heis-proj − RBF) and ±0.010 (zz-fid − RBF), measured from `results/step02_dev_folds.csv`. So equivalence at ±0.02 can only be shown if the true difference is under about 0.007. Measured scaling from N = 1000 to 2000 (dev rows duplicated with jitter, timing only): heis-proj 10.7 → 25.0 s per nested fold (×2.3; its quantum part is one circuit per sample), RBF 2.2 → 6.3 s (×2.9). An optional RBF vs heis-proj confirmation at N = 2000 may run after the freeze, labelled as added after the freeze.
- **The raw file is sorted by class** (all 12,332 gammas, then 6,688 hadrons). Every subsample is drawn at random, and every training loop shuffles. Step 4 adds a test.

**Splits:** outer stratified 5-fold × 3 seeds {2026, 2027, 2028}, giving 15 paired folds. Inner stratified 5-fold, seed 5151. The same splits for every model (a split-identity test in Step 4).

**Preprocessing**, fitted on outer-training rows only:
1. Median impute. No-op on MAGIC, kept for safety.
2. QuantileTransformer(output_distribution = "uniform", n_quantiles = 500, set explicitly below the 800 training rows; sklearn's default 1000 would exceed them). Decided on the dev set by the rule fixed at 04:25: mean dev AUC gain +0.0105 (RBF 0.8626 → 0.8740, heis-proj 0.8639 → 0.8735). `results/step03_skew_decision.json`.
3. MinMax to [0, π], clip to [0, π]. Identical features for every model.
- No PCA at 10 qubits.
- **Feature order** for linear or ring couplings is the file's column order: FLength, FWidth, FSize, FConc, FConc1, FAsym, FM3Long, FM3Trans, FAlpha, FDist. It is a stated design choice; a permutation check is out of scope.
- E3 widths below 10 keep the top-n features by univariate |AUC − 0.5|, ranked inside each outer-training fold (pre-registered).

**Hyperparameter search**
- Equal budget of **25 configurations per model**, inner-CV ROC-AUC, inside outer-training rows only.
- Grids are widened beyond the edges hit on the dev set.
- **Every model's selected-value distribution is reported.** **Edge rule (Step 4, applies to every model alike):** if a model selects a grid edge in more than half its outer folds, its grid shifts one decade-step past that edge (still 25 configurations) and that model is rerun; the shift is logged. First applied to RBF in Step 4. The trigger looks only at inner-CV selections, never at outer AUC. Full rule (2026-11-27 05:14): every tuned parameter of every model, at most one shift per parameter, edge hits logged per fold.

| Model | Grid (25) |
|---|---|
| RBF SVM | γ ∈ {0.003, 0.01, 0.03, 0.1, 0.3} × C ∈ {0.1, 1, 10, 100, 1000} (Step 4 impact check: the old grid {0.03 … 3} hit its bottom edge in 15/15 folds) |
| LogReg (reference) | C: 25 log-spaced in [10⁻³, 10³] |
| KNN (reference) | k ∈ {1, 3, …, 49} |
| heis-proj, heis-fid | t ∈ {0.1, 0.2, 0.5, 1, 2} × C ∈ {0.1 … 1000} (heis-fid); heis-proj C ∈ {1 … 10⁴}. **Edge-rule history (Step 7):** first grid t ∈ {0.2 … 4} selected t = 0.2 in 8/15 folds → t shifted one step (0.1 added, 4 dropped); on the second grid C = 1000 was selected in 9/15 folds → heis-proj's C grid shifted one step (10⁴ added, 0.1 dropped; selection unchanged, AUC identical). t = 0.1 is now selected in 15/15 folds: second hit on the same parameter, **reported, not shifted** (cap of one shift). The shifted t grid is shared by every Heisenberg arm (E2a varies only the kernel type). **Configurations explored in total (selection always from 25):** heis-proj 75 (3 grids), RBF 50 (2 grids), LogReg 25, KNN 25, VQC 1. |
| zz-fid, zz-proj, zz-ring, z-only, zz-noquad, zz-fixedpair | s ∈ {0.003, 0.01, 0.03, 0.1, 0.3} × C |
| angle-fid, prod-proj (twin) | s ∈ {0.15, 0.3, 0.6, 1, 1.5} × C (Step 8 edge rule: was {0.3 … 2}; s = 0.3 in 10/15; after the shift s = 0.15 in 11/15, cap reached). zz-ring: C ∈ {1 … 10⁴} (Step 8 edge rule: C = 1000 in 8/15) |
| amplitude-fid (4 qubits), poly-2 twin | C: 25 log-spaced in [10⁻², 10⁴] (no bandwidth parameter) |
| projected kernels | γ = γ₀ = 1/(Var(ϕ)·30) from training rows (Huang et al. 2021 default); not tuned, so not counted |
| VQC (reference) | fixed settings: L = 2, Adam lr 0.01, 5 epochs, batch 32, shuffled; trained on all 800 outer-training rows (the n_sub = 800 subsample option is a no-op at this size); 71 parameters; settings checked before E1 on training loss only (results/step06_vqc_settings_check.json: final loss 0.549 < 0.58, gradient norms mean 0.127, min 0.054). **One fixed setting vs 25 for every other model: no VQC comparison is budget-matched, and the report says so wherever the VQC appears** (60 rotation + 10 readout weights + 1 bias); readout Σwᵢ⟨Zᵢ⟩ + b |

**Metrics, per fold:**
- **Quality:** ROC-AUC (primary); partial AUC over FPR 0 to 0.1 (McClish-standardised); accuracy, balanced accuracy, F1, sensitivity and specificity at each model's default threshold, labelled 'default threshold' (they compare thresholds as much as models); model comparisons at a threshold use matched FPR.
- **Low false-positive point:** TPR at FPR 0.05 and 0.10, read from scores pooled over the 5 folds of each seed.
- **Cost:** training time; parameter count (SVM: support vectors; VQC: 71); circuit cost (qubits, depth, gates, two-qubit gates, from qml.specs).
- **Positive class: gamma = 1 everywhere** (UCI convention; Gate A). Labels are recoded once at load time (PMLB has hadron = 1). Sensitivity is the gamma acceptance rate, specificity the hadron rejection rate, FPR the fraction of hadrons accepted as gammas, and F1 is for the gamma class. A unit test checks that AUC with gamma positive equals AUC computed from the original labels with negated scores. Earlier numbers in this repo (Steps 1 and 2) are ROC-AUC, which the recoding does not change.

**Statistics**
- **Paired fold differences:** Nadeau–Bengio corrected t, 90% CI (primary readout).
- **Also reported:** Wilcoxon signed-rank (TR-E3); TOST ±0.02 (secondary); the smallest supported margin.
- **Reporting:** mean ± std over 15 folds. Every "better or worse" claim is backed by a test or labelled "not significant".

**Scope of 'training rows only' (Gate B audit):** at the outer level, nothing fitted ever sees test rows (tested by perturbation for every model family). Inside the inner tuning CV, preprocessing is fitted once on all outer-training rows (every model alike; measured effect on RBF −0.0013 AUC, Step 4). Quantum-specific fits are inner-fold-clean since Step 6: the projected kernel's γ and the PSD clipping of noisy fidelity Grams are recomputed from inner-training rows only. The quantile transform was chosen on the development set using RBF and heis-proj only, then applied to every model. The KNN grid tops out at k = 49 (selected 43–49 in 7/15 folds, edge in 2/15): below the edge-rule trigger, reported as is. Shot noise is seeded per fold, scale and role (training-data fingerprint), so noise is not aligned across folds. Cached results are reused only when a key over model settings, seeds, preprocessing and the package-source hash matches.

**Engineering**
- Results are cached to `results/<exp>_*.csv`. `RECOMPUTE` has three tiers (Step 9 review, TR-P1): `off` (default) reads the caches and checks them against a checksum manifest; `headline` recomputes E1 (RBF vs heis-proj, 15 folds) and the smoke run, target ≤ 60 min (workspace fit time 3.8 min; laptop timing in Step 12); `all` recomputes everything (≈ 3.5 h on 2 cores, documented).
- One command per experiment; seeds and versions are logged to `*_env.json`.
- n_qubits ≤ 10 is asserted at construction.
- **Jobs run one at a time.** Running two simulator jobs together on the 2-core machine slowed a VQC epoch 30-fold (372 s vs 11.8 s).

## 1. Micro-benchmark (measured on the dev set, file time 04:31; `scripts/step03_benchmark.py`, `results/step03_benchmark.json`)
**Nested outer fold, N = 1000 (800 train), 25 configurations:**

| Model | Seconds |
|---|---|
| RBF | 2.3 |
| LogReg | 0.8 |
| KNN | 0.7 |
| heis-proj | 12.4 |
| heis-fid | 12.2 |
| zz-fid | 4.5 |
| zz-proj | 4.2 |
| angle-fid | 2.6 |

**Other measurements:**
- **Route agreement**, statevector vs compute-uncompute, 5×5 block: ZZ 1.6e-15, Heisenberg 4.4e-16.
- **VQC:** one epoch at 10 qubits (lightning.qubit, adjoint, 800 rows) takes 11.8 s when run alone.
- **Kernel alignment:** one gradient step on 150 rows (trainable ZZ, backprop) takes 0.97 s.
- **Circuit cost at 10 qubits:**

  | Circuit | Gates | Two-qubit gates | Depth |
  |---|---|---|---|
  | ZZ compute-uncompute | 188 | 72 | 74 |
  | Heisenberg compute-uncompute | 200 | 180 | 182 |
  | Angle compute-uncompute | 20 | 0 | 2 |
  | Heisenberg, single circuit (projected) | 100 | 90 | 91 |
  | ZZ, single circuit (projected) | 94 | 36 | 37 |

**Budget, estimated from the above × 15 folds:**

| Experiment | Estimate |
|---|---|
| E1 | 4.1 min for the kernels and classical models; VQC 5 × 11.8 s × 15 = 14.8 min; total ≈ 19 min |
| E2 | ≈ 46 s per fold for 11 models ≈ 11.5 min |
| E3 | 4 new widths × ≈ 12 s × 15 ≈ 12 min |
| E4 | alignment: 30 steps × 1 s × 5 folds ≈ 2.5 min; shots: ≈ 3 min |
| E6 | ≈ 2 min |
| **Total** | **≈ 50 min planned; measured ≈ 3.5 h through Step 9 and ≈ 4.4 h with Step 10, ≈ 4.8 h with the Step 11 stability seed** (E4 shots 24 min, trainable kernel 21 min because gradients are finite differences over 60 parameters, E6 1 min, diagnostics and retest 9 min) on 2 cores, after edge-rule reruns and review diagnostics. The notebook reads cached results; RECOMPUTE tiers in §0 |

The judges' notebook reads cached CSVs; Run All is ≤ 15 minutes with RECOMPUTE off.

## 2. Experiments

### E1: main comparison (Step 7) → H1, H1′(a, c), P5
- **Factor:** model (one classical vs one quantum).
- **Levels:** **RBF SVM** vs **heis-proj** (10 qubits). Reference rows, outside the head-to-head: LogReg, KNN, VQC (fixed settings, no significance claim, loss curve shown).
- **Fixed:** data, splits, preprocessing, the 25-configuration budget.
- **Outputs:** table of all metrics, mean ± std; aggregated confusion matrices; ROC curves with the low-FPR region marked; selected-hyperparameter distributions; VQC loss curves.
- **Figure:** `figures/e1_auc_paired.png`, AUC per model with 15 paired fold lines; a ROC inset for FPR 0 to 0.2.
- **Report sentence:** "On 15 paired folds, the 10-qubit projected quantum kernel and a tuned RBF kernel differ by Δ AUC [90% CI a, b]; at a 5% hadron contamination rate the gamma acceptance rates are x and y."

### E2: encoding and kernel-type ablation (Step 8) → H2(a–c, f, g), D4 and D5 on the pool
**One factor at a time**, each against a named reference arm. All arms are 10 qubits on all 10 features. Paired circuit printouts show that only the tested factor differs.

| Sub-experiment | Factor varied | Reference arm | Other levels | Held fixed |
|---|---|---|---|---|
| E2a | kernel type | heis-proj | heis-fid | Heisenberg encoding, t grid. The projected arm adds a classical γ (by the γ₀ rule, untuned); that is part of what "kernel type" means; budgets are equal in configurations. |
| E2b | encoding, projected kernel | heis-proj | zz-proj; prod-proj (product twin: RY(xᵢ), the same 30 Pauli features, here (sin xᵢ, 0, cos xᵢ), and the same RBF step) | projected kernel, γ₀ rule |
| E2c | encoding, fidelity kernel | zz-fid | angle-fid; heis-fid (reused from E2a) | fidelity kernel, 10 qubits, 10 features |
| E2d | entanglement in ZZ | zz-fid (linear) | zz-ring; z-only (H and P(2s·xᵢ), reps 2, no pair gates) | ZZ single-qubit layer, s grid |
| E2e | ZZ pair term | zz-fid | zz-noquad; zz-fixedpair | ZZ map otherwise |
| E2f | input scale | zz-fid tuned; angle-fid tuned | the same at fixed s = 1 (C tuned, 5 configurations) | map, quantile pipeline |
| E2g | arbitrary draws inside the headline model (sensitivity, not tuning) | heis-proj (rotation seed 2026, file column order) | rotation seeds 7 and 99; one random column permutation (seed 11) | everything else; seed 2026 folds only (5 folds); the headline never changes, whatever E2g shows |

- **Amplitude encoding is a test, not an experiment** (Gate A). Amplitude-fid on 4 qubits (10 features L2-normalised, padded to 16; a zero vector gets 1e-9 on its first entry) is checked against its classical twin, SVC(poly, degree 2, coef0 0), on the same features (TR-B3, TR-T8). Including it in E2c would change width and information together. One report sentence explains why such models do poorly (normalising discards each vector's length; Bowles et al. 2024 found amplitude-encoded models the worst performers).
- **Diagnostic (Step 7 review):** heis-proj at fixed t ∈ {0.01, 0.03, 0.05, 0.1}, C tuned, 15 folds, g at each t; classical control `HeisLinearControl` (A·x, A = Jacobian of the Pauli features at t = 0, same γ₀ step and C grid). Tests whether the small-t limit is a classical RBF with metric AᵀA (PREDICTIONS.md D7).
- **Also:** Huang et al.'s geometric difference g_gen(K_Q vs K_RBF), traces normalised to N, at the largest λ with g_tra < 0.045, reported against √N, for heis-proj (E1) and each E2 arm (analysis only, no new runs); Gram geometry d(G|G_RBF) on every fold; angle vs RBF Gram correlation at matched γ (H2(f)); circuit cost per configuration next to AUC.
- **Note on E2f:** it compares a fixed scale with a tuned one, so it is a mechanism experiment and never a headline. The Phase B figure (−0.107) was measured under the min-max pipeline. Under the quantile pipeline "s = 1" means something different, so E2f re-measures it and the report uses only the new number.
- **Figure:** `figures/e2_ablation.png`, ΔAUC vs heis-proj with 90% CIs, grouped by sub-experiment, two-qubit gate count on a second panel (not a second axis).
- **Report sentence:** "Changing the encoding or the kernel type moved AUC by at most …; the entangling term changed the kernel (Gram correlation …) but not the AUC, and the Heisenberg dynamics added [nothing / x] over the product twin."

### E3: width sweep and concentration (Step 9) → H3(a–g)
- **Design:** a factorial, width n ∈ {2, 4, 6, 8, 10} × scale (default, tuned) × kernel type × shots (exact, 1000), reported as main effects and interactions, not as "one factor".
- **Grid rule (Step 8 review, fixed before E3):** at width n, s and t grids are multiplied by √(10/n) and the RBF γ grid by 10/n; C grids as at n = 10 (zz-fid 0.1 to 10³, heis-proj 1 to 10⁴); 25 configurations each; edge rule applies per width.
- **Shots arms:** zz-fid tuned (n = 2 to 10) and heis-proj tuned (n = 4 to 10) at 1000 shots per circuit, tuned under noise.
- **Width claim:** made from the concentration metrics, not from AUC. Fewer features also means less information, so AUC at small n is judged only against RBF on the same n features.
- **Features:** n features on n qubits for every encoding, chosen by the pre-registered rule. heis-proj runs at n ∈ {4, 6, 8, 10} only: a 2-qubit Heisenberg ring is degenerate (both bonds act on the same pair, so only x₀ + x₁ enters the state; verified numerically at Gate A).
- **Models at each n:** zz-fid at s = 1 (C tuned), zz-fid tuned, heis-proj tuned (n ≥ 4), RBF tuned. All use the same n features. n = 10 reuses E1 and E2 folds.
- **Concentration:** mean and variance of off-diagonal K, for zz-fid at s = 1 and at the selected s, heis-fid at t = 1, and heis-proj at t = 1:
  - exactly;
  - at **1000 shots per circuit for both kernel types.**
    - Fidelity: Binomial(1000, K)/1000 per entry.
    - Projected: each Pauli expectation from 1000 shots per basis.
    - The exact comparison alone would favour projected by construction.
- **Also:** shots needed for 10% relative SE, (1 − K̄)/(0.01·K̄), at default and tuned scale; selected s against n.
- **Figure:** `figures/e3_width.png`, a panel each for AUC gap vs n, off-diagonal mean vs n (log scale; exact and 1000-shot), and selected s vs n.
- **Report sentence:** "From 2 to 10 qubits the default-scale entangled kernel's off-diagonal values fell from … to …, and its shortfall grew from … to …; tuning the input scale removed it at every width."

### E4: trainable kernel and shots (Step 10) → H4(a, b), H4(b′–h)
Scope after the Step 9 review (REVIEWER_NOTES Step 9 round 1; PLAN_CHANGELOG):
1. **Trainable kernel**, unchanged: ZZ with a trainable Rot layer per rep (60 parameters, zero init = fixed ZZ), s at the fold's tuned value (same inner CV as zz-fid, same inner seed), kernel-target alignment (class-balanced target, as in the PennyLane tutorial; centred alignment reported as a diagnostic), Adam lr 0.05, 30 steps, random stratified 150-row subsample of outer-train, then SVM on all outer-train rows with C tuned. 5 folds (seed 2026), compared with fixed zz-fid on the same folds. Corrected CI only; negative-result note. Test folds never enter alignment training (the subsample is drawn from outer-train rows inside fit).
2. **Shots, reduced to the new level**: n = 10, zz-fid and heis-proj tuned under noise at 100 shots per circuit, 15 folds. The 1000-shot rows of E3 are re-run under the name e4 only to log clipping diagnostics (they must reproduce E3's AUC: reproducibility check). Equal-total-shots arms: fidelity at 7 shots per circuit (same total as projected at 1000: 2,400 × 1000 = 2.4e6 ≈ 319,600 × 7.5) and projected at 133,000 shots (same total as fidelity at 1000: 3.2e8). Shot noise enters training and test×train entries. Reported per fold: minimum eigenvalue of the raw noisy training Gram, number of negative eigenvalues, clipped Frobenius fraction.
3. **Checks (labelled diagnostics)**: spectral truncation of the exact Gram (keep λ > 2σ√N), noise-vs-exact spectrum, kernel vs distance at n = 2 (aliasing), linearisation error and t*·‖A‖ against n, rotation-seed control at matched t = 0.05.
4. Depolarizing part CUT (Step 0).
- **Figures:** `figures/e4_shots.png`, `figures/e4_alignment.png`, `figures/controls_side_by_side.png`.
- **Report sentence:** "At 1000 shots per circuit the projected kernel lost … AUC using 3N circuits; the fidelity kernel lost … using N(N−1)/2."

### E6: quantum-kernel clustering (Step 10 part 4) → H6(a, b). First item cut if behind (Gate A).
- **Factor:** Gram matrix used by spectral clustering (affinity = precomputed, 2 clusters).
- **Levels:** heis-proj, zz-fid tuned, zz-fid at s = 1, RBF tuned; plus k-means on the features.
- **Protocol:** clustering is fitted on each outer-training set without labels (15 folds). Labels are used only for scoring: ARI and NMI.
- **Condition:** H6(a) counts only if RBF's ARI > 0.1.
- **Figure:** `figures/e6_ari.png`.
- **Report sentence:** "Unsupervised, the quantum Gram matrices gave ARI …, against … for RBF; the concentrated default-scale kernel gave …"

### E5: learning curve. CUT (kit v3 launch).

## 3. Rubric map
| Rubric line | Where it is earned |
|---|---|
| Working and reproducible (20) | Step 4 harness and tests; cached CSVs plus RECOMPUTE; pinned environment (Python 3.11); `scripts/setup_env.bat`; Gate B and Gate D audits; Run All ≤ 15 min |
| Quantum design justified (20) | Step 5 module; dev-set selection with a pre-registered rule; E2 (encoding, kernel type, entanglement); circuit costs; the plain-language SWAP reading; the VQC training setup |
| Fair comparison (20, tiebreaker 1) | Identical splits, features and 25-configuration budgets; disjoint dev set and pool; CI primary; grid-edge flags; the untuned VQC labelled and excluded from tests |
| Depth of insight (15, tiebreaker 2) | E2 (entanglement present but unused?; product twin answers Bowles' question), E3 (concentration with width, shot-matched), E4 (shot cost O(N) vs O(N²)), E6, the Yu et al. test, the failed gap rule reported |
| Code and report (10) | Sources in code comments; AI use from the logs; ≤ 4 pages |
| Presentation: problem and approach (4) | "Why this dataset" text; SWAP reading |
| Presentation: results (4) | E1 CI sentence and figure |
| Presentation: timing (3) | Step 14 timed script |
| Presentation: questions (4) | Derivation checklist; must-have answers |

**Levels:**
- **Bronze:** Step 6 (a smoke run of RBF and heis-proj end to end).
- **Silver:** Step 7 (E1 with justified design).
- **Gold:** Steps 8 to 9 (E2 encodings and circuits, E3 "what changes the results and why").

## 4. Cut list (Gate A order)
1. E5 learning curve (cut).
2. Depolarizing noise (cut).
3. E6 clustering.
4. E4 trainable kernel.
5. VQC reduced to one seed, 5 folds, disclosed. **Never removed:** TR-V1 and TR-V2 are MUST, and only SHOULD items may be cut.
6. Amplitude row: already reduced to a test at Gate A; the TR-T8 test stays.
7. E3 on seed 2026 only.
8. E4 shots, last, because the shot story is part of the concentration mechanism.

Never cut: any Gate, E1 (Step 7), Steps 12, 13 and 15, the VQC (shrink only), the amplitude test.
