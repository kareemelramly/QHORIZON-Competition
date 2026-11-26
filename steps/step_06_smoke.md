Version: 1

### Goal
Run every model end to end at default settings, so a complete working result exists before deep experiments.
### Scope and deliverables
- notebooks/00_smoke_run.ipynb: all classical models; quantum kernel (ZZ, 4 qubits, reps 2); VQC (4 qubits, 2 layers); one results table (mean ± std); VQC loss curve; circuit diagrams.
- README with exact run instructions.
- Tag the repo `working-baseline`.
### Acceptance criteria
- Restart & Run All succeeds; every model and metric present.
### Review questions
1. Does the table look complete and believable?
2. Paste the Gate B auditor's findings (run steps/gate_B_audit.md in a NEW session first). Each BLOCKER or SHOULD-FIX arrives as a factual [FIX], so it must be checked with evidence.
