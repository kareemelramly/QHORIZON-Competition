# DECISIONS_REPORT: Q//Horizon 2026 design decisions

**Team:** Kareem Abdellatif (sole member)
**Session:** 26 Nov 2026, 21:21 to 22:05 Cairo, with an AI assistant (Claude, Anthropic)
**Deadline:** 28 Nov 2026, 23:59 Cairo

> **Note on sources.** The competition PDF and `QHORIZON_AGENT_KIT.md` were **not available** to the assistant during the session. The PDF facts below come from the team lead: "any framework you like (for example Qiskit or PennyLane)". Every kit file or section named here is **unverified**. It is the assistant's best guess at where the decision lands, using the naming pattern from the session brief (e.g. `Part C, steps/step_01_dataset.md`). Before applying section 11, match each entry to the real kit heading.

---

## 1. Summary

- **Story:** "On real diabetes data, we tested whether entanglement makes a quantum kernel learn anything a classical kernel can't, and we show why." Trainable kernels are out of scope.
- **Dataset:** Pima Indians Diabetes, 768 rows, 8 features, so 8 qubits with no feature reduction. Zeros in five columns are treated as missing and imputed from training-fold statistics only.
- **Models:** two fixed fidelity kernels with SVM. The separable kernel is `z_feature_map`. The ZZ kernel is `zz_feature_map` with `entanglement="linear"`. Both use reps=2 and the same scale s, so entanglement is the only difference. Baselines are RBF SVM and LogReg on the same features.
- **Evaluation:** nested CV. The outer loop is 10 × stratified 5-fold (50 paired scores); the inner loop is stratified 5-fold with an equal search budget per model. Primary metric is ROC-AUC. Statistics use the Nadeau–Bengio corrected t-test plus TOST equivalence at ±0.02 AUC.
- **Experiments:** E1 model comparison, E2 entanglement on/off, E3 scale sweep, E4 Gram geometry (Huang g_CQ, Bowles d(G|G′), kernel-target alignment), E5 off-diagonal kernel statistics.
- **Stack:** Qiskit 2.6.2 and qiskit-machine-learning 0.9.1, exact statevector simulation on a laptop CPU.
- **E1 status:** implemented and run. All five model pairs are equivalent within ±0.02 AUC, but the ZZ result is limited by the scale grid (OPEN item Q1).
- **Cut:** VQC, the feature-permutation check, hardware, trainable kernels. Code freeze Friday 12:00; core results Friday 20:00; no new experiments after Saturday 14:00.

---

## 2. Decisions table

"Kit sections affected" are unverified (see the note at the top).

