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
