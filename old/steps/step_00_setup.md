Version: 1

### Goal
Set up the scaffold so every later step runs from files, not memory.
### Scope and deliverables
- Structure, templates, PROJECT_BRIEF.md, all step files (from Prompt 0).
- requirements.txt with pinned pennylane, pennylane-lightning, numpy, scipy, scikit-learn, pandas, matplotlib, pytest, jupyter, nbconvert (add dataset loaders later if Step 1 needs them, e.g. ucimlrepo or openml). No qiskit, qiskit-aqua, dwave-* (Section 10.1). A `.python-version` or README line records the Python version.
- `qhorizon/__init__.py` importable. No models, no dataset yet.
- Rerun the Section 10 compatibility check on this machine: import `pennylane`, create `default.qubit` and `lightning.qubit` devices, call `qml.kernels.target_alignment`, `qml.specs`; print versions and CPU model. If any differs from Section 10, update Section 10 and log it.
### Acceptance criteria
- `pip install -r requirements.txt` and `python -c "import qhorizon"` succeed; `pytest` runs; compatibility check passes.
### Verification
- Print the tree, the list of step files with versions, installed versions, Python version and CPU model.
### Review questions
1. What are the team members' names and roles (needed for "who did what")? Every member must be able to explain the work (4 Q&A points).
2. Which laptop will run the final notebook and answer judges' questions, and what Python version does it have? (The starter-material framework question is settled in Section 10: no framework is required.)
3. What topics or domains interest your team (health, finance, physics, environment, other)? This feeds Step 1.
