# Predictions
Pre-registered, 2026-11-27 03:36 EET (Step 2), before any experiment E1 to E6 runs.
**Never edited after Step 2; append notes only.**

## Research question
On MAGIC gamma-ray telescope data, under what conditions does a quantum model (a fidelity-kernel SVM or a variational quantum classifier) match or fall short of classical models, and why?

## Primary comparison (fixed now)
| Item | Pre-registered choice |
|---|---|
| Primary comparison | E1: tuned ZZ-kernel SVM vs tuned RBF SVM |
| Why these two | ZZ is the entangled, textbook quantum kernel the question is about. RBF is its classical kernel analogue. The comparator is fixed now, not chosen as "best classical" after E1. RBF was also best on MAGIC in Phase B, which was seen. |
| Headline quantum configuration | ZZ map fixed: linear entanglement, reps = 2, all 10 features as 10 qubits. Scale s and C are chosen by inner CV on outer-training rows only, per fold. |
| Data | MAGIC rows disjoint from the 1000 rows used in Step 1, with duplicates of screened rows removed |
| Folds | 15 paired outer folds (stratified 5-fold × 3 seeds; seeds not in {777, 778, 779}) |
| Primary metric | ROC-AUC. UCI recommends ROC-based comparison for this dataset. |
| Primary test | TOST equivalence at ±0.02 AUC: the 90% CI of the mean paired difference, using the Nadeau–Bengio corrected SE, must lie inside ±0.02 |
| Also reported | Wilcoxon signed-rank (TR-E3); Nadeau–Bengio difference test; the smallest margin the data supports (max \|90% CI bound\|) |
| Secondary comparisons | ZZ vs LogReg, KNN; angle kernel and VQC vs RBF. Each is labelled secondary. |

**Equivalence margin ±0.02 AUC, how it was chosen.**
- **Basis:** in Phase B the fold-to-fold sd of tuned RBF on MAGIC was 0.023. A difference smaller than about one fold sd cannot be told apart within a single train/test split, so it is too small to matter for this comparison.
- **Disclosure:** the margin was set *after* seeing the Phase B tuned ZZ − RBF difference of −0.005. It is therefore not blind.
- **Mitigation:** the smallest supported margin is also reported, so readers can apply their own.

## Hypotheses and predictions
Each hypothesis maps to exactly one experiment.

| ID | Experiment | Hypothesis | Prediction (direction or threshold) | Falsified if |
|---|---|---|---|---|
| H1 | E1 main comparison | A fairly tuned entangled quantum kernel learns nothing on MAGIC that a tuned RBF kernel does not | (a) Tuned ZZ and RBF are equivalent: the 90% CI of AUC(ZZ) − AUC(RBF) lies inside ±0.02. (b) The VQC scores below the tuned ZZ-kernel SVM by ≥ 0.02 AUC. Basis: Schuld 2021 argues kernel methods do at least as well on training data for a fixed encoding (unverified, flagged by the outside reviewer), plus a much smaller training budget. | (a) The CI leaves ±0.02 in either direction. (b) VQC is within 0.02 of ZZ, or above it. |
| H2 | E2 encoding and entanglement ablation | Entanglement changes results mainly by changing the kernel's effective bandwidth, not by adding learning power | (a) At each map's tuned scale, \|AUC(ZZ) − AUC(angle, no entanglement)\| < 0.02. (b) At fixed s = 1, ZZ trails angle by > 0.05. (c) Ring vs linear entanglement differ by < 0.01 at tuned scale. (d) The amplitude-encoded kernel (10 features on 4 qubits) matches its classical twin, a degree-2 polynomial kernel on L2-normalised features, within 0.005, because it is that kernel. (e) VQC with entanglement "none" vs "linear" (weighted Σ⟨Zᵢ⟩ readout) differ by < 0.02. | Any of (a) to (e) fails its threshold |
| H3 | E3 qubit sweep and concentration | Concentration grows with width and explains the default-scale ZZ failure | (a) At fixed s = 1, the mean off-diagonal ZZ kernel falls with every step n = 2, 4, 6, 8, 10, roughly geometrically. (b) At fixed s = 1, ZZ's AUC shortfall against RBF on the same n features grows from n = 2 to n = 10 (Spearman ρ > 0.8 across the 5 widths). (c) With s tuned per width, the selected s falls as n grows, and ZZ stays within 0.02 of RBF at every n. (d) At n = 10, s = 1, more than 10⁴ shots per kernel entry are needed for 10% relative standard error. | (a) Not monotone. (b) ρ ≤ 0.8. (c) Gap > 0.02 at some n, or s not falling. (d) ≤ 10⁴ shots. |
| H4 | E4 trainable kernel and shots | Neither training the embedding nor exact (infinite-shot) evaluation is what limits the quantum kernel here | (a) The alignment-trained kernel raises training-fold kernel-target alignment but does not beat the tuned fixed ZZ kernel by more than 0.01 AUC. (b) The tuned fixed ZZ kernel loses < 0.01 AUC at 1000 shots and < 0.03 at 100 shots. Basis: its kernel entries are large at tuned scale, so the relative shot error is small. | (a) Trained kernel better by > 0.01. (b) Losses exceed those thresholds. |
| H6 (optional) | E6 clustering | The same concentration hurts unsupervised use | (a) Spectral clustering on the tuned quantum Gram gets an ARI within 0.05 of the RBF Gram. (b) On the s = 1 ZZ Gram, ARI < 0.05 (a near-identity Gram has no cluster structure). | Either threshold fails |
| P5 | E1 (carried from Step 1) | Winner's curse | Any quantum-vs-classical gap seen in Phase B on MAGIC is smaller in E1 on disjoint rows | E1 gap larger than Phase B's |

## Results seen before pre-registration
Everything below was observed before these predictions were written. Predictions it could have influenced are marked.

