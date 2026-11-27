# Findings (Gate C)

Frozen at Step 11. Every number below is rendered from `results/findings_numbers.csv` (key, value, comparator, source file, selector) by `scripts/render_findings.py`, and `tests/test_findings_numbers.py` fails if this file and a fresh render differ. Edit `report/FINDINGS.tmpl.md`, never this file.

**Conventions.** Δ is ROC-AUC difference, "A minus B", with the comparator named every time. Intervals are 90% Nadeau–Bengio corrected CIs over 15 paired outer folds (5-fold × seeds 2026 to 2028) unless the fold count is stated. All results are exact statevector simulation unless "shots" is stated. 1000 MAGIC rows, 10 features, 10 qubits unless a width is given.

## 1. Answer in brief (where quantum helps, where it struggles, why)

On MAGIC, no quantum model beat a tuned classical RBF kernel. The headline quantum kernel (Heisenberg encoding, projected kernel) is equivalent to RBF within ±0.02 AUC (heis-proj minus RBF {{e1.d.heisproj_vs_rbf|full:+.4f}}). Why: at the scales that tuning selects, the quantum kernels are matched in AUC by classical Gaussian kernels whose metric is read once from the circuit. zz-fid is reproduced by an RBF with its quantum Fisher metric ({{ctl.d.fisher_vs_zzfid:+.4f}}); heis-proj is reproduced in its best regime (t ≤ 0.05) by an RBF on a fixed linear projection ({{ctl.d.heislin_vs_heisproj_t005:+.4f}} at t = 0.05). At the headline t = 0.1 the classical control does slightly better ({{ctl.d.heislin_vs_heisproj_t01|full:+.4f}}). Once the scale was tuned, no change of entanglement, 10-qubit encoding or kernel type moved AUC by more than 0.01 (point estimates); the 4-qubit amplitude kernel, a degree-2 polynomial kernel in disguise, is lower ({{e2.d.amplitude-fid_vs_rbf:+.3f}} vs RBF). Removing the entangling gates never hurt: the unentangled ZZ map was slightly ahead on both fold sets ({{e2.d.z-only_vs_zzfid:+.3f}}, CI includes 0; Wilcoxon p = 0.015, nominal; +0.007 on the 5-fold re-partition), not claimed as significant. Quantum kernels struggle in two places: at default scale (ZZ at s = 1 minus tuned ZZ: {{e2.d.zz-fid-s1_vs_zzfid:+.3f}}) and under shot noise (about 0.03 AUC at 1000 shots). The one design gain is cost, and only among quantum kernels: the projected kernel needs about {{e4.circuits.ratio_train:.0f}} times fewer training circuits than compute-uncompute fidelity estimation; exact RBF needs no shots and beats both noisy kernels.

## 2. Findings by hypothesis

### H1 (E1): a tuned quantum kernel learns nothing here that tuned RBF does not
- **Prediction (agent):** the 90% CI of heis-proj minus RBF lies inside ±0.02; the VQC scores at least 0.02 below the kernel model.
- **Result:** ROC-AUC RBF {{e1.auc.rbf:.4f}}, heis-proj {{e1.auc.heis-proj:.4f}}, LogReg {{e1.auc.logreg:.4f}}, KNN {{e1.auc.knn:.4f}}, VQC {{e1.auc.vqc:.4f}}. heis-proj minus RBF {{e1.d.heisproj_vs_rbf|full:+.4f}}. On the first, pre-shift t grid it was {{e1.d.heisproj_grid1_vs_rbf|full:+.4f}}. Partial AUC (FPR ≤ 0.1), heis-proj minus RBF {{e1.d.pauc_heisproj_vs_rbf|full:+.4f}}. TPR at FPR 0.05: RBF {{e1.tpr05.rbf:.3f}}, heis-proj {{e1.tpr05.heisproj:.3f}}. Huang geometric difference g_gen median {{e1.ggen.median:.2f}} against √N = 28.3. VQC minus heis-proj {{e1.d.vqc_vs_heisproj|full:+.3f}}.
- **Verdict:** confirmed: equivalent within ±0.02, not better at the low-FPR operating point the problem cares about. The VQC claim holds descriptively (one fixed setting against 25 configurations, so not budget-matched).
- **Mechanism (evidence):** both quantum kernels are classical Gaussians in disguise.
  - zz-fid matches an RBF that uses the circuit's quantum Fisher metric, F, measured from the statevector: classical control minus quantum {{ctl.d.fisher_vs_zzfid|full:+.4f}}.
  - heis-proj at small t is an RBF on the fixed projection A·x (A = 30 × 10 Jacobian of the Pauli features), with t acting as the bandwidth: control minus quantum at t = 0.05 {{ctl.d.heislin_vs_heisproj_t005|full:+.4f}}.
  - g_gen far below √N says RBF can in principle match heis-proj on any labelling.
