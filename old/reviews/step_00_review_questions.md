# Step 0 review questions (self-contained, for an outside reviewer)

## Context you need
- **Competition:** Q//Horizon 2026 (AUC / Afretec). Build a quantum ML classifier on a public dataset, compare it fairly with classical models, and explain where quantum helps or fails and why. Beating classical is not required.
- **Rules:** at most 10 qubits; simulators allowed; any framework; cite the dataset and any reused code; state how AI was used. Team of up to 4; every member must be able to explain the work in Q&A.
- **Deadline:** Sat 28 Nov 2026, 23:59 Cairo. Deliverables: runnable repo + README; report PDF of at most 4 pages; slides for a 5-minute talk plus 3 minutes of Q&A on 30 Nov.
- **Scoring (out of 100):**

  | Line | Points |
  |---|---|
  | Working and reproducible | 20 |
  | Quantum design justified | 20 |
  | Fair comparison (tiebreaker 1) | 20 |
  | Depth of insight (tiebreaker 2) | 15 |
  | Code and report quality | 10 |
  | Presentation (problem 4, results 4, timing 3, questions 4) | 15 |

- **How the work is run:** an AI build agent works from a step-by-step kit (v3). The reviewer (Kareem Abdellatif) comments on each step.
  - The kit says the agent's decisions are final.
  - A technical-requirements document (v1.0) fixes the stack and protocol. It names PennyLane as the framework, with Qiskit excluded. It requires a fidelity quantum kernel plus a variational quantum classifier (VQC), stratified 5-fold × 3 seeds, and a paired Wilcoxon test.
- **Earlier work:** a session from 21:21 to 22:05 on 26 Nov, held before kit v3 existed, produced a decisions report with different choices. That report is the third voice below.
- **Step 0 status:** the scaffold is built and every check passes in the agent's cloud workspace. The check on the judging laptop (Windows x64) has not run yet.

## Q1. Team members and roles
The report needs a "who did what" section. Every member must explain the work in Q&A, which is worth 4 points.
- **Decisions report:** Kareem Abdellatif is the only member and owns every role. A "can I explain it" checklist of 15 concepts replaces the role split.
- **Agent:** agrees. With one person, Kareem must cover all 12 drilled judge questions alone, and the checklist goes into the slides step.
- **Question:** is the team really one person? Is anything wrong with the plan for solo Q&A?

## Q2. Judging laptop and Python version
The final notebook must run on the laptop used for judges' questions.
- **Agent:** found laptop `laptop-j9oaoaq2` (Windows x64, Miniconda installed). The available Python is 3.11.
  - The verified stack (numpy 2.5.3, scipy 1.18.1) has no Python 3.11 builds. It does install on 3.12 and 3.13.
  - **Recommendation:** create a conda env with Python 3.13 and keep the verified pins, rather than downgrading packages for 3.11.
- **Question:** is a separate Python 3.13 conda env acceptable on this laptop, or must the project run on the existing 3.11?

## Q3. Domain and dataset direction
Step 1 must propose 5 to 6 candidate datasets, verified by loading them, and the dataset is decided jointly.
- **Decisions report:** medical domain, specifically the Pima Indians Diabetes dataset (768 rows, 8 numeric features, 34.9% positive). That maps to 8 qubits with no reduction. The report skipped the shortlist, and an earlier session already ran a full model comparison (E1) on Pima: all models were within about 0.01 ROC-AUC of each other, around 0.83 to 0.84.
- **Agent:** medical is a good story and Pima fits technically. There is a problem, though: the rules require hypotheses and predictions to be timestamped before any model runs, and Pima results have already been seen.
  - **Proposal:** still build the required shortlist. If Pima wins, state openly in PREDICTIONS.md that earlier results were seen.
- **Question:** Pima with that disclosure, or a fresh dataset so the predictions are blind? Which other domains (health, finance, physics, environment) should the shortlist include?

## Q4. Framework: PennyLane or Qiskit
- **Decisions report:** Qiskit 2.6.2 with qiskit-machine-learning. E1 code was written for that stack, but it is not in the current repo.
- **Kit v3 and technical requirements:** PennyLane 0.45.1 plus pennylane-lightning; Qiskit excluded because the starter notebooks' Qiskit APIs no longer import.
- **Agent's decision:** PennyLane. The requirements are newer and binding. The earlier E1 also used a different protocol (10 × 5 folds and a Nadeau–Bengio test, against the required 5-fold × 3 seeds and Wilcoxon), so it would have to be rerun anyway.
- **Question:** is there a reason to prefer Qiskit, for example that the presenter can defend Qiskit code much more easily in Q&A? Without new information, PennyLane stands.

## Q5. Scope conflicts to settle in Step 3
1. **VQC.**
   - *Report:* cut it.
   - *Requirements:* VQC is mandatory (TR-V1, TR-V2).
   - *Agent:* keep it; only its hyperparameter tuning is on the cut list.
2. **Trainable kernel.**
   - *Report:* cut it now.
   - *Kit:* it is the last item on the cut list.
   - *Agent:* keep it at that position and cut it only if time runs short.
3. **Statistics.**
   - *Report:* Nadeau–Bengio corrected t-test plus a TOST equivalence test at ±0.02 AUC. It argued Wilcoxon cannot reach p < 0.05.
   - *Requirements:* Wilcoxon signed-rank test on the 15 paired fold scores.
   - *Agent:* run Wilcoxon as required, with Nadeau–Bengio and TOST added. The report's Wilcoxon argument applied to 5 seed means; with 15 paired folds the minimum p is far below 0.05. The folds do overlap, though, which makes naive tests overconfident, and that is why the corrected test is worth adding.
- **Question:** do you agree with each of the three? Is anything here included only to look impressive, or missing?

## Q6. Who has the final say
- **Decisions report:** Kareem is the only decision-maker, and the AI drafts.
- **Kit:** the agent decides, and the reviewer challenges with [FIX] (factual error, which needs evidence) or [IDEA]. One reconsideration per item, and only with new information.
- **Question:** is this split acceptable, or should the reviewer hold a veto on particular topics (dataset, headline claim)?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