| Seen | Source | Numbers | Could influence |
|---|---|---|---|
| Prior session, Pima, Qiskit | inputs/DECISIONS_REPORT_prior_session.md | All models within about 0.01 AUC; ZZ edge-limited at the smallest scale | H1, H2 (weakly; different dataset) |
| Step 1 screen, MAGIC, 4 PCA features, defaults | results/step01_screen_summary.csv | RBF 0.809, angle 0.803, ZZ 0.772; mean off-diagonal ZZ 0.17, angle 0.75 | H2(b), H3 |
| Phase B, MAGIC, 10 qubits, tuned | results/step01_phaseB_summary.csv | RBF 0.863, angle 0.863, ZZ 0.858, LogReg 0.831, KNN 0.839. ZZ − RBF −0.005. RBF fold sd 0.023. ZZ selected s = 0.03 (12/15) or 0.1 (3/15); angle s = 1.0 (13/15). | **H1(a) strongly**, H2(a), H3(c), margin |
| Phase B add-on, fixed s = 1 | results/step01_phaseB_fixed_scale_summary.csv | ZZ 0.756 (−0.107 vs RBF, t −5.31); angle 0.864. Off-diagonal mean at s = 1: ZZ 0.0038, angle 0.37. | **H2(b) strongly**, H3(a, b, d), H6(b) |
| Phase B VQC timing | results/step01_phaseB_vqc_timing.json | 12 s per epoch at 10 qubits; loss rose 0.664 → 2.899 at lr 0.05 (timing settings only) | H1(b) weakly |
| Step 2 audit | results/step02_audit.json | 0 missing, 115 duplicate rows, strongest correlation FConc ~ FConc1 0.98 | none |

**Blind or nearly blind:** H3's trend across intermediate widths; H4 entirely; H6(a); H2(c, d, e); H1(b) except the runtime; P5 (disjoint rows).

## Agent predictions
The table above holds the agent's predictions, with this confidence:
- **High:** H1(a), H2(b), H2(d), H3(a), H3(d).
- **Moderate:** H2(a), H3(b), H3(c), H4(a), H6.
- **Low:** H1(b), H2(c), H2(e), H4(b).

## Reviewer predictions
(Reviewer: add your own prediction per hypothesis, with a direction or threshold. Disagreements with the agent are kept side by side.)

| ID | Reviewer prediction | Agrees with agent? |
|---|---|---|
| H1 | | |
| H2 | | |
| H3 | | |
| H4 | | |
| H6 | | |

## Notes appended after pre-registration
(none yet)

## Revision 2 (2026-11-27 04:00 EET, Step 2 round 1; appended, nothing above edited)
Trigger: reviewer instruction (one classical model plus one 10-qubit quantum model; test Hamiltonian encoding, fidelity vs density (projected) kernels) and the outside review of Step 2.

**Model selection on the development set (fixed before running).**
- **Data:** the 1000 screened MAGIC rows (already seen in Step 1) act as the development set. They are never used in E1 to E6, so model selection does not touch the experiment pool.
- **Protocol:** as in Phase B. 15 paired folds (seeds 777 to 779); 25 configurations per model, scale/time × C; Nadeau–Bengio corrected t.
- **Candidates, all at 10 qubits:**

  | Name | Encoding | Kernel |
  |---|---|---|
  | angle-fid | RY(s·x) product state | fidelity |
  | zz-fid | Havlíček ZZ, linear, reps 2 | fidelity |
  | heis-fid | Trotterised 1D Heisenberg (Bowles et al. 2024, App. C10): fixed random single-qubit rotations, then L = 3 layers of exp(−i (t/L) xⱼ (XX+YY+ZZ)) on ring pairs (j, j+1 mod 10) | fidelity |
  | heis-proj | the same encoding | projected (density) kernel: exp(−γ Σₖ Σ_P (tr[P ρₖ(x)] − tr[P ρₖ(x′)])²), γ = γ₀ = 1/(Var(ϕ)·d) from the training fold |
  | zz-proj | ZZ encoding | the same projected kernel |
  | rbf | classical | RBF |

  The ring replaces Bowles' n = d + 1 = 11 qubits, which the 10-qubit rule forbids; with 10 ring pairs, all 10 features enter.
