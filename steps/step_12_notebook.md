Version: 2
Changed in Step 0: Python 3.11 env, environment.yml, Jupyter kernel registration, Run All timed on the judging laptop

### Goal
Deliver the notebook judges run, written as a tutorial (QHack 2021 winners' pattern).
### Scope and deliverables
- notebooks/main.ipynb: question → data → design choices → E1 to E4 results (cached CSVs by default, RECOMPUTE flag) → findings. Run All ≤ 15 min, timed on the judging laptop (not only the agent workspace). Ship environment.yml pinning python=3.11 for judges; the notebook metadata names the registered `qhorizon` kernel so it never runs on another Python by accident.
- README: summary, setup (Python version), run commands, runtime and CPU, repo map, dataset source, code credits, AI-use statement, and a short "Starter material and framework" note (Section 10.1: why PennyLane rather than the starter notebooks' legacy Qiskit/Aqua, and which starter techniques we used).
### Acceptance criteria
- Clean-environment Run All passes; figures match frozen results.
### Review questions
1. Could a judge follow the notebook without you present?

- Step 9 review: `RECOMPUTE` tiers `off` / `headline` / `all` (EXPERIMENT_PLAN.md §0). The default reads caches against a checksum manifest (results/MANIFEST.sha256), not the code-hash config key. Time the `headline` tier on the judging laptop.
