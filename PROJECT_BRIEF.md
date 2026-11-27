# PROJECT_BRIEF.md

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
   - Two files (reviewer request, Step 1): `reviews/step_NN_review_questions.md` with the full questions only, self-contained for an outside reviewer (context, numbers, options); and `reviews/step_NN_positions.md` with the answers of the agent, the prior-session report and any earlier outside reviewer. Commit both and send them in chat.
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
| 10 E4 trainable kernel + shots + E6 clustering | Fri 18:30 to 19:45 |
| 11 Stability + findings (Gate C) | Fri 19:45 to 22:00 |
| 12 Notebook + README | Sat 09:00 to 10:30 |
| 13 Report | Sat 10:30 to 14:00 |
| 14 Slides + script | Sat 14:00 to 16:30 |
| 15 Final audit + submit (Gate D) | Sat 16:30 to 19:00 |
| Buffer | Sat 19:00 to 20:00 (internal target); hard deadline Sat 23:59 |
| Rehearsal only, no code changes | Sun Nov 29 |

## 8. Cut list (drop in this order if behind)
1. E5 learning curve (Step 11 optional part). Cut at kit v3 launch because of the late start; reinstate only if Step 11 opens with ≥ 45 min spare.
2. E4 depolarizing-noise check (Step 10 part 3). CUT at Step 0 to pay for E6 clustering (Step 10 part 4, about 1 h).
3. VQC hyperparameter tuning in E1 (keep VQC at defaults)
4. Amplitude-encoding level in E2 (Step 8)
5. E4 shot-noise check (Step 10 part 2)
6. E4 trainable kernel (Step 10 part 1)
(E6 clustering, Step 10 part 4: cut between items 4 and 5 if behind.)
Never cut: any Gate, Step 7 (E1), Step 12, Step 13, Step 15.

## 9. Precedents we build on (cite in report)
- Hubregtsen et al., QHack 2021 winners, arXiv:2105.02276: trainable quantum embedding kernels; shipped a reusable module, a tutorial and a write-up.
- Bowles, Ahmed & Schuld 2024, arXiv:2403.07059: benchmarking QML; out-of-the-box classical models generally won; removing entanglement often did not hurt.
- Team Durchmusterung, QHack 2023 NVIDIA Challenge 2nd place: QSVM vs SVM/KNN/LogReg after classical feature reduction; reported sensitivity/specificity and runtime scaling. We add what their write-up lacked: error bars and significance tests.
- Havlíček et al. 2019, "Supervised learning with quantum-enhanced feature spaces", Nature 567, 209–212 (arXiv:1804.11326): origin of the ZZ feature map and the quantum kernel estimation setup we use.
- Schuld, Fingerhuth & Petruccione 2017, Europhysics Letters 119, 60002 (starter notebook 11): interference-based distance classifier on amplitude-encoded data. Its kernel is a closed-form function of the normalised inputs; we use the same idea as a "classically trivial quantum kernel" control in E2.

## 10. Toolchain and starter-material decisions
Evidence: compatibility check run Thu Nov 26 on Python 3.13 (Intel Xeon 2.1 GHz, CPU only) against current releases (qiskit 2.6.2, qiskit-aer 0.18.4, pennylane 0.45.1, pennylane-lightning 0.45.0, dimod 0.12.23). Rerun on the team laptop in Step 0.
Step 0 rerun, Thu Nov 26 22:35, agent workspace (Python 3.13.18, Intel Xeon 2.30 GHz, 2 cores): all versions match; 200x200 statevector Gram 0.455 s; compute-uncompute 4.47 ms/entry (≈ 89 s est.); routes agree to 5.6e-16; ZZ 4-qubit 2-rep compute-uncompute = 68 gates, 24 CNOTs, depth 38. Step 0 round 2 (22:55): reviewer requires Python 3.11. Pins changed to numpy 2.4.6 and scipy 1.17.1 (newest with 3.11 wheels; numpy 2.5.3 and scipy 1.18.1 have none); all else unchanged. Verified on Python 3.11.15 and 3.13: tests pass, all compatibility checks pass, statevector Gram 0.547 s, compute-uncompute 5.65 ms/entry, routes agree to 5.6e-16, 68 gates / 24 CNOTs / depth 38. pennylane-lightning 0.45.0 has a cp311 win_amd64 wheel (no source build). Team laptop (laptop-j9oaoaq2, Windows x64) rerun PENDING: the reviewer runs `scripts\setup_env.bat` there.
10.1 Framework: PennyLane (`default.qubit` for kernels, `lightning.qubit` with adjoint differentiation for the VQC). The starter notebooks target Qiskit 0.x + Qiskit Aqua + D-Wave Ocean on Python 3.7; on current Qiskit, `from qiskit import execute`, `from qiskit import Aer`, `qiskit.aqua`, `qiskit.tools.visualization` and the `cu1`/`cu3` gates all fail to import or no longer exist. Porting them costs time and adds nothing to a kernel/VQC study. Qiskit is not a dependency. (Precise reason, for the report and Q&A: this argues against porting the old notebooks, not against modern Qiskit, which works. PennyLane is chosen because lightning.qubit with adjoint gradients serves VQC training, qml.kernels and qml.specs cover E2 to E4, and the requirements are written around it.) dwave-networkx and minorminer are not needed (annealing is out of scope).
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
- 06/08/10/12 Annealing, thermal sampling, max-cut clustering, Boltzmann machines: unsupervised or generative; no direct classifier for our task within the time budget. Exception adopted at Step 0: notebook 10's idea of clustering by a similarity graph is used in E6 as spectral clustering on the quantum Gram matrix (no annealer).
