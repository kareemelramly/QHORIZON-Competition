# Findings (Gate C)

Frozen at Step 11. Every number below is rendered from `results/findings_numbers.csv` (key, value, comparator, source file, selector) by `scripts/render_findings.py`, and `tests/test_findings_numbers.py` fails if this file and a fresh render differ. Edit `report/FINDINGS.tmpl.md`, never this file.

**Conventions.** Δ is ROC-AUC difference, "A minus B", with the comparator named every time. Intervals are 90% Nadeau–Bengio corrected CIs over 15 paired outer folds (5-fold × seeds 2026 to 2028) unless the fold count is stated. All results are exact statevector simulation unless "shots" is stated. 1000 MAGIC rows, 10 features, 10 qubits unless a width is given.

## 1. Answer in brief (where quantum helps, where it struggles, why)

On MAGIC, no quantum model beat a tuned classical RBF kernel. The headline quantum kernel (Heisenberg encoding, projected kernel) is equivalent to RBF within ±0.02 AUC (heis-proj minus RBF −0.0041 [−0.0147, +0.0064]). Why: at the scales that tuning selects, the quantum kernels are matched in AUC by classical Gaussian kernels whose metric is read once from the circuit. zz-fid is reproduced by an RBF with its quantum Fisher metric (+0.0006); heis-proj is reproduced in its best regime (t ≤ 0.05) by an RBF on a fixed linear projection (−0.0007 at t = 0.05). At the headline t = 0.1 the classical control does slightly better (+0.0086 [+0.0003, +0.0168]). Once the scale was tuned, no change of entanglement, 10-qubit encoding or kernel type moved AUC by more than 0.01 (point estimates); the 4-qubit amplitude kernel, a degree-2 polynomial kernel in disguise, is lower (−0.033 vs RBF). Removing the entangling gates never hurt: the unentangled ZZ map was slightly ahead on both fold sets (+0.008, CI includes 0; Wilcoxon p = 0.015, nominal; +0.007 on the 5-fold re-partition), not claimed as significant. Quantum kernels struggle in two places: at default scale (ZZ at s = 1 minus tuned ZZ: −0.168) and under shot noise (about 0.03 AUC at 1000 shots). The one design gain is cost, and only among quantum kernels: the projected kernel needs about 133 times fewer training circuits than compute-uncompute fidelity estimation; exact RBF needs no shots and beats both noisy kernels.

## 2. Findings by hypothesis

### H1 (E1): a tuned quantum kernel learns nothing here that tuned RBF does not
- **Prediction (agent):** the 90% CI of heis-proj minus RBF lies inside ±0.02; the VQC scores at least 0.02 below the kernel model.
- **Result:** ROC-AUC RBF 0.9079, heis-proj 0.9038, LogReg 0.8749, KNN 0.8676, VQC 0.7827. heis-proj minus RBF −0.0041 [−0.0147, +0.0064]. On the first, pre-shift t grid it was −0.0275 [−0.0407, −0.0142]. Partial AUC (FPR ≤ 0.1), heis-proj minus RBF −0.0165 [−0.0473, +0.0142]. TPR at FPR 0.05: RBF 0.505, heis-proj 0.482. Huang geometric difference g_gen median 3.99 against √N = 28.3. VQC minus heis-proj −0.121 [−0.153, −0.090].
- **Verdict:** confirmed: equivalent within ±0.02, not better at the low-FPR operating point the problem cares about. The VQC claim holds descriptively (one fixed setting against 25 configurations, so not budget-matched).
- **Mechanism (evidence):** both quantum kernels are classical Gaussians in disguise.
  - zz-fid matches an RBF that uses the circuit's quantum Fisher metric, F, measured from the statevector: classical control minus quantum +0.0006 [−0.0042, +0.0054].
  - heis-proj at small t is an RBF on the fixed projection A·x (A = 30 × 10 Jacobian of the Pauli features), with t acting as the bandwidth: control minus quantum at t = 0.05 −0.0007 [−0.0055, +0.0040].
  - g_gen far below √N says RBF can in principle match heis-proj on any labelling.