| # | Topic | Decision | Status | Reason | Rubric line served | Kit sections affected |
|---|---|---|---|---|---|---|
| 1 | Team interests and story | Medical domain. Honest-benchmark story: "On real diabetes data, we tested whether entanglement makes a quantum kernel learn anything a classical kernel can't, and we show why." Trainable kernels removed from the headline. | AGREED | Doesn't depend on quantum winning. Targets both tiebreakers. Trainable kernels are too slow to build in the time left, and the Schuld literature calls them largely unexplored (team lead's reading). | Fair comparison 20; depth 15; presentation 15 | Part A project overview / goal statement; presentation step |
| 2 | Dataset | Pima Indians Diabetes, pinned CSV with SHA-256 check. No PCA. | AGREED | 8 features = 8 qubits. Headroom above majority class (65.1%). Small N is fine because statevector cost is linear in N. | Working & reproducible 20; quantum design justified 20 | Part C `steps/step_01_dataset.md` (replace candidate search with confirmation of Pima) |
| 3 | Research question and hypotheses | One question, four hypotheses H1 to H4 (section 4). H1 compares ZZ against both LogReg and RBF. H3's small-scale behaviour is an open empirical question, not a prediction. | AGREED | Each hypothesis is falsifiable and maps to one experiment. | Depth 15; fair comparison 20 | Research question section; experiments steps |
| 4 | Preprocessing | Zeros to NaN in glucose, blood pressure, skin thickness, insulin, BMI. Median imputation, MinMax to [0, 1] and clipping, all fitted on outer-train rows. Quantum input is s·x. The s grid includes π/2 (max angle 2s ≈ π). | AGREED (grid size OPEN, Q1) | Prevents leakage; gives the same features to every model. | Working & reproducible 20; fair comparison 20 | Preprocessing step (feature reduction step becomes "none, 8 qubits") |
| 5 | Quantum models | Fidelity-kernel SVMs. `sep` = `z_feature_map(8, reps=2)`. `zz` = `zz_feature_map(8, reps=2, entanglement="linear")` with Qiskit's default pair term (π−x)(π−y). No ansatz, no optimiser, no trainable parameters. The reps=1 closed form Π cos²(xᵢ−x′ᵢ) goes on a slide; experiments use reps=2. | AGREED | One factor differs between the two kernels. The separable arm is provably a classical kernel. | Quantum design justified 20; depth 15 | Quantum model step; remove VQC/ansatz steps |
| 6 | Classical baselines | RBF SVM and LogReg on the same 8 processed features. No separate "classical ceiling" (no reduction, so they are the ceiling). Gradient boosting as a reference row only if it takes under 15 minutes. | AGREED | Same features and protocol for every model. LogReg is the strongest simple model on Pima. | Fair comparison 20 | Classical baseline step |
| 7 | Experiments | E1 to E5 as in section 6, one factor varied each. E4 is computed from Gram matrices E3 already produces. | AGREED | Every experiment answers one hypothesis; E3, E4 and E5 share one sweep. | Depth 15; fair comparison 20 | Experiments steps E1 to E5 |
| 8 | Evaluation | Outer 10 × stratified 5-fold (seed 2026), inner stratified 5-fold with identical splits for all models, equal configuration count per model. ROC-AUC primary; also balanced accuracy, accuracy, sensitivity, specificity. Nadeau–Bengio corrected t-test plus TOST, margin ±0.02 AUC, α = 0.05. | AGREED | With 5 seeds, Wilcoxon can't reach p < 0.05 two-sided (minimum 0.0625). Fold-to-fold std is about 0.03 AUC, larger than the expected gaps. | Fair comparison 20; code & report 10 | Evaluation step; results/statistics section of report template |
| 9 | Framework and tools | Qiskit 2.6.2, qiskit-machine-learning 0.9.1, scikit-learn, exact statevectors (no shots), laptop CPU. Versions pinned in `requirements.txt` and logged per run. | AGREED | The PDF allows any framework. Full E1 takes about 8 min on 2 cores. | Working & reproducible 20 | Environment/setup step |
| 10 | Team roles | Kareem Abdellatif owns everything. The role split is replaced by a "can I explain it" checklist (section 7). Full AI-use disclosure in the README and report. | AGREED | Solo team; Q&A defence depends on the author understanding every method. | Presentation 15; code & report 10 | Roles / "who did what" section; AI disclosure section |
| 11 | Presentation angle | Provisional headline: "Entanglement doesn't help on Pima; the quantum kernels sit geometrically close to classical ones, and at large scale they concentrate, which explains why." The fallback is the same story. If ZZ wins, report it with its CI and g_CQ and don't call it an advantage. Final wording after E1 and E4. | AGREED (provisional) | The story holds whichever way the result goes. | Presentation 15; depth 15 | Presentation step; slide outline |
| 12 | Process | Cut VQC and the permutation check now. Code freeze Friday 12:00; core results E1 to E5 Friday 20:00; no new experiments after Saturday 14:00; Saturday is for the report and slides. Assistant drafts, Kareem reviews and runs; tests and smoke run before every full run. | AGREED | Solo team, about 50 hours left at decision time. | All lines (finishing) | Workflow/authority section; cut list; schedule |

---

## 3. Dataset decision

**Chosen:** Pima Indians Diabetes Database.

