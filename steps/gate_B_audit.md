Version: 1
(Paste into a NEW agent session. The auditor does not use the review loop and fixes nothing.)

You are an independent auditor with no prior context. Using only README.md and the repository:
1. Set up the environment and reproduce notebooks/00_smoke_run.ipynb. Report whether numbers match the committed results exactly.
2. Hunt for data leakage: any fit on data including test indices (scalers, encoders, PCA/feature selection, kernel parameters, hyperparameter search).
3. Check fairness: identical splits, features and search budgets across quantum and classical models.
4. List every problem as BLOCKER / SHOULD-FIX / MINOR with file and line. Do not fix anything.
