Version: 3
Changed in Step 2: primary comparison pre-registered: tuned ZZ vs tuned RBF, TOST ±0.02 with Nadeau–Bengio SE; Wilcoxon still reported
Changed in Step 2: headline pair is heis-proj vs RBF (dev-set rule, PREDICTIONS.md Revision 2); CI primary, TOST secondary; LogReg/KNN out of the head-to-head

### Goal
Produce the headline fair comparison (20 pts, tiebreaker #1).
### Scope and deliverables
- E1 per EXPERIMENT_PLAN.md: all models, equal search budget (Bowles et al.), stratified 5-fold × 3 seeds.
- Table with all metrics incl. sensitivity and specificity (Durchmusterung), mean ± std.
- Primary (PREDICTIONS.md Revision 2): tuned heis-proj (10 qubits) vs tuned RBF SVM; primary readout the 90% CI of the paired AUC difference (Nadeau–Bengio SE); TOST at ±0.02 secondary; smallest supported margin; TPR at FPR 0.05 and 0.10 as secondary metrics. One classical and one quantum model in the head-to-head (reviewer instruction, Step 2). Also report the paired Wilcoxon test (TR-E3) and the Nadeau–Bengio difference test, labelled secondary. Report the selected-hyperparameter distribution per model (grid-edge check).
- Aggregated confusion matrices; bar chart with error bars.
- Outcome vs PREDICTIONS.md: confirmed / refuted / inconclusive (append, never edit predictions).
### Acceptance criteria
- Every "better/worse" claim backed by a test or labelled "not significant"; search grids logged showing equal budgets.
### Review questions
1. Is any model favoured (search budget, features, preprocessing)?
2. Is the classical ceiling clearly separated from the head-to-head?
3. Is the wording honest about significance?