- **Limitations:**
  - heis-proj sits at its t-grid bottom edge in 15/15 folds after the one allowed shift, so equivalence is shown for a possibly under-tuned model.
  - Post hoc, fixed t = 0.05 gives 0.9112 (minus RBF +0.0033 [−0.0078, +0.0144]). That is the best of four t values chosen on test folds, so it is optimistic.
  - The verdict depended on the grid (first grid: significantly worse).

### H2 (E2): structure matters only through bandwidth
- **Predictions:** tuned ZZ vs angle within 0.02; ZZ at s = 1 trails by > 0.05; ring vs linear < 0.01; amplitude kernel equals its degree-2 polynomial twin within 0.005; VQC with and without entanglement within 0.02; heis-proj vs its unentangled product twin within 0.01.
- **Result (vs zz-fid unless stated):**
  - **Entanglement and encoding:** z-only (no entanglement) +0.0080 [−0.0018, +0.0177]; angle-fid +0.0022 [−0.0051, +0.0094]; ring −0.0030 [−0.0096, +0.0037].
  - **Pair term:** pair term without s² −0.0001 [−0.0020, +0.0018]; pair term fixed to a constant +0.0060 [−0.0051, +0.0172].
  - **Default scale:** ZZ at s = 1 −0.168 [−0.211, −0.124].
  - **Projected vs product twin:** prod-proj minus heis-proj +0.0036 [−0.0078, +0.0151].
  - **Fidelity vs projected:** heis-fid minus heis-proj +0.0030 [−0.0030, +0.0091].
  - **Amplitude vs its classical twin:** maximum per-fold |Δ| 0.00011.
  - **VQC:** without entanglement minus with entanglement +0.081 [+0.051, +0.111] (seed 2026, 5 folds).
- **Verdict:** confirmed for every kernel prediction. Refuted for the VQC: removing entanglement helped.
- **Mechanism (evidence):**
  - At tuned scale every fidelity kernel is a Gaussian with a circuit-set metric (H1 controls). The data-dependent entangling term is present in the Gram matrix but does not change the decision function.
  - The amplitude kernel is the polynomial kernel exactly.
  - The entangled VQC underfits: its final training loss is 0.545, against 0.486 without CNOTs and 0.645 for a constant model. This is trainability, not inductive bias.
- **Limitations:** VQC at one seed and one setting. Rotation seed of the Heisenberg encoding: seed 99 minus default −0.0119 [−0.0227, −0.0010] (5 folds), not explained by the linear limit at t = 0.1; at t = 0.05 the control is inconclusive (seed spread 0.8935 to 0.9098 on one C grid, 0.9037 to 0.9081 on the next, both C-edge-bound).

### H3 (E3): concentration grows with width and explains the default-scale failure
- **Prediction:** at s = 1 the ZZ kernel concentrates geometrically with n, and its shortfall against RBF grows with n.
- **Result:**
  - **Concentration:** mean off-diagonal ZZ kernel value at s = 1 is 0.304 at n = 2 and 0.0018 at n = 10.
  - **Shortfall at s = 1:** ZZ minus RBF on the same features is −0.134 at n = 2, −0.179 at n = 4 and −0.174 at n = 10.
  - **Tuned:** ZZ minus RBF stays within 0.01 at every width (largest gap −0.0084 [−0.0199, +0.0031] at n = 6); heis-proj minus RBF ranges from −0.0063 (n = 4) to +0.0004 (n = 8).
- **Verdict:**
  - Concentration grows geometrically: confirmed.
  - Concentration explains the failure: refuted. The shortfall is already present at n = 2, where the kernel is not concentrated.
- **Mechanism (evidence):** the default-scale ZZ kernel fails by bandwidth and aliasing.
  - Its pair angle reaches about 20 rad and wraps around, so similarity is periodic in distance.
  - At n = 2 the mean kernel value falls from 0.50 to 0.25 with distance, then rises again to 0.33. At the tuned scale it falls monotonically.
  - Concentration is how the same too-narrow kernel looks at large n.