**Source.** The original owner is the National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK), and the data was donated by V. Sigillito (Johns Hopkins APL). First use: Smith, J. W., Everhart, J. E., Dickson, W. C., Knowler, W. C. & Johannes, R. S. (1988), "Using the ADAP learning algorithm to forecast the onset of diabetes mellitus", *Proc. Symp. Computer Applications and Medical Care*, 261–265.

**Exact loading method.**
- File: `data/pima.csv`, committed to the repository.
- Origin: `https://raw.githubusercontent.com/jbrownlee/Datasets/master/pima-indians-diabetes.data.csv`.
- Hash: SHA-256 `6bfe5d0f379d17a0e0819b996407e3c09bf80febd4287f2ed212190dfff154af`.
- Loader: `qh.data.load_pima()` raises an error if the hash differs. The file has no header; the columns are pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, pedigree, age, outcome.
- OpenML dataset 37 is a likely equivalent copy but is **unverified** (blocked from the assistant's workspace).

**Verified facts** (loaded and counted on 26 Nov; also enforced by `tests/test_kernels.py::test_data_facts`):

| Fact | Value |
|---|---|
| Rows | 768 |
| Features | 8 (all numeric) |
| Classes | 0: 500, 1: 268 (34.9% positive) |
| Majority-class accuracy | 0.651 |
| Zeros treated as missing | glucose 5, blood_pressure 35, skin_thickness 227, insulin 374, bmi 11 |
| Rows with at least one missing value | 376 |
| Population | women aged at least 21, of Pima heritage (from the original documentation) |

**Why chosen.** It has 8 features, which maps to 8 qubits with no PCA, so no reduction choice can confound the comparison. There is headroom above the majority class: LogReg reaches ROC-AUC 0.836 in E1. It isn't trivially easy, because fold-to-fold variation (~0.03 AUC) is comparable to the gaps between models. The size has no runtime risk under statevector simulation. It fits the medical story. As the team lead specified, the report states that an AI assistant suggested this dataset.

**Rejected candidates.** None were formally compared. The team lead chose Pima directly, and the brief's 4-to-6 shortlist step was skipped by decision.

**Limitations to state in the report:**
- A single population, women only.
- 49% of insulin values are missing, and median imputation flattens that feature.
- The name and history of this dataset may come up in Q&A; one slide on provenance and limits is planned.

---

## 4. Research question and hypotheses

**Question.** On the Pima data, does entanglement make a fidelity quantum kernel learn anything a classical kernel can't, and what explains the answer?

| ID | Hypothesis | Experiment | Predicted outcome |
|---|---|---|---|
| H1 | The ZZ kernel does not beat the best classical models. It is compared against LogReg (the strongest classical model, since Pima is close to linear: LogReg ≥ RBF) and against RBF. Rationale (team lead's reading of Bowles et al. 2024, not checked by the assistant): angle embeddings are biased against linear decision boundaries. | E1 | Both quantum kernels ≤ LogReg in ROC-AUC, and ZZ within ±0.02 of RBF and LogReg (TOST p < 0.05). Falsified if ZZ − LogReg > 0 with the 90% CI excluding 0. |
| H2 | Removing entanglement makes no practical difference. | E2 | \|AUC(zz) − AUC(sep)\| < 0.02 at each kernel's best scale (TOST p < 0.05). Falsified if the corrected t-test shows a difference with the CI outside ±0.02. |
| H3 | At large scale s, off-diagonal kernel values collapse toward 0 (concentration) and AUC falls. Small s is an **open empirical question**, not a prediction. As s → 0 the ZZ pair term (π−sx)(π−sy) → π², a fixed data-independent entangler, so it isn't obvious the ZZ kernel approaches a near-linear kernel. | E3 + E5 | Mean off-diagonal K falls and AUC drops as s rises past about π/2. Small-s behaviour will be reported as observed. |
| H4 | Both quantum Gram matrices are geometrically close to a classical kernel at the scales that perform well. | E4 | Small g_CQ (Huang et al.) and small d(G\|G′) (Bowles et al.) against RBF and linear kernels at the selected s. Larger values appear only at scales where AUC is poor. |

---

## 5. Model specification

**Preprocessing pipeline.** It is fitted per outer fold, on outer-train rows only (`qh.data.make_preprocessor`):
1. Zeros become NaN in glucose, blood_pressure, skin_thickness, insulin, bmi. Pregnancies = 0 stays a real value.
2. `SimpleImputer(strategy="median")`.
3. `MinMaxScaler()` to [0, 1].
4. Clip to [0, 1], so test rows outside the training range stay in the encoding range.
5. Quantum models only: multiply by the scale s.

**Quantum models.**

| Property | `sep` (separable angle kernel) | `zz` (ZZ kernel) |
|---|---|---|
| Circuit | `z_feature_map(8, reps=2)`: per rep, H then P(2·s·xᵢ) on each qubit | `zz_feature_map(8, reps=2, entanglement="linear")`: the same single-qubit layer plus ZZ phase terms on neighbours (i, i+1) with φ(xᵢ, xⱼ) = (π − s·xᵢ)(π − s·xⱼ), Qiskit's default |
| Qubits | 8 | 8 |
| Entanglement | none (product state) | linear chain, 7 pairs per rep (set explicitly; Qiskit's default is "full") |
| Kernel | fidelity, K(x, x′) = \|⟨φ(x)\|φ(x′)⟩\|² | same |
| Simulation | exact statevector: one simulation per sample, K = \|ΦΦ†\|², checked against `FidelityStatevectorKernel` in tests | same |
| Classifier | `SVC(kernel="precomputed")` | same |
| Trainable parts / optimiser | none (s and C chosen by inner CV) | none |
| Note | At reps=1 the kernel equals Π cos²(xᵢ − x′ᵢ) exactly (tested). This is a slide derivation, not used in experiments. | Feature order sets the chain neighbours. Fixed to the dataset's column order; permutation check cut. |

**Classical baselines** (same processed features, no scale factor):
- RBF SVM, `SVC(C, gamma)`.
- Logistic regression, `LogisticRegression(C, max_iter=5000)`.
- Optional reference row: gradient boosting, only if it takes under 15 min, reported outside the head-to-head comparison.

**Search grids** (current code, 36 configurations per model; see Q1):

| Model | Grid |
|---|---|
| sep, zz | C ∈ {0.01, 0.1, 1, 10, 100, 1000} × s ∈ {0.1, 0.2, 0.4, 0.8, 1.2, π/2} |
| RBF | C (same 6) × γ ∈ {0.03, 0.1, 0.3, 1, 3, 10} |
| LogReg | 36 log-spaced C in [10⁻³, 10³] |

---

## 6. Experiment plan changes

The kit's original E1 to E5 definitions were not seen, so each entry says what the experiment must become; compare it with the kit's version when applying.

| ID | Action | Specification |
|---|---|---|
| E1 | CHANGE (implemented) | **Factor:** model (sep, zz, rbf, logreg). Protocol as in topic 8. Code: `run_e1.py`. Outputs: `results/e1_folds.csv`, `e1_summary.csv`, `e1_tests.csv`, `e1_env.json`. |
| E2 | CHANGE | **Factor:** entanglement on/off (zz vs sep), with reps, scale grid, C grid and splits all identical. Report the paired AUC difference with the corrected t-test and TOST, at the selected s and also per fixed s. The selected-s comparison can reuse the E1 fold results. |
| E3 | CHANGE | **Factor:** scale s on a wide log grid (proposed: 0.01 to π, about 12 values), for both quantum kernels at fixed best C per s, using the same outer folds. Save the Gram matrices for E4 and E5. |
| E4 | CHANGE | **Factor:** none new; it's an analysis of the E3 Gram matrices. Three metrics: (1) Huang et al. geometric difference g_CQ = √‖√K_Q K_C⁻¹ √K_Q‖_∞ (normalise tr K = N; regularise K_C) against RBF and linear kernels; (2) Bowles et al. (arXiv:2403.07059, Sec. VI C, Fig. 17): rescale both Gram matrices to [0, 1], then d(G\|G′) = Σᵢⱼ(Gᵢⱼ − G′ᵢⱼ)² / \|G\|; (3) kernel-target alignment ⟨K, yyᵀ⟩_F / (‖K‖_F ‖yyᵀ‖_F) with y ∈ {±1}. Cite each metric to its own source. |
| E5 | CHANGE | **Factor:** scale s (from E3). Off-diagonal statistics of K (mean, std, quantiles) against s for sep and zz, to show concentration at large s. Plotted next to E3's AUC curve. |
| VQC | DROP | Cut 26 Nov. |
| Feature-permutation check | DROP | Cut 26 Nov. |

**E1 results (run 26 Nov, 50 outer folds, 480 s on 2 cores):**

| Model | ROC-AUC | Balanced accuracy | Sensitivity | Specificity |
|---|---|---|---|---|
| RBF | 0.842 ± 0.030 | 0.713 | 0.545 | 0.881 |
| sep | 0.841 ± 0.030 | 0.712 | 0.537 | 0.886 |
| LogReg | 0.836 ± 0.031 | 0.712 | 0.536 | 0.888 |
| zz | 0.834 ± 0.029 | 0.707 | 0.534 | 0.880 |

| Pair | ΔAUC | 90% CI | p (difference) | p (TOST, ±0.02) |
|---|---|---|---|---|
| zz − LogReg | −0.002 | [−0.012, +0.008] | 0.69 | 0.002 |
| zz − RBF | −0.008 | [−0.017, +0.003] | 0.22 | 0.020 |
| sep − LogReg | +0.005 | [−0.008, +0.018] | 0.53 | 0.031 |
| sep − RBF | −0.000 | [−0.006, +0.006] | 0.97 | <0.001 |
| zz − sep | −0.007 | [−0.019, +0.004] | 0.28 | 0.034 |

How to read these results:
- **ZZ is grid-limited.** It selected s = 0.1, the lowest grid value, in **all 50 folds**, so its score is a lower bound until Q1 is settled. The separable kernel's choices were spread: s = 0.1 (4 folds), 0.2 (24), 0.4 (20), 0.8 (2).
- **H1 is mixed.** It holds for ZZ (−0.002 vs LogReg). For sep, "≤ LogReg" fails as a point estimate (+0.005), but sep is equivalent to LogReg within ±0.02.
- **Sensitivity is low.** About 0.54 for every model, because predictions use the default decision threshold. State this on the slides; ROC-AUC is the primary metric.

---

## 7. Team roles

**Kareem Abdellatif:** sole owner of data, quantum models, classical baselines, evaluation and statistics, E1 to E5, code, report and presentation. The AI assistant drafted code and analysis under his direction; he reviews, runs, and is responsible for every claim. Full AI-use disclosure goes in the README and report.

**"Can I explain it" checklist.** Kareem ticks a line when he can explain it aloud in about 30 seconds without notes.

- [ ] **Pima missing values:** why zeros in five columns are missing, and why imputation is fitted on training rows only.
- [ ] **MinMax + scale s:** what s does to rotation angles, and why the grid includes s = π/2 (max angle π).
- [ ] **`z_feature_map`:** the H then P(2x) layer, why it creates a product state, and the reps=1 closed form Π cos²(xᵢ − x′ᵢ).
- [ ] **`zz_feature_map` (linear):** where entanglement enters, the pair term (π−x)(π−y), and why "linear" is set explicitly.
- [ ] **Fidelity kernel by statevector:** why it costs N simulations and not N², and why there is no shot noise.
- [ ] **Precomputed-kernel SVM:** what C does, and how a Gram matrix replaces the kernel function.
- [ ] **RBF SVM and LogReg:** what γ does; why LogReg is a strong baseline on near-linear data.
- [ ] **Nested CV:** outer folds for scoring, inner folds for selection, the same splits for every model, and the equal search budget.
- [ ] **ROC-AUC, balanced accuracy, sensitivity, specificity:** why AUC is primary under 35/65 imbalance, and why sensitivity is ~0.54 at the default threshold.
- [ ] **Nadeau–Bengio corrected t-test:** why overlapping training sets make the naive test overconfident.
- [ ] **TOST equivalence:** why "not significant" ≠ "equivalent", and why the ±0.02 margin was fixed in advance.
- [ ] **Huang g_CQ:** what a small value means ("a classical kernel can match the quantum one on this data").
- [ ] **Bowles d(G|G′):** how it is computed and how it differs from g_CQ.
- [ ] **Kernel-target alignment:** what it measures.
- [ ] **Kernel concentration:** why off-diagonal values go to 0 at large s and why that hurts learning.

**Q&A script for the statistics.** Each model gets a score on each of 50 test folds, and I compare them in pairs, fold by fold. Those 50 scores aren't independent, because the training sets overlap heavily, so a normal t-test would be overconfident. The Nadeau–Bengio correction widens the uncertainty to account for that overlap. A non-significant difference only says I couldn't detect one, so I also run an equivalence test (TOST). Before running anything, I said any gap under 0.02 AUC is too small to matter clinically. TOST then asks whether the evidence shows the true gap is inside that band. "Equivalent" therefore means the data shows the models are within 0.02 of each other, not just that I failed to find a difference.

---

## 8. Process changes to the kit

- **Authority:** Kareem is the only decision-maker. The AI agent proposes and drafts; it does not change scope, grids, metrics or hypotheses without his explicit approval.
- **Review loop:** before every full run: (1) `python -m pytest -q tests` passes; (2) a smoke run (`--repeats 1`) finishes; (3) Kareem reads the diff. Every results file is saved with its `*_env.json` (seed, versions, data hash).
- **Steps:**
  - The dataset search step becomes dataset confirmation.
  - The feature-reduction step becomes "none".
  - The VQC and trainable-kernel steps are removed.
  - E3, E4 and E5 run from one sweep script that saves Gram matrices once.
- **Schedule:**
  - Friday 12:00: code freeze (E2 to E5 scripts written and smoke-tested).
  - Friday 20:00: core results E1 to E5 complete.
  - Saturday 14:00: no new experiments after this.
  - Saturday afternoon and evening: report, slides, final reproducibility check from a clean environment.
  - Saturday 23:59: submit.
- **Cut list, in order if time runs short:** (1) VQC (cut), (2) permutation check (cut), (3) gradient-boosting reference row, (4) the extra depth in E5 (quantile plots), keeping only the mean/std curve. The E4 metrics and E1/E2 statistics are never cut.

---

## 9. Open questions

**Q1. Scale grid after the E1 boundary hit.** ZZ chose s = 0.1, the grid minimum, in all 50 folds.
- **Position A (assistant recommendation):** use a 7-value grid `[0.025, 0.05, 0.1, 0.2, 0.4, 0.8, π/2]` for both quantum kernels, 7 γ values for RBF and 42 C values for LogReg. Every model keeps the same configuration count (42), and π/2 stays in the grid (topic 4). The rerun takes about 10 min.
- **Position B:** keep 36 configurations by replacing s = 1.2 (never selected) with 0.05. This is smaller, but the lower edge may still bind.
- **What settles it:** run B first. If ZZ still selects the minimum in most folds, switch to A. Either way, report the distribution of selected s per model.
- **Status:** awaiting team lead's choice.

**Q2. Mapping to the real kit sections.** The kit wasn't seen.
- **What settles it:** match each entry in section 11 to the real kit headings, either by Kareem or by attaching the kit for one more pass.

**Q3. Whether the PDF rubric adds requirements not covered here** (e.g. a required report template, page limit, or video).
- **What settles it:** reading the PDF in full. Only the framework clause was reported in the session.

---

## 10. Risks

| # | Risk | Effect on score / finishing | Mitigation |
|---|---|---|---|
| 1 | **Solo team, about 50 hours.** E2 to E5, the report and slides may not all finish. | Missing depth (15) and presentation (15); risk of a late submission. | One sweep script for E3 to E5. E2 reuses E1 folds. Hard schedule in section 8. Cut list fixed in advance. The assistant drafts code; Kareem reviews and runs. |
| 2 | **Unequal tuning undermines the fair-comparison claim** (ZZ pinned at the grid edge). | Fair comparison 20, tiebreaker #1. | Settle Q1 before Friday 12:00. Report the selected-hyperparameter distribution for every model. Keep equal configuration counts and identical splits. |
| 3 | **Q&A exposure:** a solo author with AI-written code, plus questions on dataset ethics and the equivalence claims. | Presentation 15; credibility across all lines. | The "can I explain it" checklist (section 7), all ticked by Saturday noon. A provenance-and-limits slide. Full AI-use disclosure. Wording that says "equivalent within ±0.02 AUC", never "quantum is as good as classical" in general. |

---

## 11. Kit edit instructions

All kit file names and sections below are **unverified**: the assistant didn't see the kit. Use the description in brackets to find the right place. Do not apply anything to sections that don't exist; record those in Q2.

1. **Topic 1** → Part A, project overview / goal statement [where the story or headline is defined]: replace it with the story sentence from section 1, and remove trainable kernels from the headline.
2. **Topic 2** → Part C, `steps/step_01_dataset.md` [dataset step]: replace the candidate search with confirmation of Pima. Add the URL, SHA-256, loader `qh.data.load_pima`, and the verified facts table from section 3.
3. **Topic 3** → research question section and each experiment step: insert the question and H1 to H4 from section 4, each attached to its experiment. Mark H3's small-s part as empirical.
4. **Topic 4** → preprocessing / feature-reduction step: set reduction to "none, 8 qubits". Specify the 5-column zero-to-NaN rule, median imputation, MinMax, clipping and the s factor, all fitted on outer-train. The s grid is per Q1's outcome and includes π/2.
5. **Topic 5** → quantum model step: specify `sep` and `zz` as in section 5, including `entanglement="linear"` explicitly and reps=2. Remove VQC, ansatz and optimiser steps. Add the reps=1 closed-form derivation to the presentation step.
6. **Topic 6** → classical baseline step: RBF SVM and LogReg on the same processed features. Remove any separate "classical ceiling" step. Make gradient boosting optional, time-boxed to 15 min.
7. **Topic 7** → experiment steps E1 to E5: replace the definitions with section 6, one factor each. Mark VQC and permutation check as dropped.
8. **Topic 8** → evaluation step and report results template: nested 10 × 5-fold outer and 5-fold inner, seed 2026, equal configuration count, metrics list, Nadeau–Bengio plus TOST at ±0.02 AUC. Add the Q&A script from section 7.
9. **Topic 9** → environment/setup step: Qiskit 2.6.2, qiskit-machine-learning 0.9.1, exact statevector, `requirements.txt` pinned, `*_env.json` logged per run. Remove PennyLane options.
10. **Topic 10** → roles / "who did what" section: replace with "Kareem Abdellatif: all roles". Add the "can I explain it" checklist and the AI-use disclosure requirement.
11. **Topic 11** → presentation step / slide outline: add the provisional headline and the CI-plus-g_CQ rule for reporting a ZZ win. Add the dataset provenance-and-limits slide and the sensitivity-at-default-threshold note.
12. **Topic 12** → workflow / authority section, review loop, schedule, cut list: apply section 8 in full (authority, test-smoke-diff loop, Friday 12:00 / Friday 20:00 / Saturday 14:00 deadlines, cut order).

---

*Appendix: current code state.* The `qhorizon/` repository (delivered as `qhorizon_e1.zip`) contains:
- `src/qh/` with `data.py`, `kernels.py` and `stats.py`.
- `run_e1.py`.
- `tests/test_kernels.py` (5 tests, all passing).
- `requirements.txt`.
- The README stub.
- `data/pima.csv`.
- The E1 results in `results/`.