- **Limitations:**
  - heis-proj sits at its t-grid bottom edge in {{e1.t_at_edge_folds:.0f}}/15 folds after the one allowed shift, so equivalence is shown for a possibly under-tuned model.
  - Post hoc, fixed t = 0.05 gives {{e2.auc.heisproj_t005:.4f}} (minus RBF {{e2.d.heisproj_t005_vs_rbf|full:+.4f}}). That is the best of four t values chosen on test folds, so it is optimistic.
  - The verdict depended on the grid (first grid: significantly worse).

### H2 (E2): structure matters only through bandwidth
- **Predictions:** tuned ZZ vs angle within 0.02; ZZ at s = 1 trails by > 0.05; ring vs linear < 0.01; amplitude kernel equals its degree-2 polynomial twin within 0.005; VQC with and without entanglement within 0.02; heis-proj vs its unentangled product twin within 0.01.
- **Result (vs zz-fid unless stated):**
  - **Entanglement and encoding:** z-only (no entanglement) {{e2.d.z-only_vs_zzfid|full:+.4f}}; angle-fid {{e2.d.angle-fid_vs_zzfid|full:+.4f}}; ring {{e2.d.zz-ring_vs_zzfid|full:+.4f}}.
  - **Pair term:** pair term without s² {{e2.d.zz-noquad_vs_zzfid|full:+.4f}}; pair term fixed to a constant {{e2.d.zz-fixedpair_vs_zzfid|full:+.4f}}.
  - **Default scale:** ZZ at s = 1 {{e2.d.zz-fid-s1_vs_zzfid|full:+.3f}}.
  - **Projected vs product twin:** prod-proj minus heis-proj {{e2.d.prodproj_vs_heisproj|full:+.4f}}.
  - **Fidelity vs projected:** heis-fid minus heis-proj {{e2.d.heisfid_vs_heisproj|full:+.4f}}.
  - **Amplitude vs its classical twin:** maximum per-fold |Δ| {{e2.amp_twin_max_abs:.5f}}.
  - **VQC:** without entanglement minus with entanglement {{e2.d.vqcnone_vs_vqc|full:+.3f}} (seed 2026, 5 folds).
- **Verdict:** confirmed for every kernel prediction. Refuted for the VQC: removing entanglement helped.
- **Mechanism (evidence):**
  - At tuned scale every fidelity kernel is a Gaussian with a circuit-set metric (H1 controls). The data-dependent entangling term is present in the Gram matrix but does not change the decision function.
  - The amplitude kernel is the polynomial kernel exactly.
  - The entangled VQC underfits: its final training loss is {{vqc.loss.mean_linear:.3f}}, against {{vqc.loss.mean_none:.3f}} without CNOTs and {{vqc.loss.constant_model_loss:.3f}} for a constant model. This is trainability, not inductive bias.