- **Diagnostics, not candidates:**
  - zz-noquad: the ZZ pair term without its 2s²xᵢxⱼ part.
  - zz-fixedpair: the pair term replaced by the constant 2π², a data-independent entangler.
  - Bowles d(G|G′) of each tuned Gram against the RBF Gram.
  - TPR at FPR 0.05 and 0.10 for each model (UCI's low-FPR operating points; Yu et al. 2026 claim better false-positive control).
- **Selection rule:** the headline quantum model is the candidate with the highest mean development-set AUC. If the top candidates are within 0.005 AUC, zz-fid is kept (the Step 2 pre-registration). The classical model is RBF (pre-registered).

**Development-set predictions (agent).**

| ID | Prediction |
|---|---|
| D1 | No quantum candidate beats RBF with \|t_corrected\| > 2 |
| D2 | Both projected kernels have a smaller d(G\|G_RBF) than every fidelity kernel (Bowles et al. 2024, Fig. 17: only the projected kernel resembled the SVC) |
| D3 | heis-fid at its largest t is concentrated (mean off-diagonal K < 0.01) |
| D4 | Removing only the s² term (zz-noquad) changes tuned ZZ AUC by < 0.005 (agrees with the outside reviewer's arithmetic) |
| D5 | Replacing the data-dependent pair term with a constant (zz-fixedpair) lowers tuned AUC by > 0.01. The ZZ pair angle's data-dependent part is −2πs(xᵢ+xⱼ) + 2s²xᵢxⱼ; the linear part is π times larger than the single-qubit term 2s·xᵢ and still multiplies ZᵢZⱼ, so tuning does not switch off data-dependent entanglement. This disagrees with the outside reviewer's mechanism. |
| D6 | No quantum candidate's TPR at FPR 0.05 exceeds RBF's by more than 0.03 |

### Revision 2 results and selection (appended after the development-set run, `scripts/step02_devselect.py`; results/step02_dev_summary.csv)
| Model (10 qubits) | Dev AUC | − RBF | t_corrected | TPR at FPR 0.05 | Selected scale/time |
|---|---|---|---|---|---|
| rbf | 0.8626 | — | — | 0.597 | γ mostly 0.1–0.3 |
| **heis-proj** | **0.8639** | +0.0013 | 0.17 | 0.590 | t = 1.0 (12/15) |
| angle-fid | 0.8626 | −0.0000 | −0.00 | 0.581 | s = 1.0, the top edge (13/15) |
| heis-fid | 0.8614 | −0.0012 | −0.27 | 0.613 | t = 0.3 (11/15) |
| zz-noquad (diagnostic) | 0.8612 | −0.0014 | −0.24 | 0.593 | s = 0.03 |
| zz-proj | 0.8607 | −0.0019 | −0.29 | 0.617 | s = 0.03 |
| zz-fid | 0.8580 | −0.0046 | −0.79 | 0.577 | s = 0.03 |
| zz-fixedpair (diagnostic) | 0.8557 | −0.0069 | −0.83 | 0.595 | s = 0.3 |

**Selection by the rule fixed at 04:00:**
- The headline quantum model is **heis-proj**: Heisenberg Hamiltonian encoding with the projected density kernel. zz-fid is 0.0059 below it, outside the 0.005 tie band.
- **Read with care:** every difference is within noise (all |t| < 1). The rule picks a model; it does not show that one model is better.
- **Primary comparison** becomes heis-proj vs RBF, with the same protocol and readout as below.

**Development-set predictions:**

| ID | Verdict | Evidence |
|---|---|---|
| D1 | CONFIRMED | No \|t\| > 2 |
| D2 | **FALSIFIED** | d(G\|G_RBF) on fold 0: angle-fid 0.091 < heis-proj 0.141 < zz-fixedpair 0.181 < heis-fid 0.206 < zz-noquad 0.556 ≈ zz-fid 0.557 < zz-proj 0.616. One fold only. |
| D3 | **FALSIFIED (narrowly)** | heis-fid at t = 3: mean off-diagonal 0.017 |
| D4 | CONFIRMED | zz-noquad − zz-fid = +0.003; Gram correlation 0.99999 |
| D5 | **FALSIFIED** | zz-fixedpair − zz-fid = −0.002, not < −0.01. The Grams do differ (correlation 0.815), so the data-dependent ZZ term changes the kernel, but the change does not help AUC. The algebra in D5 was right; the predicted consequence was wrong. |
| D6 | CONFIRMED | Best quantum TPR at FPR 0.05 = 0.617 (zz-proj) vs RBF 0.597, a difference of +0.020; no significance test |

## Revision 2 changes to the pre-registration (Step 2 round 1 decisions; see REVIEWER_NOTES.md)
- **Research question (reworded, from the outside review):** "On MAGIC gamma-ray data, does a 10-qubit quantum kernel capture anything a tuned classical kernel does not, and where it falls short, is the cause bandwidth, qubit count or sampling cost?"
- **Primary readout:** the 90% CI of AUC(heis-proj) − AUC(RBF) with the Nadeau–Bengio corrected SE.
  - **Secondary:** TOST at ±0.02, with its post-hoc origin disclosed.
  - **Design-based backstop:** the Hanley–McNeil SE of AUC on one test fold of about 200 rows at AUC ≈ 0.86 is about 0.025, so 0.02 is below single-fold resolution.
  - **Also reported:** the smallest supported margin.
- **Prediction H1′(a):** that 90% CI lies inside ±0.02.
- **Prediction P5 for the new headline:** heis-proj's dev-set gap (+0.0013) does not grow in E1.
- **Amplitude ≈ polynomial twin:** moved out of the hypotheses. It is a test (TR-T8), not a finding.
- **H3(d) conditioned:** at default scale (s = 1) at n = 10, more than 10⁴ shots are needed. **Added H3(e):** at the tuned scale, fewer than 10³ shots per entry give 10% relative error at n = 10 (outside reviewer).
- **H6(a)** counts only if the RBF clustering's ARI > 0.1. Otherwise it is reported as uninformative.
- **Added H2(f):** at its tuned scale, the angle Gram correlates > 0.98 with an RBF Gram at matched γ (outside reviewer).
- **Added H3(f):** tuned ZZ scale falls with width roughly as 1/√n.
- **E3 feature order rule (pre-registered):** for widths n < 10, keep the n features with the highest univariate ROC-AUC (|AUC − 0.5|), ranked inside each outer-training fold.
- **Outside reviewer's predictions** (forwarded by Kareem, 03:58) are recorded below.

### Reviewer predictions (outside reviewer, forwarded by the reviewer at 03:58)
| ID | Prediction | Confidence |
|---|---|---|
| H1 | Tuned ZZ within ±0.01 of RBF. VQC AUC between 0.81 and 0.84, closer to LogReg than to RBF. | Moderate |
| H2 | ZZ and angle Gram correlation > 0.98 at tuned scale. Ring vs linear within 0.005. VQC with ⟨Z₀⟩ readout and no entanglement trails entangled by > 0.05. (The readout was fixed to Σwᵢ⟨Zᵢ⟩ in Step 0, so this row tests a configuration we no longer run.) | High; moderate for the VQC |
| H3 | Tuned s falls with width. ZZ within 0.02 of RBF at every width. At tuned scale, < 10³ shots per entry for 10% relative error at n = 10. | Moderate |
| H4 | Trained kernel gains ≤ 0.005, not significant. Tuned ZZ loses < 0.02 at 100 shots. Noisy training Gram has a negative minimum eigenvalue at 100 and 1000 shots. | Moderate; high for the eigenvalue |
| H6 | RBF ARI below 0.1, which would make H6(a) uninformative | Low to moderate |

## Revision 3 (2026-11-27 04:22 EET, Step 2 round 2; appended)
| ID | Prediction | Made by |
|---|---|---|
| H1′(c) | Tests Yu et al. 2026's false-positive claim: at matched FPR (0.05 and 0.10, scores pooled per seed) and in partial AUC over FPR 0 to 0.1, heis-proj is **not** significantly better than RBF | Outside reviewer; agent agrees |
| H2(g) | heis-proj vs its product-projected twin (RY, same Pauli features and RBF step): \|ΔAUC\| < 0.01, i.e. the Heisenberg dynamics add nothing measurable | Agent (moderate) |
| H3(g) | At default settings, the projected kernel's off-diagonal spread decays more slowly with width than zz-fid's; at a fixed shot budget, its advantage at 10 qubits is smaller than in exact simulation | Outside reviewer |
| H1(b′) | VQC (fixed settings) is reported descriptively only; the earlier H1(b) threshold stays but no significance claim is made | Agent |

## Notes appended after pre-registration
- 2026-11-27 04:37 (Step 3): the development-set TPR-at-FPR numbers in Revision 2 (D6; RBF 0.597, zz-proj 0.617) were computed with hadron as the positive class, which measures gammas lost at a given hadron-detection error. The experiments use gamma as positive (FPR = hadrons accepted as gammas, the error UCI says matters). D6's verdict stands as recorded but refers to the other operating point; H1′(c) is tested with the corrected convention.
- 2026-11-27 04:44 (Step 3, Gate A):
  - **Positive class:** gamma = 1 for every metric from E1 on. All ROC-AUC numbers seen so far are unchanged by this.
  - **Seen VQC figure was an artefact.** The VQC timing figure listed as seen (loss 0.664 → 2.899) came from the first 800 rows of the class-sorted dev subsample (19% hadron instead of 35%), trained in sequential batches. It is an artefact and says nothing about VQC performance.
  - **The other seen numbers are sound.** All other dev-set and Phase B numbers come from random stratified draws and shuffled stratified folds (checked).
  - **H3:** heis-proj is evaluated at n ∈ {4, 6, 8, 10}; a 2-qubit ring is degenerate (only x₀ + x₁ enters, verified). H3's ZZ and RBF predictions keep n = 2.
  - **E2f:** re-measures the default-scale result under the quantile pipeline; H2(b) is judged on that number.
- 2026-11-27 04:54 (Step 4):
  - **Absolute AUCs do not transfer between samples.** On the experiment sample the classical models score higher than on the development set (RBF 0.908 vs 0.878 on dev with the same pipeline). Three other random pool samples give RBF 0.899, 0.911 and 0.903, so the dev sample is the harder one (about 2.5 SE low) and the experiment sample is typical.
  - **What this changes:** absolute AUC values listed above as "seen" do not transfer between samples. Predictions are judged only on paired differences within the experiment sample, which is how they were written.
- 2026-11-27 05:14 (Step 4 review):
  - **How predictions are scored:** every prediction is scored as written.
  - **Absolute-level predictions are hard to score.** The outside reviewer's VQC range (0.81 to 0.84) was set against development-level numbers (LogReg 0.831 there, 0.875 here). Its relative part ("closer to LogReg than to RBF") is the informative test.
  - **Dev-sample check:** the gap is an unlucky draw (z = −2.9 against 12 pool samples, no feature or class-ratio difference). It is not a systematic difference.

## Revision 4 (2026-11-27 05:27 EET, Step 5 review; appended before E1 and E2 run)
| ID | Prediction | Made by |
|---|---|---|
| H2(h) | E2g: each alternative rotation seed and the column permutation changes heis-proj's AUC by less than the 90% CI half-width (0.013) on the same 5 folds | Agent (moderate) |
| H1′(d) | Huang geometric difference g_gen(heis-proj vs RBF) is far below √N (≈ 28 at 800 training rows): median over folds < √N/4 ≈ 7, so RBF could match heis-proj on any labels | Agent (low to moderate; no prior value seen) |
Note: tuned scales are not comparable across encodings: at the same s the H+P(2sx) single-qubit kernel oscillates twice as fast as RY(sx) (cos²(s Δ) vs cos²(s Δ/2)). H3(f) concerns ZZ only.
- 2026-11-27 05:52 (Step 6, Gate B): further numbers seen on the experiment rows before E1 to E6 (default settings, not tuned):
  - **Smoke run, seed 2026, 5 folds:** heis-proj (t = 1, C = 1) AUC 0.858; RBF 0.902; LogReg 0.874; KNN 0.832; VQC (1 epoch) 0.662.
  - **E2 code-path check, one fold (seed 2026 fold 0), C = 1:**
    - fidelity kernels: heis-fid (t = 1) 0.814; zz-fid (s = 0.03) 0.845; zz-ring 0.841; z-only 0.838; zz-noquad 0.845; zz-fixedpair 0.837; angle-fid (s = 1) 0.838; **zz-fid at s = 1: 0.772 (mean off-diagonal 0.0018)**;
    - projected kernels: zz-proj 0.824; prod-proj 0.863;
    - amplitude-fid 0.834 and its poly-2 twin 0.841 (the twin's C was tuned, so the two are not comparable);
    - with 1000 shots: heis-proj 0.826; zz-fid 0.843, with training-Gram minimum eigenvalue −0.718 (clipped).
  - **Bearing on predictions:** these bear weakly on H2(b) (the default-scale gap), H2(a, g) and H4(b). All are one-fold, untuned values.
  - **VQC training-loss check (training rows only, no test AUC):** final loss 0.549 at lr 0.01.

## Step 7 outcomes (E1; 2026-11-27 11:04 EET; appended, no prediction edited)
Final E1 rows: heis-proj on the third grid (t ∈ {0.1 … 2}, C ∈ {1 … 10⁴}); 15 paired folds; ROC-AUC mean ± sd: RBF 0.9079 ± 0.0203, heis-proj 0.9038 ± 0.0206, LogReg 0.8749, KNN 0.8676, VQC 0.7827 ± 0.0248.
| ID | Prediction | Result | Verdict |
|---|---|---|---|
| H1′(a) | 90% CI of AUC(heis-proj) − AUC(RBF) inside ±0.02 | Δ = −0.0041, 90% CI [−0.0147, +0.0064], p = 0.50; TOST ±0.02 passes; smallest supported margin 0.0147. **On the first grid:** Δ = −0.0275 [−0.0407, −0.0142], outside ±0.02, quantum significantly worse (Wilcoxon p = 6e-5) | **Confirmed on the final grid; the verdict depended on the t grid** (edge rule fired). t is still at its edge (0.1, 15/15 folds): equivalence is shown for a possibly under-tuned quantum model |
| H1′(c) | At matched FPR and in pAUC over FPR 0 to 0.1, heis-proj is not significantly better than RBF | pAUC Δ = −0.0165 [−0.0473, +0.0142]; TPR at FPR 0.05: −0.057, +0.017, −0.028 per seed (mean −0.022); at 0.10: −0.034, +0.060, −0.061 | **Confirmed** (not better; also not shown equivalent in pAUC, CI wider than ±0.02) |
| H1′(d) | g_gen(heis-proj vs RBF) median over folds < √N/4 ≈ 7 | median 3.99 (range 2.33 to 4.13) against √N = 28.3; first grid: median 213 (range 17 to 3845) | **Confirmed on the final grid.** The first-grid value was far above √N: the Gram changed character as t fell |
| P5 | The dev-set gap (+0.0013) does not grow in E1 | −0.0041 (final grid), −0.0275 (first grid): sign changed and magnitude grew | **Refuted on the point estimate; statistically inconclusive** (CI includes 0 on the final grid) |
| H1(b) (descriptive, H1(b′)) | VQC scores ≥ 0.02 below the kernel model | VQC − heis-proj = −0.121 [−0.153, −0.090], 0/15 folds; VQC − RBF = −0.125 | Holds, but the VQC has 1 setting vs 25: not budget-matched, no significance claim |
| Reviewer H1 (relative part) | VQC closer to LogReg than to RBF | VQC 0.783: 0.092 below LogReg, 0.125 below RBF | Holds, but below both; the absolute range 0.81 to 0.84 was too high (different sample, see Step 4 note) |
| H1 (reviewer, ZZ within ±0.01 of RBF) | n/a: the headline model is heis-proj; ZZ is tested in E2 | | not scored here |

## Revision 5 (2026-11-27 11:18 EET, Step 7 outside review; appended before any Step 8 run)
Diagnostic added: heis-proj at fixed t ∈ {0.01, 0.03, 0.05, 0.1} (C tuned on heis-proj's grid), all 15 E1 folds, with g_gen at each t; and a classical control (`HeisLinearControl`): features A·x with A the 30 × 10 Jacobian of the Pauli features at t = 0 (seed-2026 rotations), the same γ₀ step and C grid. Feature-level check already seen before the predictions (random inputs, not the data): relative error of the linear approximation 0.077 at t = 0.01, 0.38 at 0.05, 0.73 at 0.1.
| ID | Prediction | Made by |
|---|---|---|
| D7(a) | heis-proj AUC stays flat or rises slightly as t falls from 0.1 to 0.01 | Outside reviewer; agent agrees (γ₀ = 1/(30·Var φ) cancels the t² factor, so the kernel has a finite t → 0 limit) |
| D7(b) | g_gen falls toward 1 to 3 as t falls | Outside reviewer |
| D7(b′) | g_gen stays between 3 and 5 at every t: the limit kernel uses the metric AᵀA, not RBF's isotropic one, so it stays a fixed distance from the tuned RBF | Agent (low to moderate) |
| D7(c) | The linear control matches heis-proj within 0.005 AUC at t ≤ 0.05 | Outside reviewer; agent agrees for t = 0.01 only (linearisation error 0.38 at t = 0.05) |
| D7(d) | The linear control matches heis-proj at its selected t = 0.1 within 0.01 AUC | Agent (low: the feature-level error at t = 0.1 is large, but the AUC may still agree) |
| D7(e) | t = 0.1 fixed with C tuned reproduces E1 heis-proj exactly (E1 chose t = 0.1 in 15/15 folds) | Agent (sanity check; high) |

### D7 results seen, then Revision 5b (2026-11-27 11:31 EET; post-hoc, labelled; before the follow-up runs)
- **Seen:** heis-proj at fixed t (15 folds, C ∈ {1 … 10⁴}): t = 0.1: 0.9038 (identical to E1, D7(e) confirmed); t = 0.05: 0.9112; t = 0.03: 0.9049; t = 0.01: 0.8746. C = 10⁴ (the edge) in 15/15 folds for every t ≤ 0.05. Linear control (γ₀ on A·x): 0.9079, C = 10 in 15/15.
- **Why the reviewer's and my reading failed:** γ₀ is set from the pooled variance of the Pauli features, dominated by their fixed offsets, so it does not rescale with t. The heis-proj kernel at small t ≈ exp(−γ₀·t²·‖A(x − x′)‖²): an RBF on A·x whose bandwidth is set by t.
- **Follow-up (post-hoc diagnostic, never a headline):** for each t ∈ {0.01, 0.03, 0.05, 0.1}, the linear control with γ fixed per fold to γ₀(t)·t² (γ₀ from that fold's quantum training features), and both heis-proj and the matched control on an extended C grid {10², …, 10⁶} (C was edge-bound).
| ID | Prediction | Made by |
|---|---|---|
| D8(a) | The γ-matched linear control is within 0.005 AUC of heis-proj at t = 0.01 and 0.03 (same C grid) | Agent (moderate to high) |
| D8(b) | At t = 0.1 the matched control differs from heis-proj by more than at t = 0.01 (linearisation error 0.73), but by < 0.01 | Agent (low) |
| D8(c) | With C up to 10⁶, heis-proj at t = 0.01 recovers to within 0.01 of its t = 0.05 value | Agent (moderate) |

## Step 8 outcomes (E2 and the small-t diagnostic; 2026-11-27 13:08 EET; appended, no prediction edited)
All on the 15 E1 folds unless stated. ΔAUC with 90% Nadeau–Bengio CI.
| ID | Prediction | Result | Verdict |
|---|---|---|---|
| H2(a) | Tuned ZZ vs tuned angle within 0.02 | angle-fid − zz-fid = +0.0022 [−0.0051, +0.0094] | **Confirmed** |
| H2(b) | At s = 1, ZZ trails angle by > 0.05 (quantile pipeline) | zz-fid-s1 0.7338 vs angle-fid-s1 0.8922: −0.158; zz at s = 1 vs tuned: −0.168 [−0.211, −0.124]; mean off-diagonal 0.0018 | **Confirmed** |
| H2(c) | Ring vs linear < 0.01 | −0.0030 [−0.0096, +0.0037] (ring after its C shift; −0.0006 before) | **Confirmed** |
| H2(d) | Amplitude kernel = poly-2 twin within 0.005 | max per-fold |Δ| 0.00011, same C selected | **Confirmed** (TR-T8 passes) |
| H2(e) | VQC entanglement none vs linear < 0.02 | none − linear = **+0.081** [+0.051, +0.111], 5/5 folds (seed 2026; 1 setting each) | **Refuted**: removing entanglement helped the VQC |
| H2(f) | Tuned angle Gram corr > 0.98 with RBF at matched γ = s²/4 | median 0.999999 (min 0.9995) | **Confirmed** |
| H2(g) | heis-proj vs product twin |Δ| < 0.01 | prod-proj − heis-proj = +0.0036 [−0.0078, +0.0151] (prod-proj after its s shift) | **Confirmed on the point estimate**; the CI is wider than ±0.01 |
| H2(h) | E2g changes < 0.013 | rot7 +0.0026, rot99 −0.0119 [−0.0227, −0.0010], perm11 −0.0034 (5 folds) | **Confirmed, narrowly**: rot99 is just inside and its CI excludes 0 |
| Reviewer H2 | ZZ and angle Gram corr > 0.98 at tuned scale | 0.946 (fold 0, zz s = 0.03 vs angle s = 0.3; one fold) | **Refuted** (one fold) |
| Reviewer H2 | Ring vs linear within 0.005 | −0.0030 | **Confirmed** |
| D5 on the experiment rows | Pair term changes the Gram but not AUC | zz-fixedpair: Gram corr 0.96 with zz-fid (fold 0), ΔAUC +0.0060 [−0.0051, +0.0172]; zz-noquad: Gram corr 1.000, ΔAUC −0.0001 | **Confirmed**: the data-dependent entangling term is present but unused |
| D7(a) | heis-proj AUC flat or rising as t falls | E1 C grid: 0.904, 0.911, 0.905, 0.875 (t = 0.1 to 0.01; C at 10⁴ edge for t ≤ 0.05); C ≤ 10⁶: 0.904, 0.911, 0.910, 0.905 | **Confirmed only with C extended**; the t = 0.01 drop was C-limited |
| D7(b) | g falls to 1 to 3 (reviewer) | 3.99 (t = 0.1), 1.99, 2.12, 2.21 | **Confirmed** |
| D7(b′) | g stays 3 to 5 (agent) | as above | **Refuted** |
| D7(c) | Plain linear control (γ₀ on A·x) within 0.005 of heis-proj at t ≤ 0.05 | control 0.9079 vs 0.9112 / 0.9049 / 0.8746 | **Refuted at t = 0.01** (the plain control's bandwidth is not heis-proj's; see D8) |
| D7(d) | Plain control within 0.01 of heis-proj at t = 0.1 | +0.0041 | **Confirmed** |
| D7(e) | t = 0.1 fixed reproduces E1 | identical per fold | **Confirmed** |
| D8(a) | Bandwidth-matched control within 0.005 at t = 0.01 and 0.03 | E1 C grid: t = 0.01 −0.0012, t = 0.03 −0.0079; C ≤ 10⁶: t = 0.03 +0.0016, t = 0.01 −0.0067 (both arms at C = 10⁶ edge); t = 0.05: −0.0002 / −0.0007 | **Mixed**: holds wherever neither arm is C-edge-bound (t = 0.05 both grids, t = 0.03 C ≤ 10⁶, t = 0.01 E1 grid); fails where C binds |
| D8(b) | At t = 0.1 matched control differs more than at 0.01, but < 0.01 | +0.0086 [+0.0003, +0.0168]: the classical control is slightly better | **Confirmed** |
| D8(c) | With C ≤ 10⁶, heis-proj at t = 0.01 recovers to within 0.01 of t = 0.05 | 0.9054 vs 0.9112 (−0.0058) | **Confirmed** |
- **Bearing on the headline (E1):** heis-proj at fixed t = 0.05 (seen on test folds; not a tuning) scores 0.9112, ΔAUC vs RBF +0.0033 [−0.0078, +0.0144]. The capped headline understates heis-proj by about 0.007 AUC, and the equivalence with RBF holds either way.

## Revision 6 (2026-11-27 13:19 EET, Step 8 outside review; appended before any E3 run)
E3 grid rule fixed now: s, t grids × √(10/n); RBF γ grid × 10/n. Shots arms: zz-fid tuned and heis-proj tuned at 1000 shots per circuit (fidelity: per Gram entry; projected: per Pauli basis), tuned under noise.
| ID | Prediction | Made by |
|---|---|---|
| H3(h) | At n = 10 with 1000 shots, heis-proj (tuned under shots) loses > 0.01 AUC against its exact version, and its selected t rises (t > 0.1 in more than half the folds) | Outside reviewer |
| H3(h′) | At n = 10 with 1000 shots, zz-fid (tuned) loses < 0.01 AUC against exact | Agent (moderate) |
| H3(i) | With scaled grids, no tuned arm hits a grid edge in more than half the folds at any width | Agent (low to moderate) |
| D9 | Fisher-metric RBF control matches zz-fid within 0.003 AUC (reviewer); within 0.005 (agent, because 2 reps make F position-dependent) | Reviewer / agent |
| D10 | The linear control built from rotation seed 99's A drops by about 0.012 vs seed 2026's on the seed-2026 folds (reviewer); agent: same sign, within 0.005 of the quantum drop | Reviewer / agent |
| D11 | The entangled VQC ends with a higher final training loss than the CNOT-free one (trainability) rather than a similar loss (inductive bias) | Agent (moderate); the reviewer gave the test |

## Step 9 outcomes (E3 and side checks; 2026-11-27 14:22 EET; appended, no prediction edited)
Final rows after the edge rule (grid-1/2 rows in results/e3_grid1_*.csv). ΔAUC vs RBF on the same n features, 15 folds.
| ID | Prediction | Result | Verdict |
|---|---|---|---|
| H3(a) | At s = 1 the mean off-diagonal ZZ kernel falls with every width step, roughly geometrically | 0.304, 0.084, 0.023, 0.0065, 0.0018 (n = 2 to 10; about ×0.27 per 2 qubits) | **Confirmed** |
| H3(b) | At s = 1 the ZZ shortfall vs RBF grows with n (Spearman ρ > 0.8) | −0.134, −0.179, −0.150, −0.168, −0.174; ρ = 0.40 | **Refuted**: the shortfall is already −0.134 at n = 2, where the kernel is not concentrated (off-diagonal 0.30) |
| H3(c) | Tuned s falls with n; ZZ within 0.02 of RBF at every n | selected s 0.022, 0.047, 0.039, 0.034, 0.030; ΔAUC −0.002, +0.000, −0.008, −0.008, −0.007 | **First part refuted at n = 2, holds for n ≥ 4; second part confirmed** |
| H3(d) | n = 10, s = 1: > 10⁴ shots per entry for 10% relative SE | 55,640 | **Confirmed** |
| H3(e) | Tuned scale, n = 10: < 10³ shots | 37 | **Confirmed**, but see H3(h′): this criterion understates the shots needed |
| H3(f) | Tuned ZZ scale ∝ 1/√n | for n ≥ 4 the selection stays on the same grid position (0.03·√(10/n)), so it follows √(10/n); n = 2 one step lower | **Confirmed for n ≥ 4** (partly by construction of the grid rule) |
| H3(g) | Projected off-diagonal spread decays more slowly than zz-fid's at default settings; its advantage at 10 qubits shrinks at fixed shots | heis-proj t = 1 off-diagonal mean 0.34 to 0.27 (n = 4 to 10) vs zz-fid s = 1 0.084 to 0.0018; heis-proj − zz-fid: +0.0023 exact, −0.0010 at 1000 shots | **Confirmed** |
| H3(h) | 1000 shots: heis-proj loses > 0.01 and its t rises | −0.031 [−0.049, −0.014]; t = 0.5 in 10/15 folds (exact: 0.1 in 15/15) | **Confirmed** |
| H3(h′) | 1000 shots: zz-fid loses < 0.01 | −0.028 [−0.044, −0.012]; selected s rises 0.03 → 0.1 and C falls to 1 in 15/15 | **Refuted** |
| H3(i) | Scaled grids: no tuned arm at an edge in > half the folds | 9 arms triggered the edge rule (heis-proj t at n = 4, 6, 8 exact and shots; zz-fid C at n = 2, 4; RBF γ and C at n = 4) | **Refuted**: heis-proj wants *smaller* t at small n, the opposite of the √(10/n) rule |
| D9 | Fisher-metric RBF control within 0.003 (reviewer) / 0.005 (agent) of zz-fid | +0.0006 [−0.0042, +0.0054] | **Confirmed** (point estimate within both) |
| D10 | Control from rot-99's A drops ≈ 0.012 (reviewer); same sign within 0.005 of the quantum drop (agent) | control rot99 −0.0051, rot7 −0.0058 (quantum: −0.0119, +0.0026) | **Refuted, both**: at t = 0.1 the linear limit does not explain the seed sensitivity (linearisation error 0.73 there) |
| D11 | Entangled VQC ends with a higher training loss (trainability) | final loss 0.545 (entangled) vs 0.486 (CNOT-free); constant model 0.645; gradient norm 0.126 vs 0.207 | **Confirmed**: underfitting, not inductive bias |


## Revision 7 (2026-11-27 14:58 EET, Step 9 outside review; appended before any Step 10 run)
All at n = 10, seed-2026 or 15-fold as stated. Shots arms are tuned under noise as in E3.
| ID | Prediction | Made by |
|---|---|---|
| H4(b′) | zz-fid at 100 shots loses clearly more than at 1000 shots (−0.034): per-entry σ ≈ 0.044, noise floor 2σ√N ≈ 2.5 | Reviewer |
| H4(b″) | zz-fid at 100 shots: ΔAUC vs exact ≈ −0.07 (range −0.04 to −0.12). heis-proj at 100 shots: ≈ −0.06 (range −0.03 to −0.11) | Agent (moderate) |
| H4(c) | heis-proj's selected t rises again at 100 shots (more folds at t ≥ 0.5 than at 1000 shots) | Reviewer; agent agrees |
| H4(d) | fidelity at 7 shots (the same total shots as projected at 1000): AUC ≈ 0.75 (range 0.60 to 0.82) | Agent (moderate) |
| H4(e) | Noisy fidelity Gram: minimum eigenvalue ≈ −0.8 at 1000 shots and ≈ −2.5 at 100 shots (≈ −2σ√N); clipping removes ≈ 1.4% (1000) and ≈ 4.5% (100) of the Frobenius norm | Agent (low to moderate) |
| H4(f) | Spectral truncation (λ > 2σ√N on the exact Gram) gives an AUC within 0.015 of the 1000-shot noisy AUC (0.874), i.e. the shot loss is the loss of small eigen-directions | Reviewer's hypothesis; agent 55% |
| H4(g) | The projected kernel's shot saving holds: 3N vs N(N−1)/2 circuits = 133× for the training Gram (arithmetic) | Reviewer |
| H4(h) | Trained kernel: training-subsample alignment rises, test-fold AUC change ≤ +0.005, CI includes 0 (as H4(a)) | Agent (moderate) |
| H6(c) | RBF spectral clustering ARI < 0.1, so H6(a) is uninformative (as the plan says) | Agent (low to moderate) |
| D12 | At n = 2, s = 1 the mean kernel value against input distance is non-monotone (rises again at large distance): aliasing | Reviewer; agent 70% |
| D13 | Linearisation error ‖φ(x) − φ(0) − tAx‖/‖tAx‖ at t = 0.1 is at least 1.5× larger at n = 4 than at n = 10 | Reviewer's lead hypothesis; agent 50% |
| D14 | t*·‖A‖ (selected t times ‖A‖_F/√n) is constant across n within ±30% | Reviewer's second hypothesis; agent 40% |
| D15 | Rotation-seed control at matched t = 0.05: AUC range across seeds 7, 99, 2026 stays ≤ 0.01 (the linear limit still does not explain the quantum seed spread of 0.014) | Agent 60% |


## Step 10 outcomes (2026-11-27 15:56 EET; appended, no prediction edited)
Seeds and folds as stated; n = 10; ΔAUC against the kernel's own exact version unless noted; 90% Nadeau-Bengio CI.
| ID | Prediction | Result | Verdict |
|---|---|---|---|
| H4(a) | Trained kernel does not beat tuned fixed ZZ by > 0.01 | +0.0004 [−0.0155, +0.0163], 5 folds; alignment on the subsample 0.0078 → 0.0380; centred alignment on all training rows 0.066 → 0.135 | **Confirmed** |
| H4(b) | Fixed tuned ZZ loses < 0.01 at 1000 shots and < 0.03 at 100 | −0.028 at 1000, −0.040 at 100 | **Refuted** (both) |
| H4(b′) | 100 shots lose clearly more than 1000 (reviewer) | zz-fid −0.040 vs −0.028: difference −0.012 [−0.031, +0.008]; heis-proj −0.045 vs −0.031: −0.014 [−0.030, +0.003] | **Not confirmed**: direction right, not distinguishable at 15 folds |
| H4(b″) | zz-fid ≈ −0.07 (−0.04 to −0.12); heis-proj ≈ −0.06 (−0.03 to −0.11) at 100 shots | −0.040 [−0.062, −0.017]; −0.045 [−0.069, −0.020] | **zz-fid refuted** (just below the range), **heis-proj confirmed** (low end) |
| H4(c) | heis-proj t rises again at 100 shots | t = 0.5 in 14/15 and 1 in 1/15 (1000 shots: t ≥ 0.5 in 10/15; exact 0.1 in 15/15) | **Confirmed** |
| H4(d) | Fidelity at 7 shots ≈ 0.75 (0.60 to 0.82) | 0.832 (C = 0.01 or 0.1 in 15/15); −0.070 [−0.090, −0.049] | **Refuted** (better than predicted): heavy regularisation keeps most of the AUC |
| H4(e) | Noisy fidelity Gram min eigenvalue ≈ −0.8 (1000) and −2.5 (100); clipping removes 1.4% and 4.5% | −0.39 and −1.36 (7 shots −5.5); clipping 2.0%, 7.7% (7 shots 29.6%). Projected Grams PSD (min eigenvalue ≥ 0), no clipping | **Refuted numerically** (eigenvalue half, clipping 1.5× larger): I used σ at the exact-optimal scale (K̄ = 0.73) but the noisy fit tunes to s = 0.1, where the measured noise norm is 0.48 |
| H4(f) | Truncating the exact Gram at the noise floor gives an AUC within 0.015 of the noisy AUC | at the noisy fit's s = 0.1: truncated 0.8791 vs noisy 0.8736 (+0.0055 [−0.0011, +0.0121]). At the exact-optimal s: truncated 0.8598 vs noisy-at-that-s 0.8536 (+0.0062 [−0.0142, +0.0265]); exact 0.9015 | **Confirmed**, with the decomposition in DECISIONS (Findings draft E4) |
| H4(g) | 3N vs N(N−1)/2 circuits: 133× | 133.2× (training), 159.9× with test rows; equal totals: projected better by 0.041 [0.015, 0.066] (fidelity 7 shots vs projected 1000) and 0.031 [0.013, 0.048] (fidelity 1000 vs projected 133,000) | **Confirmed** |
| H4(h) | Alignment rises, test AUC change ≤ +0.005 | as H4(a) | **Confirmed** |
| H6(c) | RBF spectral ARI < 0.1 (H6(a) uninformative) | RBF 0.0008, heis-proj −0.0012, zz-fid tuned 0.0028, zz-fid s = 1 −0.0057, k-means 0.0006 | **Confirmed**: H6(a) uninformative; H6(b) holds only trivially |
| D12 | Kernel vs distance non-monotone at n = 2, s = 1 | mean K 0.50 (d = 0.3) → 0.25 (d ≈ 1.1 to 1.3) → 0.33 (d ≈ 2.1) → 0.25 (d = 3.1); tuned s monotone (0.9993 → 0.9683) | **Confirmed** (modest: rise of 0.08 over the trough) |
| D13 | Linearisation error ≥ 1.5× larger at n = 4 than n = 10 at t = 0.1 | 0.725 vs 0.709 (ratio 1.02); same at t = 0.05, 0.03, 0.01 | **Refuted** |
| D14 | t*·‖A‖ constant across n (±30%) | 0.184, 0.168, 0.144, 0.250 (n = 4, 6, 8, 10) | **Not evaluable**: t* at n = 4, 6, 8 is the grid's bottom edge by construction (0.05·√(10/n)), and n = 10 sits at the t = 0.1 cap |
| D15 | Rot-seed control at t = 0.05 varies ≤ 0.01 across seeds | grid 1 (C to 1e4, edge 5/5): range 0.016; grid 2 (C to 1e5, still edge-bound): 0.9073, 0.9037, 0.9081, range 0.0044 | **Inconclusive**: result depends on the C grid, both edge-bound |
| (mine, Step 9 Q3) | Within-feature sd of the Pauli features is larger at smaller n | 0.121, 0.112, 0.123, 0.108 at t = 0.1 (n = 4, 6, 8, 10) | **Refuted** |

## Revision 8 (2026-11-27 17:03 EET, Step 11 Gate C stability check; written before scripts/step11_stability.py ran)
One extra outer seed (2029, 5 folds, same 1000 rows, new partitions, final grids). 5 folds have about √3 times the 15-fold standard error, so the criteria are:
- **Flip (sign):** a 15-fold Δ whose 90% CI excluded 0 has the opposite sign on seed 2029.
- **Flip (equivalence):** a 15-fold Δ reported "within ±0.01" has |Δ| > 0.025 on seed 2029.
- **Flip (shots):** a shot loss vs own exact version of ≥ 0.02 at 15 folds is < 0.005 on seed 2029.
- Anything else is "stable". Agent's prediction: no conclusion flips (moderate); the most likely to move is heis-proj vs RBF on E1 (Δ −0.004, CI ±0.011), because its grid-1 verdict differed.

## Step 11 outcome (2026-11-27 17:26 EET; appended, no prediction edited)
| ID | Prediction | Result | Verdict |
|---|---|---|---|
| Revision 8 | No conclusion flips on seed 2029 (5 folds) | 0 of 20 checks flip (results/s11_stability.csv). Largest moves: heis-proj 100 shots vs exact −0.045 → −0.057; zz-fid 1000 shots −0.028 → −0.036; heis-proj vs RBF −0.004 → −0.001. z-only minus zz-fid's seed-2029 CI excludes 0 (+0.0072 [+0.0007, +0.0137]); at 15 folds it did not | **Confirmed** |
The full scoreboard of every pre-registered prediction (agent and reviewer) is FINDINGS.md §4.

## Revision 9 (Gate C review, Fri 27 Nov 23:50): scoring rule
The outcome tables above keep the verdicts as first scored. FINDINGS.md §4 now scores "within ±X" predictions strictly (Confirmed only if the 90% CI lies inside ±X; Inconclusive if only the point estimate does). Nine verdicts change from Confirmed to Inconclusive: H2(g), H2(h), H4(a), H4(h), D7(d), D8(b), D9, Rev. H1 ZZ, Rev. H2 ring. Strict tally 36 / 21 / 13 / 4; lenient tally 45 / 21 / 4 / 4. Blind vs already-seen counts use the classification written above ("Blind or nearly blind" and the pilot-evidence table).
