Version: 2
Changed in Step 0: reviewer's mandatory criterion: the dataset must show a measurable quantum-vs-classical gap in the probe; reviewer shortlist added; selection-effect disclosure

### Goal
Choose the dataset jointly with the reviewer. The agent proposes and tests; the reviewer adds interests, candidates and knowledge; the agent decides with stated reasons.
### Scope and deliverables
Phase A (propose):
- DATASET_SELECTION.md with 5 to 6 public classification candidates from different domains, informed by the team interests from Step 0. Include at least one the reviewer named, if any.
- For each candidate, verified by loading it (not from memory): source and access method; task (binary/multiclass); samples; features (numeric/categorical); class balance; reduction needed to reach ≤10 qubits; why it is interesting / real-world story; quick difficulty signal (5-fold logistic regression balanced accuracy on standardized features); quantum runtime risk (kernel cost grows with samples squared; note if subsampling is needed); other risks (missing data, licensing, leakage-prone columns).
- Reviewer candidates to load and verify (Step 0 outside review, from memory): ILPD (Indian Liver Patient), Heart Disease Cleveland, Ionosphere, MAGIC gamma telescope (subsample), German credit. Pima is listed for reference only: a prior session found all models tied on it (about 0.83 to 0.84 ROC-AUC), so it fails the gap criterion unless the probe shows otherwise. Avoid datasets where simple models score near 1.0 (e.g. Breast Cancer Wisconsin, banknote).
- Selection criteria with weights, stated in the file. Required criteria: public and citable; fits ≤10 qubits after reduction; not trivially easy (if a simple classical model is near 100%, there is no room to see differences); not so large that quantum runs exceed the time budget; a story the team can tell in plain terms; MANDATORY (reviewer, Step 0, overrides other weights): the Phase B probe must show a quantum-vs-classical gap larger than the fold-to-fold std of the probe metric, in either direction. Selecting on an observed gap is a selection effect: record it in DATASET_SELECTION.md and disclose it in PREDICTIONS.md and the report.
Phase A ends with a STOP: post the comparison table and ask the reviewer:
  1. Which candidates interest your team, and why?
  2. Any candidate to add or remove?
  3. Anything you know about these datasets or domains that should weigh in?
  Wait for the reply. Record it in REVIEWER_NOTES.md.
Phase B (probe):
- For the top 2 to 3 after the reviewer's input: feasibility probe: load, preprocess to 4 features, time a 4-qubit fidelity kernel on 100 samples with the statevector route (Section 10.2), confirm 5 entries against the compute-uncompute circuit, report classical baseline numbers and the quantum-kernel score on the same 4 features (5-fold, 1 seed, default C), with the gap and fold std per candidate. Use a probe seed different from the E1 seeds. Because the statevector route scales with N (not N²) in circuit runs, subsampling is needed only if N is in the thousands; state the largest N that keeps E1 inside budget.
Phase C (decide):
- Decide the dataset. Write the decision in DATASET_SELECTION.md and DECISIONS.md: scores, probe results, and explicitly how the reviewer's input changed or confirmed the choice.
- Add the dataset loader dependency to requirements.txt if needed.
### Constraints
- Do not train quantum models beyond the timing probe.
- Prefer datasets loadable reproducibly by code (sklearn, OpenML, UCI repository package); record exact version/ID.
### Acceptance criteria
- Reviewer input was requested and received before the decision.
- The chosen dataset passes every required criterion, with evidence.
### Review questions
1. Is the chosen dataset one your team can explain and care about on stage?
2. Does anything in the probe results worry you (runtime, imbalance, too easy)?
