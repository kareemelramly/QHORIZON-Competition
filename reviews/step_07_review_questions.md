# Step 7 review questions (E1: the headline comparison)

Questions only. Answers are in `step_07_positions.md`.

## Context you need
- **Project:** MAGIC Gamma Telescope (gamma = positive class, 35% hadrons). 1000 stratified rows, 10 features = 10 qubits. 15 paired outer folds (5-fold x seeds 2026 to 2028, 800 train / 200 test rows). Every model is tuned on 25 configurations with an inner 5-fold CV (the VQC is the one exception: 1 fixed setting).
- **Headline pair (chosen in Step 2 by a dev-set rule):** tuned RBF SVM vs **heis-proj**: a 10-qubit Heisenberg-ring encoding with a projected (density) quantum kernel. LogReg, KNN and the VQC are reference rows outside the head-to-head.
- **Primary readout:** 90% confidence interval of the paired AUC difference (Nadeau-Bengio corrected). Secondary: TOST at ±0.02, Wilcoxon, partial AUC over FPR 0 to 0.1, TPR at FPR 0.05 and 0.10 pooled per seed.
- **Edge rule (written in Step 4, before any quantum model ran on these rows):** if a parameter's selected value is a grid edge in more than half of the 15 folds, its grid shifts one step past that edge and the model is rerun. One shift per parameter. Only inner-CV choices trigger it, never test AUC.

## Results (ROC-AUC, mean ± sd over 15 folds)
| Model | AUC | pAUC (FPR ≤ 0.1, standardised) | TPR at FPR 0.05 | TPR at FPR 0.10 | Train s/fold | Parameters |
|---|---|---|---|---|---|---|
| RBF SVM (tuned) | 0.9079 ± 0.0203 | 0.734 | 0.505 | 0.706 | 2.1 | 317 support vectors |
| **heis-proj (final grid)** | **0.9038 ± 0.0206** | 0.718 | 0.482 | 0.694 | 13.1 | 294 support vectors |
| LogReg (tuned) | 0.8749 ± 0.0266 | 0.669 | 0.385 | 0.584 | 1.0 | 11 |
| KNN (tuned) | 0.8676 ± 0.0260 | 0.692 | 0.403 | 0.589 | 0.6 | 800 stored rows |
| VQC (fixed settings, 1 setting vs 25) | 0.7827 ± 0.0248 | 0.603 | 0.254 | 0.397 | 46.5 | 71 |

- **Head-to-head:** ΔAUC(heis-proj − RBF) = **−0.0041, 90% CI [−0.0147, +0.0064]**, p = 0.50, heis-proj higher in 6 of 15 folds, Wilcoxon p = 0.17. TOST at ±0.02 passes; the smallest supported margin is 0.0147. pAUC difference −0.0165 [−0.0473, +0.0142]. TPR at FPR 0.05, per seed (heis − RBF): −0.057, +0.017, −0.028.
- **Edge-rule history for heis-proj (three runs):**
  | Grid | Selected | AUC | ΔAUC vs RBF, 90% CI |
  |---|---|---|---|
  | 1: t ∈ {0.2, 0.5, 1, 2, 4}, C ∈ {0.1 … 1000} | t = 0.2 (the bottom edge) in 8 of 15 folds | 0.8805 | **−0.0275 [−0.0407, −0.0142]**, 0 of 15 folds won, Wilcoxon p = 6e-5 |
  | 2: t ∈ {0.1, 0.2, 0.5, 1, 2} | t = 0.1 (the new bottom edge) in 15 of 15 folds; C = 1000 (top edge) in 9 of 15 | 0.9038 | −0.0041 [−0.0147, +0.0064] |
  | 3: also C ∈ {1 … 10⁴} | identical selections to grid 2 (10⁴ never chosen) | 0.9038 (per-fold AUCs identical) | same |
  The cap of one shift per parameter is reached for t, so the final model is **still at its t edge** (reported, not shifted).
- **Geometric difference** (Huang et al. 2021; heis-proj vs the tuned RBF Gram of the same fold): median **3.99** (range 2.33 to 4.13) on the final grid, against √N = 28.3. On grid 1 it was 213 (range 17 to 3845).
- **VQC:** the training loss falls in every fold (0.630 in epoch 1 to 0.545 in epoch 5; a constant model scores 0.645), mean gradient norm 0.125. It trails heis-proj by 0.121 AUC [−0.153, −0.090] and predicts gamma for most rows (specificity 0.29).
- **Pooled confusion matrices (gamma positive, 15 folds):** RBF TP 1847, FN 112, TN 717, FP 324; heis-proj 1832, 127, 731, 310.
- **Figures:** `figures/e1_auc_paired.png` (15 paired AUC lines plus ROC at low FPR), `figures/e1_vqc_loss.png`.

## Q1. Is any model favoured?
Search budgets are 25 configurations each (VQC: 1), the features and preprocessing are identical, and the edge rule was applied to every model with the same trigger. But the rule fired only for heis-proj, and each shift improved it after we had seen results on these folds (the Step 4 shift improved RBF instead). Is this fair, and is anything missing: KNN selected k = 49 (its grid edge) in 2 of 15 folds and RBF selected C = 1000 in 2 of 15, both below the trigger.

## Q2. Which heis-proj row is the headline, and how is the grid dependence worded?
The verdict flips with the grid: significantly worse (grid 1) vs equivalent within ±0.02 (final grid). The plan is to name the final grid as the headline, print the grid-1 row beside it, and say that the equivalence holds only for the tuning range the edge rule produced. Is that honest enough, or should grid 1 be the headline?

## Q3. t is still at its edge (0.1, 15 of 15 folds). What should we do about it?
The cap of one shift stops the rule here. Smaller t makes the Heisenberg rotations closer to the identity, so the circuit becomes less entangling and, by the geometric difference of 4, closer to something RBF reproduces. The agent's plan is **no re-tuning of the headline**, plus a labelled diagnostic in Step 8: heis-proj at t ∈ {0.03, 0.05} (and 0.1 for reference), seed 2026, 5 folds, about 3 minutes. Do you agree, or would you rather lift the cap?

## Q4. Is the classical ceiling clearly separated from the head-to-head?
Reference rows sit outside the head-to-head. Tuned RBF beats LogReg by +0.033 [+0.015, +0.051] and heis-proj beats LogReg by +0.029 [+0.013, +0.045] (15 of 15 folds). Is it clear in the table and figures that the head-to-head is one pair, and that LogReg and KNN are only there to bound the problem?

## Q5. Is this sentence honest about significance?
"On 15 paired folds, the 10-qubit projected Heisenberg quantum kernel and a tuned RBF kernel differ by ΔAUC = −0.004 [90% CI −0.015, +0.006]; at a 5% hadron contamination rate the gamma acceptance rates are 0.482 and 0.505 (pooled per seed, 3 seeds). The difference is not significant, equivalence within ±0.02 holds, and the quantum model's t was at its grid edge in every fold."

## Q6. How should the geometric difference be read?
g_gen = 4 is far below √N = 28 (the agent's prediction was below 7). The agent reads it as "an RBF kernel could match this quantum kernel on any labels, so no quantum advantage by this criterion", and notes that the grid-1 value of 213 shows it depends on t. Is that reading too strong for a measure computed at one λ per fold against one RBF Gram?

## Q7. How is the VQC row worded?
It is 0.121 AUC below heis-proj, with 1 setting vs 25, so the comparison is not budget-matched. The plan is to show it as a reference row with its loss curve, make no significance claim, and say that its low specificity (0.29) means it predicts gamma too often. Is more or less needed?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
