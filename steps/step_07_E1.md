Version: 1

### Goal
Produce the headline fair comparison (20 pts, tiebreaker #1).
### Scope and deliverables
- E1 per EXPERIMENT_PLAN.md: all models, equal search budget (Bowles et al.), stratified 5-fold × 3 seeds.
- Table with all metrics incl. sensitivity and specificity (Durchmusterung), mean ± std.
- Paired Wilcoxon test (or equivalent) quantum vs best classical on the same folds; p-values reported.
- Aggregated confusion matrices; bar chart with error bars.
- Outcome vs PREDICTIONS.md: confirmed / refuted / inconclusive (append, never edit predictions).
### Acceptance criteria
- Every "better/worse" claim backed by a test or labelled "not significant"; search grids logged showing equal budgets.
### Review questions
1. Is any model favoured (search budget, features, preprocessing)?
2. Is the classical ceiling clearly separated from the head-to-head?
3. Is the wording honest about significance?
