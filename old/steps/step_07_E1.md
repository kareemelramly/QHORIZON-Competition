Version: 7
Changed in Step 7: edge rule fired for heis-proj (t then C); grids shifted once each; all three grid versions reported (see EXPERIMENT_PLAN.md §0); results in results/e1_*.csv, results/e1_paired.json
Changed in Step 2: primary comparison pre-registered: tuned ZZ vs tuned RBF, TOST ±0.02 with Nadeau–Bengio SE; Wilcoxon still reported
Changed in Step 2: headline pair is heis-proj vs RBF (dev-set rule, PREDICTIONS.md Revision 2); CI primary, TOST secondary; LogReg/KNN out of the head-to-head
Changed in Step 2: VQC as a fixed-settings secondary row (no significance claim, loss curve shown); TPR pooled per seed and partial AUC (FPR 0 to 0.1); LogReg and KNN as reference rows
Changed in Step 3: Gate A: VQC may shrink to one seed (5 folds, disclosed) but is never removed
Changed in Step 5: Huang geometric difference g_gen(heis-proj vs RBF) per fold, against √N

### Goal
Produce the headline fair comparison (20 pts, tiebreaker #1).
### Scope and deliverables
- E1 per EXPERIMENT_PLAN.md: all models, equal search budget (Bowles et al.), stratified 5-fold × 3 seeds.
- Table with all metrics incl. sensitivity and specificity (Durchmusterung), mean ± std.
- Primary (PREDICTIONS.md Revision 2): tuned heis-proj (10 qubits) vs tuned RBF SVM; primary readout the 90% CI of the paired AUC difference (Nadeau–Bengio SE); TOST at ±0.02 secondary; smallest supported margin; TPR at FPR 0.05 and 0.10 as secondary metrics. One classical and one quantum model in the head-to-head (reviewer instruction, Step 2). Low-FPR metrics: TPR at FPR 0.05 and 0.10 read from decision scores pooled over the 5 folds of each seed (3 values), plus partial AUC over FPR 0 to 0.1 per fold (stable at small hadron counts). Reference rows, outside the head-to-head: LogReg, KNN; VQC at fixed settings (untuned, labelled so, excluded from every significance claim, loss curve shown; readout Σwᵢ⟨Zᵢ⟩ + b per Step 0; if cut-list item 5 is reached it shrinks to seed 2026's 5 folds, disclosed, and is never removed: TR-V1/V2 MUST). Also report the paired Wilcoxon test (TR-E3) and the Nadeau–Bengio difference test, labelled secondary. Report the selected-hyperparameter distribution per model (grid-edge check).
- Huang et al. 2021 geometric difference g_gen(K_heis-proj vs K_RBF) per fold (qhorizon.stats.geometric_difference), against √N.
- Aggregated confusion matrices; bar chart with error bars.
- Outcome vs PREDICTIONS.md: confirmed / refuted / inconclusive (append, never edit predictions).
### Acceptance criteria
- Every "better/worse" claim backed by a test or labelled "not significant"; search grids logged showing equal budgets.
### Review questions
1. Is any model favoured (search budget, features, preprocessing)?
2. Is the classical ceiling clearly separated from the head-to-head?
3. Is the wording honest about significance?