- **Limitations:** VQC at one seed and one setting. Rotation seed of the Heisenberg encoding: seed 99 minus default {{e2.d.heisproj_rot99_vs_default|full:+.4f}} (5 folds), not explained by the linear limit at t = 0.1; at t = 0.05 the control is inconclusive (seed spread {{ctl.rot99_t005:.4f}} to {{ctl.rot2026_t005:.4f}} on one C grid, {{ctl.rot99_t005grid2:.4f}} to {{ctl.rot2026_t005grid2:.4f}} on the next, both C-edge-bound).

### H3 (E3): concentration grows with width and explains the default-scale failure
- **Prediction:** at s = 1 the ZZ kernel concentrates geometrically with n, and its shortfall against RBF grows with n.
- **Result:**
  - **Concentration:** mean off-diagonal ZZ kernel value at s = 1 is {{e3.offdiag.zz-fid_s=1.n2:.3f}} at n = 2 and {{e3.offdiag.zz-fid_s=1.n10:.4f}} at n = 10.
  - **Shortfall at s = 1:** ZZ minus RBF on the same features is {{e3.d.zz-fid_s=1_vs_rbf.n2:+.3f}} at n = 2, {{e3.d.zz-fid_s=1_vs_rbf.n4:+.3f}} at n = 4 and {{e3.d.zz-fid_s=1_vs_rbf.n10:+.3f}} at n = 10.
  - **Tuned:** ZZ minus RBF stays within 0.01 at every width (largest gap {{e3.d.zz-fid_vs_rbf.n6|full:+.4f}} at n = 6); heis-proj minus RBF ranges from {{e3.d.heis-proj_vs_rbf.n4:+.4f}} (n = 4) to {{e3.d.heis-proj_vs_rbf.n8:+.4f}} (n = 8).
- **Verdict:**
  - Concentration grows geometrically: confirmed.
  - Concentration explains the failure: refuted. The shortfall is already present at n = 2, where the kernel is not concentrated.
- **Mechanism (evidence):** the default-scale ZZ kernel fails by bandwidth and aliasing.
  - Its pair angle reaches about 20 rad and wraps around, so similarity is periodic in distance.
  - At n = 2 the mean kernel value falls from {{alias.K_near:.2f}} to {{alias.K_trough:.2f}} with distance, then rises again to {{alias.K_rise:.2f}}. At the tuned scale it falls monotonically.
  - Concentration is how the same too-narrow kernel looks at large n.
- **Limitations:**
  - Five widths cannot establish a trend statistically.
  - heis-proj wanted a smaller t at smaller widths, the opposite of the √(10/n) grid rule. The selected t sits at the grid bottom in {{e3.heis_t_edge_folds.n4:.0f}}, {{e3.heis_t_edge_folds.n6:.0f}} and {{e3.heis_t_edge_folds.n8:.0f}} of 15 folds (n = 4, 6, 8), so the optimum is only bounded.
  - At n = 4 RBF also chose its widest γ ({{e3.rbf_widest_folds.n4:.0f}}/15), so the data want a wide kernel there. At n = 6 and 8 RBF did not, and the cause is unexplained. The linearisation error is width-independent ({{width.linerr.n4:.3f}} at n = 4, {{width.linerr.n10:.3f}} at n = 10).

