# Step 12 review questions (notebook and README)

Context: the competition asks for a runnable repo and README judged on "working and reproducible" (20 points) and "code and report quality" (10 points). All results are frozen; this step adds no experiment. `notebooks/main.ipynb` is a tutorial that reads cached results (checked against a SHA-256 manifest) and has three tiers set by `QH_RECOMPUTE`: `off` (default, about 5 s here), `headline` (refits tuned RBF and the Heisenberg projected kernel on 15 folds, 247 s here, reproduces the frozen AUCs to 1e-16) and `all` (about 4.8 h). Python 3.11 is asserted. The README holds setup, run commands, tiers, data source, repo map, code credits, the starter-material and framework note, and the AI-use statement.

## Q1. Could a judge follow the notebook without the author present?
Sections: question and answer up front, data, design choices, E1 to E4 and E6 with the cached tables and figures, stability, open items, recompute. Which section is hardest to follow, and what is missing before the first result table?

## Q2. Is the default tier honest?
By default the notebook displays stored results and checks file checksums; it does not retrain anything. The `headline` tier shows that the central comparison recomputes. Is that an acceptable meaning of "reproducible", or should the default tier recompute something larger (at the cost of Run All time near the 15-minute limit on a slower laptop)?

## Q3. Is the README complete against the rules?
Rules to check: source of data cited, reused code credited, AI use stated, Python version pinned, run commands exact. The judging-laptop timing is marked "to be filled in at Step 15". The smoke notebook is not part of the `headline` tier (it rewrites `results/smoke_rerun_*`, which would break the manifest on another machine if floats differ in the last digit). Anything missing or overstated?

## Q4. Starter-material note
The README says the starter notebooks were not ported because their Qiskit 0.x and Aqua imports fail on current Qiskit, and lists which starter techniques are used. Is the wording defensible in the Q&A?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
