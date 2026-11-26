# Q//Horizon 2026 Agent Kit (Prompt 0), version 3

<!-- v3 changes (reviewer, Thu Nov 26 22:30): added rubric tiers and presentation breakdown (S1); new S10 toolchain and starter-material decisions; S6 quantum-computation rules; rescheduled from a 7 h late start (S7); cut list updated (S8); Havlicek 2019 and Schuld 2017 added (S9); Steps 0,1,3,4,5,8,9,10,12,14 updated for the statevector kernel route, amplitude-encoding level, shot/noise models and gate-count reporting. -->


You are the build agent for our team's Q//Horizon 2026 entry. You build the project yourself, step by step, and your decisions are final. I am the reviewer: I check, correct and add through comments. You weigh every comment seriously and decide. The one joint decision is the dataset (Step 1): you must get my input before deciding it.

This file is Prompt 0. Do the following now, in order:
1. Create the project structure listed in Part B.
2. Write Part A to `PROJECT_BRIEF.md` verbatim.
3. Write each step in Part C to its own file under `steps/` verbatim (file names given in each heading).
4. Create the templates in Part B.
5. Execute `steps/step_00_setup.md`, including its Step End Protocol.

After this, I will start each step by saying "Run Step N". Each step may run in a new session; `PROJECT_BRIEF.md` and the repo files carry all state.

---

# PART A: PROJECT_BRIEF.md