- **Limitations:**
  - Five widths cannot establish a trend statistically.
  - heis-proj wanted a smaller t at smaller widths, the opposite of the √(10/n) grid rule. The selected t sits at the grid bottom in 15, 15 and 13 of 15 folds (n = 4, 6, 8), so the optimum is only bounded.
  - At n = 4 RBF also chose its widest γ (9/15), so the data want a wide kernel there. At n = 6 and 8 RBF did not, and the cause is unexplained. The linearisation error is width-independent (0.725 at n = 4, 0.709 at n = 10).

### H4 (E4): neither training the embedding nor finite shots is what limits the kernel
- **Predictions:** the trained kernel gains ≤ 0.01; tuned ZZ loses < 0.01 at 1000 shots and < 0.03 at 100.
- **Result (shots, tuned under noise, vs the same kernel's exact version):**
  - **zz-fid:** 1000 shots −0.028 [−0.044, −0.012]; 100 shots −0.040 [−0.062, −0.017].
  - **heis-proj:** 1000 shots −0.031 [−0.049, −0.013]; 100 shots −0.045 [−0.069, −0.020].
  - **Against exact RBF:** zz-fid at 1000 shots −0.034 [−0.051, −0.018]; heis-proj at 1000 shots −0.035 [−0.055, −0.016].
  - **Trained kernel:** minus fixed zz-fid +0.0004 [−0.0155, +0.0163] (5 folds).
- **Verdict:** training: confirmed (no gain). Shots: refuted. Finite shots are the main cost found in this study.
- **Mechanism (evidence, post-hoc check):** shot noise limits how fine a kernel can be.
  - At 1000 shots, only about 16 of the 800 eigen-directions of the Gram matrix at the best exact scale rise above the noise (noise norm 0.70). Truncating the exact Gram there gives 0.8598, against 0.8536 for the noisy Gram at that scale and 0.9015 exact.
  - So tuning retreats to a coarser kernel (s 0.03 → 0.1). The retreat costs 0.020 AUC; residual noise costs 0.0075.
  - Per-entry error is the wrong yardstick: 37 shots give 10% relative error per entry, yet 1000 shots still cost about 0.03, because what matters is how many Gram directions stay above the noise.
- **Cost:**
  - **Circuit count:** the projected kernel needs 133 times fewer training circuits than compute-uncompute fidelity (160 times with test rows).
  - **Equal total shots:** fidelity at 7 shots per circuit minus projected at 1000 = −0.041 [−0.066, −0.015]; fidelity at 1000 minus projected at 133,000 = −0.031 [−0.048, −0.013]. At 133,000 shots per basis the projected kernel is back at its exact AUC.
  - Neither noisy kernel reaches exact RBF, which needs no shots. The cheapest quantum kernel is also the one closest to a classical model (H1 mechanism).
- **Trainable kernel wording:** kernel alignment rose from 0.0078 to 0.0380 in 30 steps without converging, yet AUC changed by +0.0004. With 5 folds the CI is wider than any plausible gain, so this bounds a short training run, not the method. Training narrowed the kernel (mean off-diagonal 0.82 → 0.64), toward the fine-scale regime that shot noise penalises. That a trained kernel would cost more shots to use is an inference, not measured.
- **Limitations:**
  - Independent Pauli estimates per qubit. On hardware they are correlated within a basis; the marginal variances and circuit count are the same.
  - Fidelity is costed with compute-uncompute only.
  - Trainable kernel: 5 folds, 30 steps, finite-difference gradients.

### H6 (E6): concentration hurts unsupervised use
- **Result:** spectral clustering ARI against the class label: RBF 0.0008, heis-proj −0.0012, zz-fid tuned 0.0028, zz-fid s = 1 −0.0057, k-means 0.0006.
- **Verdict:** uninformative. RBF ARI is below the pre-registered 0.1 condition. Reported under limitations: unsupervised spectral clustering separated no class with any kernel, so H6 says nothing on MAGIC.

## 3. Stability: a re-partition with one extra outer seed (2029, 5 folds)
Same 1000 rows, new partitions, final grids. This is a re-partition, not a replication: it reuses the rows of the main run, so agreement is expected and correlated with it. Flip criteria fixed before the run (PREDICTIONS.md Revision 8): sign reversal of a 15-fold Δ whose CI excluded 0; |Δ| > 0.025 for a "within ±0.01 or ±0.02" claim; a shot loss ≥ 0.02 shrinking below 0.005. Flips: 0 of 20. Flips test for reversal, not re-confirmation: with 5 folds most intervals are wider, and the headline interval on seed 2029 (heis-proj vs RBF, first row) exceeds ±0.02, so equivalence is not re-confirmed there.

| Check | Kind | Δ, 15 folds [90% CI] | Δ, seed 2029, 5 folds [90% CI] | Flip? |
|---|---|---|---|---|
| heis-proj vs RBF (E1) | equiv | −0.0041 [−0.0147, +0.0064] | −0.0010 [−0.0252, +0.0231] | no |
| RBF vs LogReg (E1) | sign | +0.0330 [+0.0147, +0.0513] | +0.0327 [+0.0045, +0.0608] | no |
| VQC vs heis-proj (E1) | sign | −0.1211 [−0.1526, −0.0896] | −0.1117 [−0.1771, −0.0463] | no |
| zz-fid vs RBF (E2) | equiv | −0.0065 [−0.0184, +0.0055] | −0.0016 [−0.0181, +0.0148] | no |
| z-only vs zz-fid (E2) | equiv | +0.0080 [−0.0018, +0.0177] | +0.0072 [+0.0007, +0.0137] | no |
| angle-fid vs zz-fid (E2) | equiv | +0.0022 [−0.0051, +0.0094] | +0.0002 [−0.0107, +0.0112] | no |
| prod-proj vs heis-proj (E2) | equiv | +0.0036 [−0.0078, +0.0151] | +0.0050 [−0.0105, +0.0205] | no |
| heis-fid vs heis-proj (E2) | equiv | +0.0030 [−0.0030, +0.0091] | +0.0025 [−0.0096, +0.0147] | no |
| zz-fid s=1 vs zz-fid (E2) | sign | −0.1677 [−0.2113, −0.1240] | −0.1768 [−0.2287, −0.1249] | no |
| amplitude vs poly-2 twin (E2) | equiv | −0.0000 [−0.0001, +0.0000] | +0.0000 [+0.0000, +0.0000] | no |
| Fisher control vs zz-fid | equiv | +0.0006 [−0.0042, +0.0054] | −0.0004 [−0.0046, +0.0038] | no |
| A·x control vs heis-proj, t = 0.05 | equiv | −0.0007 [−0.0055, +0.0040] | −0.0028 [−0.0136, +0.0079] | no |
| zz-fid s=1 vs RBF, n = 2 (E3) | sign | −0.1344 [−0.1671, −0.1017] | −0.1314 [−0.1790, −0.0839] | no |
| zz-fid vs RBF, n = 2 (E3) | equiv | −0.0017 [−0.0087, +0.0054] | +0.0007 [−0.0078, +0.0093] | no |
| zz-fid s=1 vs RBF, n = 6 (E3) | sign | −0.1501 [−0.1738, −0.1263] | −0.1602 [−0.2051, −0.1153] | no |
| zz-fid vs RBF, n = 6 (E3) | equiv | −0.0084 [−0.0199, +0.0031] | −0.0064 [−0.0181, +0.0053] | no |
| zz-fid 1000 shots vs exact (E4) | shots | −0.0279 [−0.0437, −0.0120] | −0.0359 [−0.0551, −0.0167] | no |
| heis-proj 1000 shots vs exact (E4) | shots | −0.0312 [−0.0490, −0.0135] | −0.0277 [−0.0523, −0.0031] | no |
| zz-fid 100 shots vs exact (E4) | shots | −0.0395 [−0.0623, −0.0168] | −0.0445 [−0.0753, −0.0138] | no |
| heis-proj 100 shots vs exact (E4) | shots | −0.0448 [−0.0694, −0.0201] | −0.0574 [−0.0883, −0.0266] | no |

## 4. Prediction scoreboard
Every pre-registered prediction, scored as written. Rule (strict, adopted at Gate C on review; the lenient rule had not been pre-registered): a "within ±X" prediction is Confirmed if the 90% CI lies inside ±X, Inconclusive if only the point estimate does, Refuted if the point estimate is outside. Nine predictions were Confirmed under the earlier point-estimate rule and are Inconclusive under this one (marked "lenient: Confirmed"); the lenient tally was Confirmed 45, Refuted 21, Inconclusive 4, Uninformative 4.

**Blind vs already-seen** (classification written in PREDICTIONS.md before E1, "Blind or nearly blind" and the pilot-evidence table; the H4 family counts as blind because no E4 data existed). Blind (H1(b), H2(c, d, e), all H4 and Rev. H4 rows, H6(a), P5): 19 predictions, 8 Confirmed, 6 Refuted, 4 Inconclusive, 1 Uninformative. Already seen in the pilot (H1(a), H2(a), H2(b), H3(a), H3(b), H3(c1), H3(c2), H3(d), H6(b)): 9 predictions, 6 Confirmed, 2 Refuted, 1 Uninformative. The remaining 46 (D-series, reviewer and revision rows) were written mid-study and are not classified. Evidence is in the PREDICTIONS.md outcome tables (Steps 7 to 11) and the keys above. Tally: Confirmed 36, Refuted 21, Inconclusive 13, Uninformative 4 (total 74).

| ID | Author | Prediction (short) | Verdict | Note |
|---|---|---|---|---|
| H1(a) | Agent | Tuned ZZ vs RBF: CI inside ±0.02 | Confirmed | tested in E2 after the headline switched to heis-proj by the pre-registered rule |
| H1′(a) | Agent | heis-proj vs RBF: CI inside ±0.02 | Confirmed | final grid only; grid 1 significantly worse |
| H1(b) | Agent | VQC ≥ 0.02 below the kernel model | Confirmed | descriptive; not budget-matched |
| H1′(c) | Reviewer + agent | heis-proj not better at matched FPR or in pAUC | Confirmed | |
| H1′(d) | Agent | g_gen median < √N/4 | Confirmed | |
| P5 | Agent | Dev-set gap does not grow in E1 | Inconclusive | point estimate moved the wrong way; CI includes 0 |
| H2(a) | Agent | Tuned ZZ vs angle within 0.02 | Confirmed | |
| H2(b) | Agent | ZZ at s = 1 trails angle by > 0.05 | Confirmed | |
| H2(c) | Agent | Ring vs linear < 0.01 | Confirmed | |
| H2(d) | Agent | Amplitude = poly-2 twin within 0.005 | Confirmed | |
| H2(e) | Agent | VQC with vs without entanglement < 0.02 | Refuted | entanglement-free VQC better |
| H2(f) | Agent | Angle Gram ≈ RBF Gram (corr > 0.98) | Confirmed | |
| H2(g) | Agent | heis-proj vs product twin < 0.01 | Inconclusive | CI [−0.0078, +0.0151] crosses 0.01; lenient: Confirmed |
| H2(h) | Agent | Rotation seed / permutation change < 0.013 | Inconclusive | rot99 CI [−0.0227, −0.0010] crosses 0.013; lenient: Confirmed |
| H3(a) | Agent | s = 1 concentration geometric in n | Confirmed | |
| H3(b) | Agent | s = 1 shortfall grows with n (ρ > 0.8) | Refuted | flat from n = 2 |
| H3(c1) | Agent | Tuned s falls with n | Refuted | true for n ≥ 4, not from n = 2 |
| H3(c2) | Agent | Tuned ZZ within 0.02 of RBF at every n | Confirmed | |
| H3(d) | Agent | > 10⁴ shots for 10% SE at s = 1, n = 10 | Confirmed | |
| H3(e) | Agent | < 10³ shots at tuned scale | Confirmed | the yardstick understates shots needed (H4) |
| H3(f) | Agent | Tuned ZZ scale ∝ 1/√n | Confirmed | n ≥ 4; partly set by the grid rule |
| H3(g) | Reviewer | Projected kernel concentrates more slowly; advantage shrinks under shots | Confirmed | |
| H3(h) | Reviewer | heis-proj loses > 0.01 at 1000 shots; t rises | Confirmed | |
| H3(h′) | Agent | zz-fid loses < 0.01 at 1000 shots | Refuted | |
| H3(i) | Agent | Scaled grids: no arm at an edge in > half the folds | Refuted | 9 arms fired the edge rule |
| Grid rule √(10/n) | Reviewer | Scale grids transfer across widths | Refuted | held for fidelity kernels, failed for heis-proj |
| H4(a) | Agent | Trained kernel gain ≤ 0.01 | Inconclusive | CI upper +0.0163; lenient: Confirmed |
| H4(b) | Agent | Tuned ZZ loses < 0.01 (1000) and < 0.03 (100 shots) | Refuted | |
| H4(b′) | Reviewer | 100 shots lose clearly more than 1000 | Inconclusive | right direction, CI includes 0 |
| H4(b″) zz | Agent | zz-fid ≈ −0.07 at 100 shots | Refuted | −0.040 |
| H4(b″) heis | Agent | heis-proj ≈ −0.06 (−0.03 to −0.11) at 100 shots | Confirmed | low end |
| H4(c) | Reviewer + agent | heis-proj t rises again at 100 shots | Confirmed | |
| H4(d) | Agent | Fidelity at 7 shots ≈ 0.75 | Refuted | better than predicted |
| H4(e) | Agent | Noisy Gram min eigenvalue ≈ −0.8 / −2.5 | Refuted | about 2× smaller (wrong scale assumed) |
| H4(f) | Reviewer | Spectral truncation reproduces the noisy AUC within 0.015 | Confirmed | post-hoc check |
| H4(g) | Reviewer | Projected saves ≈ 133× circuits | Confirmed | arithmetic plus equal-total result |
| H4(h) | Agent | Trained kernel: alignment up, AUC ≤ +0.005 | Inconclusive | CI upper +0.0163; lenient: Confirmed |
| H6(a) | Agent | Quantum ARI within 0.05 of RBF | Uninformative | RBF ARI < 0.1 |
| H6(b) | Agent | s = 1 ZZ ARI < 0.05 | Uninformative | every method ≈ 0 |
| H6(c) | Agent | RBF ARI < 0.1 | Confirmed | |
| D1 | Agent | No quantum candidate beats RBF with \|t\| > 2 (dev) | Confirmed | |
| D2 | Agent | Projected kernels closest to RBF in Bowles d | Refuted | one fold |
| D3 | Agent | heis-fid at largest t concentrated (< 0.01) | Refuted | 0.017, narrowly |
| D4 | Agent | Removing s² changes AUC < 0.005 | Confirmed | |
| D5 | Agent | Constant pair term lowers AUC > 0.01 | Refuted | term present but unused |
| D6 | Agent | No quantum TPR gain > 0.03 at FPR 0.05 (dev) | Confirmed | other positive class, see note in PREDICTIONS |
| D7(a) | Reviewer + agent | heis-proj flat or rising as t falls | Confirmed | only with C extended |
| D7(b) | Reviewer | g_gen falls to 1 to 3 | Confirmed | |
| D7(b′) | Agent | g_gen stays 3 to 5 | Refuted | |
| D7(c) | Reviewer + agent | Plain linear control within 0.005 at t ≤ 0.05 | Refuted | bandwidth not matched; see D8 |
| D7(d) | Agent | Plain control within 0.01 at t = 0.1 | Inconclusive | +0.0041 [−0.0029, +0.0111] (e2t_folds.csv); lenient: Confirmed |
| D7(e) | Agent | Fixed t = 0.1 reproduces E1 | Confirmed | |
| D8(a) | Agent | Matched control within 0.005 at t = 0.01, 0.03 | Inconclusive | holds where C is not edge-bound |
| D8(b) | Agent | At t = 0.1 the control differs, but < 0.01 | Inconclusive | CI upper +0.0168; lenient: Confirmed |
| D8(c) | Agent | C ≤ 10⁶ recovers t = 0.01 | Confirmed | |
| D9 | Reviewer + agent | Fisher control within 0.003 / 0.005 of zz-fid | Inconclusive | CI upper +0.0054; lenient: Confirmed |
| D10 | Reviewer + agent | Rotation seed explained by the linear limit at t = 0.1 | Refuted | |
| D11 | Agent | Entangled VQC has higher training loss | Confirmed | |
| D12 | Reviewer + agent | Aliasing: kernel non-monotone in distance at n = 2, s = 1 | Confirmed | modest rise |
| D13 | Reviewer | Linearisation error larger at n = 4 | Refuted | |
| D14 | Reviewer | t·‖A‖ constant across n | Uninformative | t at grid edge |
| D15 | Agent | Rotation-seed control spread ≤ 0.01 at t = 0.05 | Inconclusive | C-edge-bound, grid-dependent |
| Sd account | Agent | Within-feature sd larger at small n | Refuted | |
| Rev. H1 ZZ | Reviewer | Tuned ZZ within ±0.01 of RBF | Inconclusive | CI to −0.018; lenient: Confirmed |
| Rev. H1 VQC range | Reviewer | VQC AUC 0.81 to 0.84 | Refuted | 0.783 |
| Rev. H1 VQC relative | Reviewer | VQC closer to LogReg than RBF | Confirmed | below both |
| Rev. H2 Gram corr | Reviewer | ZZ and angle Gram corr > 0.98 | Refuted | one fold |
| Rev. H2 ring | Reviewer | Ring vs linear within 0.005 | Inconclusive | CI [−0.0096, +0.0037]; lenient: Confirmed |
| Rev. H2 VQC ⟨Z₀⟩ | Reviewer | ⟨Z₀⟩ VQC without entanglement trails by > 0.05 | Uninformative | configuration not run |
| Rev. H3 shots | Reviewer | < 10³ shots at tuned scale, n = 10 | Confirmed | |
| Rev. H4 100 shots | Reviewer | Tuned ZZ loses < 0.02 at 100 shots | Refuted | |
| Rev. H4 eigenvalue | Reviewer | Negative min eigenvalue at 100 and 1000 shots | Confirmed | |
| Rev. H6 | Reviewer | RBF ARI < 0.1 | Confirmed | |
| Rev. 8 stability | Agent | No conclusion flips on seed 2029 | Confirmed | |

## 5. Limitations
- **Simulation only.** Exact statevectors or a binomial shot model. No gate noise (the depolarising check was cut at Step 0).
- **Shot model.** Independent Pauli estimates per qubit; on hardware they are correlated within a basis.
- **Estimator.** Fidelity is costed with compute-uncompute only; other estimators are untested here.
- **Bounds, not optima.** In the small-bandwidth regime several results are limited by C or by a grid edge after the one allowed shift: heis-proj t in E1, heis-proj t at n = 4 to 8, the rotation-seed control. They are bounds, not optima.
- **Multiple comparisons.** E2 to E4 report a few dozen 90% intervals, so a few will exclude 0 by chance. The t = 0.1 control gap (control minus quantum +0.0086 [+0.0003, +0.0168]) and the clustering ΔARI are of that kind.
- **Fold overlap.** Folds share training rows; the Nadeau–Bengio correction is used for every CI. Wilcoxon p-values ignore the overlap and are nominal.
- **One dataset, 1000 rows.** Absolute AUCs depend on the sample (Step 4 note); only paired differences are claimed.
- **Under-sized arms.** VQC: one setting, one seed for the ablation. Trainable kernel: 5 folds. E6: uninformative.
- **Compute.** About 4.4 h on 2 cores against a 50-minute plan, because of edge-rule reruns and review diagnostics. The notebook reads cached results; RECOMPUTE tiers are in EXPERIMENT_PLAN.md §0.

## 6. Open items (not resolved before the freeze)
- No replication on new rows: every result uses the same 1000-row sample; seed 2029 is a re-partition of it. The other 17,020 MAGIC rows (outside the dev and experiment samples) were never used.
- Why heis-proj prefers smaller t at n = 6 and 8 (unexplained; the optimum is at or below the grid edge).
- Rotation-seed sensitivity of the Heisenberg encoding (refuted at t = 0.1, inconclusive at t = 0.05).