### H4 (E4): neither training the embedding nor finite shots is what limits the kernel
- **Predictions:** the trained kernel gains ≤ 0.01; tuned ZZ loses < 0.01 at 1000 shots and < 0.03 at 100.
- **Result (shots, tuned under noise, vs the same kernel's exact version):**
  - **zz-fid:** 1000 shots {{e4.zz-fid.1000.d_exact|full:+.3f}}; 100 shots {{e4.zz-fid.100.d_exact|full:+.3f}}.
  - **heis-proj:** 1000 shots {{e4.heis-proj.1000.d_exact|full:+.3f}}; 100 shots {{e4.heis-proj.100.d_exact|full:+.3f}}.
  - **Against exact RBF:** zz-fid at 1000 shots {{e4.zz-fid.1000.d_rbf|full:+.3f}}; heis-proj at 1000 shots {{e4.heis-proj.1000.d_rbf|full:+.3f}}.
  - **Trained kernel:** minus fixed zz-fid {{e4.trained.d_fixed|full:+.4f}} (5 folds).
- **Verdict:** training: confirmed (no gain). Shots: refuted. Finite shots are the main cost found in this study.
- **Mechanism (evidence, post-hoc check):** shot noise limits how fine a kernel can be.
  - At 1000 shots, only about {{e4.spec.k_exact_s:.0f}} of the 800 eigen-directions of the Gram matrix at the best exact scale rise above the noise (noise norm {{e4.spec.noise_exact_s:.2f}}). Truncating the exact Gram there gives {{e4.spec.trunc_at_exact_s:.4f}}, against {{e4.spec.noisy_at_exact_s:.4f}} for the noisy Gram at that scale and {{e4.spec.exact_at_exact_s:.4f}} exact.
  - So tuning retreats to a coarser kernel (s 0.03 → 0.1). The retreat costs {{e4.spec.retreat_cost:.3f}} AUC; residual noise costs {{e4.spec.residual_noise:.4f}}.
  - Per-entry error is the wrong yardstick: {{e3.shots10pct.zzfid_tuned.n10:.0f}} shots give 10% relative error per entry, yet 1000 shots still cost about 0.03, because what matters is how many Gram directions stay above the noise.
- **Cost:**
  - **Circuit count:** the projected kernel needs {{e4.circuits.ratio_train:.0f}} times fewer training circuits than compute-uncompute fidelity ({{e4.circuits.ratio_total:.0f}} times with test rows).
  - **Equal total shots:** fidelity at 7 shots per circuit minus projected at 1000 = {{e4.eqtotal.fid7_vs_proj1000|full:+.3f}}; fidelity at 1000 minus projected at 133,000 = {{e4.eqtotal.fid1000_vs_proj133000|full:+.3f}}. At 133,000 shots per basis the projected kernel is back at its exact AUC.
  - Neither noisy kernel reaches exact RBF, which needs no shots. The cheapest quantum kernel is also the one closest to a classical model (H1 mechanism).
- **Trainable kernel wording:** kernel alignment rose from {{e4.trained.align_before:.4f}} to {{e4.trained.align_after:.4f}} in 30 steps without converging, yet AUC changed by {{e4.trained.d_fixed:+.4f}}. With 5 folds the CI is wider than any plausible gain, so this bounds a short training run, not the method. Training narrowed the kernel (mean off-diagonal {{e4.trained.offdiag_before:.2f}} → {{e4.trained.offdiag_after:.2f}}), toward the fine-scale regime that shot noise penalises. That a trained kernel would cost more shots to use is an inference, not measured.
- **Limitations:**
  - Independent Pauli estimates per qubit. On hardware they are correlated within a basis; the marginal variances and circuit count are the same.
  - Fidelity is costed with compute-uncompute only.
  - Trainable kernel: 5 folds, 30 steps, finite-difference gradients.

### H6 (E6): concentration hurts unsupervised use
- **Result:** spectral clustering ARI against the class label: RBF {{e6.ari.rbf:.4f}}, heis-proj {{e6.ari.heis-proj:.4f}}, zz-fid tuned {{e6.ari.zz-fid:.4f}}, zz-fid s = 1 {{e6.ari.zz-fid_s1:.4f}}, k-means {{e6.ari.k-means:.4f}}.
- **Verdict:** uninformative. RBF ARI is below the pre-registered 0.1 condition. Reported under limitations: unsupervised spectral clustering separated no class with any kernel, so H6 says nothing on MAGIC.

## 3. Stability: a re-partition with one extra outer seed (2029, 5 folds)
Same 1000 rows, new partitions, final grids. This is a re-partition, not a replication: it reuses the rows of the main run, so agreement is expected and correlated with it. Flip criteria fixed before the run (PREDICTIONS.md Revision 8): sign reversal of a 15-fold Δ whose CI excluded 0; |Δ| > 0.025 for a "within ±0.01 or ±0.02" claim; a shot loss ≥ 0.02 shrinking below 0.005. Flips: {{N_FLIPS}} of {{N_CHECKS}}.

{{STABILITY_TABLE}}

## 4. Prediction scoreboard
Every pre-registered prediction, scored as written. Rule (strict, adopted at Gate C on review; the lenient rule had not been pre-registered): a "within ±X" prediction is Confirmed if the 90% CI lies inside ±X, Inconclusive if only the point estimate does, Refuted if the point estimate is outside. Nine predictions were Confirmed under the earlier point-estimate rule and are Inconclusive under this one (marked "lenient: Confirmed"); the lenient tally was Confirmed 45, Refuted 21, Inconclusive 4, Uninformative 4.

**Blind vs already-seen** (classification written in PREDICTIONS.md before E1, "Blind or nearly blind" and the pilot-evidence table; the H4 family counts as blind because no E4 data existed). Blind (H1(b), H2(c, d, e), all H4 and Rev. H4 rows, H6(a), P5): 19 predictions, 8 Confirmed, 6 Refuted, 4 Inconclusive, 1 Uninformative. Already seen in the pilot (H1(a), H2(a), H2(b), H3(a), H3(b), H3(c1), H3(c2), H3(d), H6(b)): 9 predictions, 6 Confirmed, 2 Refuted, 1 Uninformative. The remaining 46 (D-series, reviewer and revision rows) were written mid-study and are not classified. Evidence is in the PREDICTIONS.md outcome tables (Steps 7 to 11) and the keys above. Tally: {{TALLY}}.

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
| Rev. 8 stability | Agent | No conclusion flips on seed 2029 | {{STABILITY_VERDICT}} | |

## 5. Limitations
- **Simulation only.** Exact statevectors or a binomial shot model. No gate noise (the depolarising check was cut at Step 0).
- **Shot model.** Independent Pauli estimates per qubit; on hardware they are correlated within a basis.
- **Estimator.** Fidelity is costed with compute-uncompute only; other estimators are untested here.
- **Bounds, not optima.** In the small-bandwidth regime several results are limited by C or by a grid edge after the one allowed shift: heis-proj t in E1, heis-proj t at n = 4 to 8, the rotation-seed control. They are bounds, not optima.
- **Multiple comparisons.** E2 to E4 report a few dozen 90% intervals, so a few will exclude 0 by chance. The t = 0.1 control gap (control minus quantum {{ctl.d.heislin_vs_heisproj_t01|full:+.4f}}) and the clustering ΔARI are of that kind.
- **Fold overlap.** Folds share training rows; the Nadeau–Bengio correction is used for every CI. Wilcoxon p-values ignore the overlap and are nominal.
- **One dataset, 1000 rows.** Absolute AUCs depend on the sample (Step 4 note); only paired differences are claimed.
- **Under-sized arms.** VQC: one setting, one seed for the ablation. Trainable kernel: 5 folds. E6: uninformative.
- **Compute.** About 4.4 h on 2 cores against a 50-minute plan, because of edge-rule reruns and review diagnostics. The notebook reads cached results; RECOMPUTE tiers are in EXPERIMENT_PLAN.md §0.

## 6. Open items (not resolved before the freeze)
- No replication on new rows: every result uses the same 1000-row sample; seed 2029 is a re-partition of it. The other 17,020 MAGIC rows (outside the dev and experiment samples) were never used.
- Why heis-proj prefers smaller t at n = 6 and 8 (unexplained; the optimum is at or below the grid edge).
- Rotation-seed sensitivity of the Heisenberg encoding (refuted at t = 0.1, inconclusive at t = 0.05).