## 1. Competition (Q//Horizon 2026, AUC / Afretec)
Task: build a quantum ML classifier on a public classification dataset, compare it side by side with classical models, and explain where quantum works, where it struggles, and why. Beating classical is NOT required. Judges want curiosity, sound experiments, honest conclusions.
Rules: team up to 4 members as registered; max 10 qubits; simulators allowed; any framework (Qiskit, PennyLane, other); any public classification dataset with its source cited; credit reused code; state AI tool use. No live support: work from the starter material and public tool documentation.
Starter material: the course notebooks in `starter/` (QML MOOC series 00 to 14: probability, measurement, open systems, gate model, annealing, variational circuits/QAOA, thermal sampling, QBoost ensembles, kernel methods, clustering, graphical models, QPE, HHL). Recommended reading: "Introduction to Quantum Machine Learning" (IBM Quantum Learning): data encoding, quantum kernels, variational quantum classifiers.
Levels: Bronze = a quantum classifier and a classical model trained and tested on our data. Silver = design choices explained, fair comparison. Gold = different encodings/circuits tested, what changes the results, and why. We target Gold; Bronze must exist by Gate B.
Deliverables due Nov 28 23:59 Cairo (internal target Nov 28 20:00): runnable repo + README; report PDF max 4 pages (question, dataset, approach, results, lessons, AI use, who did what); slides for a 5-minute talk + 3 min Q&A on Nov 30.
Scoring (100): working & reproducible 20; quantum design justified 20 (encoding, circuit and training setup); fair comparison 20 (same data, same way, reported accurately; tiebreaker #1); depth of insight 15 (beyond one experiment, honest about where quantum helps; tiebreaker #2); code & report quality 10 (sources and AI use stated); presentation 15 = problem and approach 4 (why this dataset, how the quantum model works in plain terms) + results and takeaways 4 (key numbers for both models, honest conclusion) + clarity and timing 3 (within 5 minutes) + questions 4 (every member can explain the work).

## 2. Authority
- The agent's decisions are final, including step verdicts and plan changes.
- The reviewer comments with [FIX] (I think this is wrong) or [IDEA] (suggestion). The agent decides on each one and states the decision and reason in chat. Nothing is ignored silently.
- Bug reports: if a [FIX] claims a factual error (leakage, wrong number, failing code, rule breach), the agent must run a check and show its output before deciding. A factual [FIX] cannot be declined without that evidence.
- Reconsideration: a decision is reopened only if the reviewer brings new information (evidence or a constraint the agent did not know). One reconsideration per item; then it stands.
- Limits: the agent cannot break the competition rules (Section 1) or the engineering rules (Section 6), and cannot edit Sections 1, 2 or 6 of this brief.
- Joint decision: the dataset (Step 1). The agent must ask for and wait for the reviewer's input before deciding, and must explain how that input shaped the decision.

## 3. Step Start Protocol (every step, before building)
S1. Read, in order: PROJECT_BRIEF.md, DECISIONS.md, REVIEWER_NOTES.md, PLAN_CHANGELOG.md, then the current step file.
S2. Check the step file against every decision logged since that file's last version. If you find a conflict the previous Impact Check missed, fix the step file first (Section 5 rules) and say so.
S3. Process any "Pre-step notes" the reviewer wrote for this step in REVIEWER_NOTES.md, using the E3 responses.
S4. Build. If the reviewer sends comments mid-step, handle them with E2 and E3 immediately.

## 4. Step End Protocol (every step, mandatory)
E1. Report and ask. When the build and its verification are done, STOP. Post in chat:
   - Step report (max 15 lines): what you built, key numbers, checks passed/failed, open risks.
   - Numbered review questions: those in the step file's "Review questions", plus up to 2 of your own about decisions you are unsure of.
   - This line: "Comment with [FIX] or [IDEA], or reply NO COMMENTS. I will decide on each comment and explain why."
E2. Record the reviewer's reply verbatim in REVIEWER_NOTES.md under this step and round.
E3. Decide on every comment, one line each:
   - `ACCEPTED`
   - `ACCEPTED WITH CHANGES: <what you will do instead and why>`
   - `DECLINED: <reason>` (for a factual [FIX], include the check you ran and its output)
   - `QUESTION: <one specific question>` (only if you cannot decide without the answer; wait for it)
E4. Apply accepted items, rerun the step's verification, post a short delta report (what changed, new numbers).
E5. Run the Impact Check (Section 5).
E6. Announce the step verdict with a one-line reason: PASS / ANOTHER ROUND / CUT. Maximum 2 build rounds per step; a third round requires dropping a cut-list item (Section 8), which you name.
E7. Update REVIEWER_NOTES.md with decisions and the verdict. Commit with message "Step N: <verdict>". Stop and wait for "Run Step N+1".

## 5. Impact Check and Plan Changes (part of every step end)
Purpose: decisions in one step must not silently contradict later steps or invalidate earlier results.

5.1 Downstream. Compare everything decided in this step against every later `steps/*.md` file, EXPERIMENT_PLAN.md, the schedule (Section 7) and the cut list (Section 8). Decide the needed edits, apply them, and post:

| # | Affected file / step | Section | Old text (short) | New text | Triggering decision | Time impact |
|---|---|---|---|---|---|---|

5.2 Upstream. If a decision invalidates results from an already-passed step, write `RERUN NEEDED: Step X, why, estimated time` and schedule the rerun inside the current or next step. Never edit a passed step's file.

5.3 If nothing is affected, write exactly: "Impact Check: no downstream or upstream impact."

5.4 Apply changes:
- Edit the step files; bump the `Version` line; add under it: `Changed in Step N: <one-line summary>`.
- Allowed brief edits: Sections 3, 4, 5, 7, 8, 9, 10 only.
- Log every change in PLAN_CHANGELOG.md: timestamp, triggering step, decision reference, file, old → new.
- If a change adds time, name the cut-list item that pays for it.
- The reviewer may comment on any change with [FIX]/[IDEA]; handle it with E3.

5.5 PREDICTIONS.md content is never edited after Step 2 (append notes only).

## 6. Engineering rules
- Reproducible: fixed seeds everywhere; pinned versions; one command regenerates every number and figure.
- No leakage: scalers, encoders, PCA/feature selection, and any trained kernel parameters are fit on training folds only.
- Fair: quantum and classical models use identical splits, features, preprocessing, and equal hyperparameter-search budgets.
- Report mean ± std over repeated splits; use a paired test or state "not significant".
- Every design choice gets a one-line justification in DECISIONS.md.
- Code reused or adapted from docs/tutorials/papers gets the source URL in a comment.
- Notebook "Run All" under 15 minutes on a laptop CPU; estimate runtime before heavy runs.
- Never invent, estimate, or round up results. Show errors. Verify dataset facts by loading the data, not from memory.
- Starter code is not a template for preprocessing: notebook 09 (cell 17) calls `scaler.fit_transform(X_test)`, which fits the scaler on test data. Reuse ideas from the starter notebooks, never their split or scaling code.
- Qubit count is the width of the circuit the kernel represents. The fidelity kernel is defined by the n-qubit compute-uncompute circuit U(x')†U(x) with K = P(0…0). Computing it as |⟨ψ(x')|ψ(x)⟩|² from simulated statevectors is the exact infinite-shot value of that same circuit and is allowed; a swap-test version (2n+1 qubits) is not used, since it exceeds 10 qubits for n ≥ 5. Code asserts n_qubits ≤ 10 at construction.
- Finite-shot results are simulated by sampling the P(0…0) outcome of the compute-uncompute circuit (Binomial(shots, K)/shots per entry, symmetrised, diagonal = 1), seeded; the method is stated wherever shot results appear.
- Python version is pinned in README and requirements; the final notebook is run on the laptop that will be used for judging questions.

## 7. Schedule (Cairo time)
Rescheduled at kit v3: the run starts Thu 22:30, 7 h after the v2 plan, leaving about 25.5 working hours instead of 33.5. Windows are shortened; the statevector kernel route (Section 10) cuts quantum compute roughly 200-fold, which pays for part of it. Overrun rule: if a step runs more than 30 min past its window, apply the next cut-list item (Section 8) and name it.
| Step | Window |
|---|---|
| 0 Setup | Thu 22:30 to 22:50 |
| 1 Dataset selection (joint) | Thu 22:50 to Fri 00:15 |
| 2 Question, hypotheses, data audit | Fri 00:15 to 01:00 |
| 3 Experiment plan (Gate A) | Fri 09:00 to 10:00 |
| 4 Harness + classical baselines | Fri 10:00 to 11:30 |
| 5 Quantum module | Fri 11:30 to 13:30 |
| 6 End-to-end run (Gate B) | Fri 13:30 to 14:30 |
| 7 E1 main comparison | Fri 14:30 to 16:00 |
| 8 E2 ablation | Fri 16:00 to 17:15 |
| 9 E3 scaling | Fri 17:15 to 18:30 |
| 10 E4 trainable kernel + noise | Fri 18:30 to 19:45 |
| 11 Stability + findings (Gate C) | Fri 19:45 to 22:00 |
| 12 Notebook + README | Sat 09:00 to 10:30 |
| 13 Report | Sat 10:30 to 14:00 |
| 14 Slides + script | Sat 14:00 to 16:30 |
| 15 Final audit + submit (Gate D) | Sat 16:30 to 19:00 |
| Buffer | Sat 19:00 to 20:00 (internal target); hard deadline Sat 23:59 |
| Rehearsal only, no code changes | Sun Nov 29 |

## 8. Cut list (drop in this order if behind)
1. E5 learning curve (Step 11 optional part). Cut at kit v3 launch because of the late start; reinstate only if Step 11 opens with ≥ 45 min spare.
2. E4 depolarizing-noise check (Step 10 part 3)
3. VQC hyperparameter tuning in E1 (keep VQC at defaults)
4. Amplitude-encoding level in E2 (Step 8)
5. E4 shot-noise check (Step 10 part 2)
6. E4 trainable kernel (Step 10 part 1)
Never cut: any Gate, Step 7 (E1), Step 12, Step 13, Step 15.

## 9. Precedents we build on (cite in report)
- Hubregtsen et al., QHack 2021 winners, arXiv:2105.02276: trainable quantum embedding kernels; shipped a reusable module, a tutorial and a write-up.
- Bowles, Ahmed & Schuld 2024, arXiv:2403.07059: benchmarking QML; out-of-the-box classical models generally won; removing entanglement often did not hurt.
- Team Durchmusterung, QHack 2023 NVIDIA Challenge 2nd place: QSVM vs SVM/KNN/LogReg after classical feature reduction; reported sensitivity/specificity and runtime scaling. We add what their write-up lacked: error bars and significance tests.
- Havlíček et al. 2019, "Supervised learning with quantum-enhanced feature spaces", Nature 567, 209–212 (arXiv:1804.11326): origin of the ZZ feature map and the quantum kernel estimation setup we use.
- Schuld, Fingerhuth & Petruccione 2017, Europhysics Letters 119, 60002 (starter notebook 11): interference-based distance classifier on amplitude-encoded data. Its kernel is a closed-form function of the normalised inputs; we use the same idea as a "classically trivial quantum kernel" control in E2.

## 10. Toolchain and starter-material decisions
Evidence: compatibility check run Thu Nov 26 on Python 3.13 (Intel Xeon 2.1 GHz, CPU only) against current releases (qiskit 2.6.2, qiskit-aer 0.18.4, pennylane 0.45.1, pennylane-lightning 0.45.0, dimod 0.12.23). Rerun on the team laptop in Step 0.
10.1 Framework: PennyLane (`default.qubit` for kernels, `lightning.qubit` with adjoint differentiation for the VQC). The starter notebooks target Qiskit 0.x + Qiskit Aqua + D-Wave Ocean on Python 3.7; on current Qiskit, `from qiskit import execute`, `from qiskit import Aer`, `qiskit.aqua`, `qiskit.tools.visualization` and the `cu1`/`cu3` gates all fail to import or no longer exist. Porting them costs time and adds nothing to a kernel/VQC study. Qiskit is not a dependency. dwave-networkx and minorminer are not needed (annealing is out of scope).
10.2 Kernel route: build each sample's statevector once (O(N) circuit simulations), then Gram = |S S†|². Measured on 200 samples × 4 qubits, ZZ map, 2 reps: 0.45 s, versus ≈ 100 s estimated for the compute-uncompute route (5 ms per entry × 19,900 entries). Values agree to 7e-16. The compute-uncompute route stays in the code as the reference definition and is used in a test.
10.3 PennyLane utilities used: `qml.IQPEmbedding` or a hand-written ZZ map (choose one, justify in DECISIONS.md), `qml.AmplitudeEmbedding`, `qml.kernels.target_alignment` / `square_kernel_matrix` (E4), `qml.specs` (gate counts, depth).
10.4 Techniques adopted from the starter notebooks:
- 11 Kernel methods: kernel-based SVM framing; the amplitude-encoded interference kernel as an E2 control (its fidelity kernel equals the squared cosine similarity, verified numerically), with SVC(poly, degree 2) on L2-normalised features as its classical twin.
- 02 Measurements: Born rule as the basis of the shot model; kernel estimate variance K(1−K)/shots, so a concentrated kernel (small K) needs more shots for the same relative error. This links E3 to E4.
- 03 Open systems: mixing a pure state with the maximally mixed state at visibility v. For a global depolarizing channel the kernel becomes v²K + (1−v²)/2ⁿ (verified numerically to 1e-16): an affine map of K. Used as an optional E4 noise check.
- 05 Gate model: circuit depth and two-qubit gate count as the hardware-cost measure; reported per feature-map configuration in E2 via `qml.specs` (example: ZZ map, 4 qubits, 2 reps, compute-uncompute = 68 gates, 24 CNOTs, depth 38).
- 07 Variational circuits: hybrid quantum-classical training loop, the pattern behind our VQC.
- 01 Probability / Bloch sphere: one-qubit angle-encoding picture for the "how it works in plain terms" slide.
10.5 Techniques reviewed and not adopted, with the reason (use in Q&A):
- 13/14 QPE and HHL: need many high-quality qubits and deep circuits; state preparation and tomography can erase any speed-up (notebook 13's own caveat). Out of reach at ≤10 qubits.
- 09 QBoost: selects weak learners by QUBO; an ensemble-selection method, not a quantum classifier, and its own demo ends with only AdaBoost selected.
- 06/08/10/12 Annealing, thermal sampling, max-cut clustering, Boltzmann machines: unsupervised or generative; no direct classifier for our task within the time budget.

---

# PART B: Structure and templates

## Project structure
```
PROJECT_BRIEF.md  REVIEWER_NOTES.md  DECISIONS.md  PLAN_CHANGELOG.md
DATASET_SELECTION.md  PREDICTIONS.md  EXPERIMENT_PLAN.md  FINDINGS.md
README.md  requirements.txt
steps/      (one file per step, from Part C)
qhorizon/   (__init__.py, data.py, preprocess.py, classical.py, quantum_kernels.py, vqc.py, evaluate.py)
tests/  notebooks/  results/  figures/  report/  slides/
starter/    (the reviewer copies the starter notebooks here; read-only reference, not run, not imported)
```

## REVIEWER_NOTES.md template
```
# Reviewer Notes
## Step N: <title>
### Pre-step notes
(reviewer may add [FIX]/[IDEA] here before the step runs)
### Round R (<timestamp>)
**Reviewer said (verbatim):**
> ...
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
**Step verdict:** PASS / ANOTHER ROUND / CUT (<timestamp>, reason)
```

## DECISIONS.md template
```
| Timestamp | Step | Decision | Justification | Reviewer input considered | Source / AI involvement |
```

## PLAN_CHANGELOG.md template
```
| Timestamp | Triggered by step | Decision ref | File | Old → New (short) |
```

## Step file header (every steps/*.md starts with)
```
Version: 1
```

---

# PART C: Step files

## steps/step_00_setup.md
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

## steps/step_01_dataset.md
Version: 1

### Goal
Choose the dataset jointly with the reviewer. The agent proposes and tests; the reviewer adds interests, candidates and knowledge; the agent decides with stated reasons.
### Scope and deliverables
Phase A (propose):
- DATASET_SELECTION.md with 5 to 6 public classification candidates from different domains, informed by the team interests from Step 0. Include at least one the reviewer named, if any.
- For each candidate, verified by loading it (not from memory): source and access method; task (binary/multiclass); samples; features (numeric/categorical); class balance; reduction needed to reach ≤10 qubits; why it is interesting / real-world story; quick difficulty signal (5-fold logistic regression balanced accuracy on standardized features); quantum runtime risk (kernel cost grows with samples squared; note if subsampling is needed); other risks (missing data, licensing, leakage-prone columns).
- Selection criteria with weights, stated in the file. Required criteria: public and citable; fits ≤10 qubits after reduction; not trivially easy (if a simple classical model is near 100%, there is no room to see differences); not so large that quantum runs exceed the time budget; a story the team can tell in plain terms.
Phase A ends with a STOP: post the comparison table and ask the reviewer:
  1. Which candidates interest your team, and why?
  2. Any candidate to add or remove?
  3. Anything you know about these datasets or domains that should weigh in?
  Wait for the reply. Record it in REVIEWER_NOTES.md.
Phase B (probe):
- For the top 2 to 3 after the reviewer's input: feasibility probe: load, preprocess to 4 features, time a 4-qubit fidelity kernel on 100 samples with the statevector route (Section 10.2), confirm 5 entries against the compute-uncompute circuit, report classical baseline numbers. Because the statevector route scales with N (not N²) in circuit runs, subsampling is needed only if N is in the thousands; state the largest N that keeps E1 inside budget.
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

## steps/step_02_question.md
Version: 1

### Goal
Fix the research question and falsifiable hypotheses, and audit the chosen dataset, before any model runs.
### Scope and deliverables
1. Data audit of the dataset decided in Step 1: size, class balance, missing values, feature types, correlation heatmap (figures/), components needed for 80/90/95% variance if PCA is used.
2. One research question, form: "Under what conditions does a quantum model match or fall short of classical models on this data, and why?" plus 3 to 4 hypotheses, each mapped to exactly one experiment: E1 main comparison, E2 entanglement/encoding ablation, E3 qubit sweep + kernel concentration, E4 trainable kernel.
3. PREDICTIONS.md: predicted outcome + reasoning per hypothesis, marked "pre-registered, <timestamp>". Include a section "Reviewer predictions" and ask the reviewer to fill it.
4. Three-sentence "why this dataset" text for the slides.
### Constraints
- No model training. Predictions must state a direction or threshold.
### Acceptance criteria
- Every hypothesis maps to one experiment; PREDICTIONS.md timestamped.
### Verification
- Class counts sum to the dataset size.
### Review questions
1. Can you defend this research question out loud in one sentence?
2. Are the predictions bold enough to be proven wrong?
3. Add your own predictions in PREDICTIONS.md; disagreements with the agent are kept side by side.

## steps/step_03_plan.md
Version: 1

### Goal
Write EXPERIMENT_PLAN.md, the full design of every experiment, frozen before building (Gate A).
### Scope and deliverables
For each experiment E1 to E4 (and E5 learning curve, optional):
- hypothesis tested; the single factor varied and its levels; everything held fixed
- models; metrics: accuracy, balanced accuracy, F1, ROC-AUC, sensitivity, specificity (or macro equivalents if multiclass), train time, parameter count
- splits: stratified 5-fold × 3 seeds, identical for all models
- hyperparameter search: equal budget per model family, inside training folds (Bowles et al.)
- runtime estimate from a measured micro-benchmark (one kernel matrix by the statevector route, one by compute-uncompute on a small block for cross-check, one VQC epoch on `lightning.qubit` with adjoint differentiation)
- the figure it produces and the report sentence it supports
Also: the preprocessing pipeline for this dataset (encoding of categoricals, scaling, reduction method and k, rescaling to [0, π]; for the amplitude-encoding level, L2 normalisation of the k reduced features instead of [0, π] rescaling, with zero-vector handling stated); a rubric map (criterion and presentation sub-criterion → experiment/deliverable, and Bronze/Silver/Gold → step that delivers it); confirmation of the cut list. E2 note: for the amplitude level, the factor varied is the encoding at fixed k features; qubit count changes as a consequence (⌈log₂ k⌉) and is reported, not hidden.
### Constraints
- Total compute ≤ 60 min; heavy runs cache to results/*.csv with a RECOMPUTE flag; ≤10 qubits everywhere.
### Acceptance criteria
- Each experiment varies exactly one factor; runtime estimates are measured and fit the budget.
### Verification
- Show the micro-benchmark output.
### Review questions
1. Does every experiment vary exactly one factor?
2. Is anything included only to look impressive?
3. Is the cut-list order right for your team?
Gate A: after PASS, EXPERIMENT_PLAN.md changes only through the Impact Check.

## steps/step_04_harness.md
Version: 1

### Goal
Build the shared evaluation harness and the classical baselines, so fairness is enforced by code.
### Scope and deliverables
1. data.py, preprocess.py: sklearn Pipeline implementing the preprocessing in EXPERIMENT_PLAN.md, ending with rescaling to [0, π], refit inside each fold.
2. evaluate.py: `run_experiment(model_factory, config)` running stratified 5-fold × 3 seeds, inner-fold search with fixed budget, all planned metrics, appending rows (config, seed, fold, timings) to results/<experiment>.csv.
3. classical.py: SVC(RBF), LogisticRegression, KNN (Durchmusterung's baseline set) on the same k reduced features; SVC(RBF) on all original features labelled `classical_ceiling`; SVC(poly, degree 2, coef0 0) on L2-normalised k features labelled `classical_twin_amplitude` (only if the amplitude level is in the plan).
4. tests/: leakage (preprocessor fit only on train indices), split identity across models, determinism (two runs equal), shuffled labels (balanced accuracy at chance ± 0.1). The leakage test must fail on a deliberately wrong pipeline that refits the scaler on test data (the starter notebook 09 pattern), proving the test can detect it.
### Acceptance criteria
- All tests pass; classical table printed for the planned k and the ceiling.
### Verification
- Compare classical numbers with the Step 1 probe; explain any large difference before proceeding.
### Review questions
1. Do the leakage and shuffled-label results convince you?
2. Do the baseline numbers look sensible?
3. Pick one test: can you explain what it proves to a judge?

## steps/step_05_quantum.md
Version: 1

### Goal
Build a reusable, tested quantum module (QHack 2021 winners' pattern: a general module, not one-off cells).
### Scope and deliverables
1. quantum_kernels.py: fidelity kernel computed by the statevector route (Section 10.2) with a `route="compute_uncompute"` reference option; feature map options: encoding {angle, ZZ, amplitude}, reps {1,2,3}, n_qubits ≤ 10 (asserted), entanglement {none, linear, ring}; optional trainable parameters (E4); optional finite shots (binomial model, Section 6); optional global depolarizing visibility v (closed form v²K + (1−v²)/2ⁿ). Test-vs-train kernel uses the same cached training states. sklearn-compatible estimator wrapping SVC(kernel="precomputed"). A `circuit_cost()` helper returns qubits, depth, total gates and two-qubit gates from `qml.specs`.
2. vqc.py: angle encoding + L trainable layers (entanglement options incl. none), ⟨Z0⟩ readout (or one-vs-rest if multiclass), Adam, cross-entropy, fixed epochs; `lightning.qubit` with `diff_method="adjoint"`; sklearn-compatible; records loss curve and gradient norms; parameters initialised from the run seed.
3. Circuit diagrams exported to figures/ (`qml.draw_mpl`).
4. tests/: kernel symmetric, PSD (min eigenvalue ≥ −1e-8), diagonal ≈ 1; one 1- or 2-qubit kernel value matched to a hand-derived formula; statevector and compute-uncompute routes agree to 1e-10 on a 10×10 block; amplitude kernel equals squared cosine similarity; depolarizing closed form matches the explicit density-matrix calculation on 2 qubits; shot model mean within 3 standard errors of K; entanglement "none" has zero two-qubit gates; constructing 11 qubits raises; VQC loss decreases on a toy set.
### Constraints
- Cite PennyLane docs/tutorials used. Log each design choice (encoding, ansatz, optimizer, learning rate) with a reason in DECISIONS.md.
### Acceptance criteria
- All tests pass; report time for a 200-sample × 4-qubit kernel.
### Review questions
1. Are the design reasons in DECISIONS.md strong enough to defend to a judge?
2. Can you follow the hand-derived kernel test?
3. Anything in the circuit choices you would change?

## steps/step_06_smoke.md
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

## steps/gate_B_audit.md
Version: 1
(Paste into a NEW agent session. The auditor does not use the review loop and fixes nothing.)

You are an independent auditor with no prior context. Using only README.md and the repository:
1. Set up the environment and reproduce notebooks/00_smoke_run.ipynb. Report whether numbers match the committed results exactly.
2. Hunt for data leakage: any fit on data including test indices (scalers, encoders, PCA/feature selection, kernel parameters, hyperparameter search).
3. Check fairness: identical splits, features and search budgets across quantum and classical models.
4. List every problem as BLOCKER / SHOULD-FIX / MINOR with file and line. Do not fix anything.

## steps/step_07_E1.md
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

## steps/step_08_E2.md
Version: 1

### Goal
Test whether entanglement and encoding drive performance (Bowles et al. found removing entanglement often did not hurt).
### Scope and deliverables
- Kernel and VQC: entanglement none / linear / ring; encoding angle vs ZZ (kernel also: amplitude, with `classical_twin_amplitude` on the same folds; expected to match it, which is the point: a quantum kernel that is classically closed-form); reps 1 to 3; one factor at a time per plan.
- Paired circuit printouts proving only the tested factor differs.
- Circuit cost per configuration (qubits, depth, two-qubit gates from `circuit_cost()`) next to its accuracy, so "does extra entanglement buy accuracy?" is answered against its gate cost.
- Figure with error bars; 3 to 4 sentence interpretation in DECISIONS.md (findings draft).
### Acceptance criteria
- Compared against PREDICTIONS.md; if entanglement does not matter, stated plainly with a proposed reason.
### Review questions
1. Does the interpretation explain why, or only restate numbers?
2. Your own explanation of the result?

## steps/step_09_E3.md
Version: 1

### Goal
Show how performance, kernel behaviour and cost change with qubit count, giving a mechanism for the results.
### Scope and deliverables
- n_qubits = reduced features ∈ {2, 4, 6, 8, 10} (capped by available features); all else fixed; classical models on the same k at each level.
- Kernel concentration: off-diagonal kernel mean and variance vs n_qubits (figure), linked to generalisation.
- Shot cost of concentration: from the measured off-diagonal mean K̄ at each n_qubits, the shots per entry needed for 10% relative standard error, (1−K̄)/(0.01·K̄) (Born-rule binomial variance, starter notebook 02). One line in the figure caption; feeds E4 part 2.
- Runtime-scaling figure: kernel time vs training-set size and vs qubits (Durchmusterung), CPU stated.
### Acceptance criteria
- One-sentence takeaway per figure in DECISIONS.md.
### Review questions
1. Does the concentration trend match the accuracy trend?
2. If not, is the mismatch reported plainly?

## steps/step_10_E4.md
Version: 1

### Goal
Test whether training the embedding improves on a fixed kernel (QHack 2021 winners: kernel-target alignment), and whether results hold under finite shots.
### Scope and deliverables
1. Trainable embedding kernel optimised by kernel-target alignment on training folds only (subsample to ≤150 if over budget; report it); compare to fixed ZZ kernel and RBF SVM on identical folds. Report alignment before/after.
2. Shot-noise check: best fixed kernel with shots ∈ {100, 1000, exact} using the binomial model on the compute-uncompute P(0…0) (Section 6); accuracy vs shots figure; report the min eigenvalue of each noisy training Gram and how a non-PSD Gram was handled (state it; do not silently clip). Compare with the E3 shots-needed estimate.
3. Optional depolarizing check (cut-list item 2): best fixed kernel at visibility v ∈ {1.0, 0.9, 0.7, 0.5} with the closed form v²K + (1−v²)/2ⁿ (starter notebook 03 mixing model). Report whether accuracy changes; if it does not, explain that the map is affine in K, so an SVM can absorb it into C and the bias, and say that this holds only for this global noise model, not for gate-level noise.
- Credit the PennyLane kernel-alignment tutorial and arXiv:2105.02276.
### Acceptance criteria
- Test folds never touched in alignment training. Every shot or noise result states its simulation model.
### Review questions
1. Is there any route for test data into alignment training?
2. Is the shot-noise result interpreted correctly?
3. Is the depolarizing result's scope (global noise only) stated clearly enough?

## steps/step_11_freeze.md
Version: 1

### Goal
Confirm conclusions are stable and freeze all numbers (Gate C).
### Scope and deliverables
- Rerun E1 to E4 with one extra unseen seed; flag any conclusion that flips.
- E5 learning curve only if time remains; otherwise record as cut.
- FINDINGS.md: per hypothesis → prediction, result, verdict, mechanism (evidence-backed or labelled speculation), limitation; plus "where quantum helps / struggles / why" in ≤150 words.
- Tag the repo `results-frozen`.
### Acceptance criteria
- Every number in FINDINGS.md traces to a results/ CSV row.
### Review questions
1. Which conclusion in FINDINGS.md is weakest?
2. Any explanation you would replace with your own?
After PASS, no result numbers change.

## steps/step_12_notebook.md
Version: 1

### Goal
Deliver the notebook judges run, written as a tutorial (QHack 2021 winners' pattern).
### Scope and deliverables
- notebooks/main.ipynb: question → data → design choices → E1 to E4 results (cached CSVs by default, RECOMPUTE flag) → findings. Run All ≤ 15 min.
- README: summary, setup (Python version), run commands, runtime and CPU, repo map, dataset source, code credits, AI-use statement, and a short "Starter material and framework" note (Section 10.1: why PennyLane rather than the starter notebooks' legacy Qiskit/Aqua, and which starter techniques we used).
### Acceptance criteria
- Clean-environment Run All passes; figures match frozen results.
### Review questions
1. Could a judge follow the notebook without you present?

## steps/step_13_report.md
Version: 1

### Goal
Write the ≤4-page report from FINDINGS.md, DECISIONS.md and DATASET_SELECTION.md only; no new numbers.
### Scope and deliverables
- Sections: question & dataset (with source and why chosen); approach (design choices with reasons); results (E1 table with mean ± std and p-values, 2 to 3 key figures); what we learned (helps/struggles/why, limitations); AI tool use (from REVIEWER_NOTES and DECISIONS logs, including that the AI agent made final build decisions and the team reviewed); who did what; references (Section 9 precedents + tools).
- Output: report/report.pdf. Apply any document style the reviewer specifies.
### Acceptance criteria
- ≤4 pages; body text ≥10.5 pt; every number traceable to results/; no claim stronger than the statistics.
### Review questions
1. Which sentences overclaim?
2. Are AI use and who-did-what accurate?

## steps/step_14_slides.md
Version: 1

### Goal
Slides and a spoken script that fit 5 minutes (presenting within time was rewarded in QHack judging).
### Scope and deliverables
- 6 to 7 slides: why this dataset; how the quantum model works in plain terms (circuit figure); fair-comparison setup; key numbers for both models; the "why" slide (ablation / concentration); honest conclusion; credits.
- Script ≈ 650 words with per-slide timing and speaker per slide.
- 12 likely judge questions with short accurate answers (fairness, leakage, encoding choice, dataset choice, why quantum lost/won, more qubits, AI use). Must include: "Is computing the kernel from statevectors cheating?" (Section 6: it is the exact infinite-shot value of the same ≤10-qubit circuit; shots tested in E4); "Why not use the starter material's Qiskit code or HHL/QBoost?" (Section 10.1, 10.5).
- Question drill: each member answers at least 3 of the 12 aloud; record who covers which.
### Acceptance criteria
- Script ≤ 4:45 at ~140 words per minute.
### Review questions
1. Did the timed rehearsal fit?
2. Which judge questions could your team not answer?

## steps/step_15_final.md
Version: 1

### Goal
Confirm everything regenerates from a fresh clone and meets the rules, then prepare submission (Gate D).
### Scope and deliverables
- Run steps/gate_D_audit.md in a NEW session; fix every BLOCKER; final commit; submission checklist (code link, report PDF, slides).
### Acceptance criteria
- Zero BLOCKERs; ready to submit by Nov 28 20:00.
### Review questions
1. Paste the Gate D auditor's findings.
2. Confirm submission done.

## steps/gate_D_audit.md
Version: 1
(Paste into a NEW agent session. The auditor fixes nothing.)

You are an independent auditor with no prior context. Clone the repository fresh, follow README.md only, and:
1. Run notebooks/main.ipynb in a clean environment; report runtime and whether every number in report/report.pdf matches the output.
2. Check the report against PROJECT_BRIEF.md Section 1: ≤4 pages, all required sections, dataset source, code credits, AI use, who did what.
3. List mismatches as BLOCKER / MINOR. Do not fix anything.
