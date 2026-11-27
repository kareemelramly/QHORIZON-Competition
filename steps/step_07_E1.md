Version: 2
Changed in Step 2: primary comparison pre-registered: tuned ZZ vs tuned RBF, TOST ±0.02 with Nadeau–Bengio SE; Wilcoxon still reported

### Goal
Produce the headline fair comparison (20 pts, tiebreaker #1).
### Scope and deliverables
- E1 per EXPERIMENT_PLAN.md: all models, equal search budget (Bowles et al.), stratified 5-fold × 3 seeds.
- Table with all metrics incl. sensitivity and specificity (Durchmusterung), mean ± std.
- Primary (PREDICTIONS.md, 03:36): tuned ZZ-kernel SVM vs tuned RBF SVM; TOST at ±0.02 AUC using the Nadeau–Bengio corrected SE (90% CI), plus the smallest supported margin. Also report the paired Wilcoxon test (TR-E3) and the Nadeau–Bengio difference test for every quantum model vs RBF, LogReg and KNN, labelled secondary. Report the selected-hyperparameter distribution per model (grid-edge check).
- Aggregated confusion matrices; bar chart with error bars.
- Outcome vs PREDICTIONS.md: confirmed / refuted / inconclusive (append, never edit predictions).
### Acceptance criteria
- Every "better/worse" claim backed by a test or labelled "not significant"; search grids logged showing equal budgets.
### Review questions
1. Is any model favoured (search budget, features, preprocessing)?
2. Is the classical ceiling clearly separated from the head-to-head?
3. Is the wording honest about significance?
