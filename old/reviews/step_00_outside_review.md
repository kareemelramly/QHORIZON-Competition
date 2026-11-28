# Step 0 review: answers to Q1 to Q6

**Summary.** I agree with the agent on Q2, Q4 and most of Q5. On Q1 and Q3 I agree with conditions. On Q6 I disagree. I also found two things the agent hasn't raised. First, the specified VQC ignores all but one feature when entanglement is "none". Second, the ±0.02 TOST margin was chosen after the Pima results had already been seen.

## Q1. Team members and roles

**Agree, with a condition.** Only you can confirm the team size against the registration; nothing in the documents says. If the registration lists only you, the plan is fine.

The risk is not covering 12 questions alone. The risk is defending decisions an agent made. The kit makes the agent's decisions final, and TR-C4 requires the report to say so. A judge can then reasonably ask "why did you choose X?", and "the agent chose it" earns nothing in Q&A. So the 15-concept checklist should be things you can derive from scratch, not things you can recognise. These are the ones that will come up:

- Why a fidelity kernel is PSD: Σcᵢ*cⱼ⟨φᵢ|φⱼ⟩ = ‖Σcⱼφⱼ‖² ≥ 0.
- The angle-encoding kernel Πcos²((xᵢ − x′ᵢ)/2), and why it is classically cheap.
- Why compute-uncompute instead of a swap test (n qubits vs 2n + 1).
- What kernel concentration looks like in a Gram matrix.
- Why the comparison is fair.

"Who did what" should separate your work (review, the dataset decision, the final claims) from the agent's (the build), and not list a single person owning every role.

## Q2. Python 3.13 environment on the judging laptop

**Agree.** A separate conda env leaves the existing 3.11 untouched, and downgrading verified pins would mean redoing the Step 0 check anyway.

Three things the agent may not have covered:

- **Jupyter kernel.** Register the 3.13 env as a Jupyter kernel (ipykernel) and select it explicitly. A notebook started from base Miniconda silently runs 3.11, and that is the most likely way "Restart & Run All" fails on the day.
- **Windows wheels.** The verification ran on Linux. Confirm on the laptop that pennylane-lightning 0.45.0 installs from a Windows wheel rather than building from source.
- **Who reproduces.** The "Working solution" criterion is scored when judges reproduce your results, presumably on their machines, not your laptop. Ship an environment.yml that pins python=3.13, so a judge's default Python doesn't break the install. TR-P1's 15-minute limit also needs measuring on this laptop, not the Xeon.

## Q3. Dataset

**Recommendation: Pima with disclosure, with one blind alternative on the shortlist (confidence moderate).**

The contamination is narrower than it sounds. The earlier session saw only the head-to-head result, everything at about 0.83 to 0.84 ROC-AUC. It did not see the E2 to E4 experiments: encoding, reps, qubit count, concentration and shots. So PREDICTIONS.md can mark the head-to-head prediction as made after seeing results, and keep everything else blind. Switching datasets costs Step 1 hours out of a roughly 25-hour budget to protect a single prediction.

The real weakness of Pima is that the earlier session already showed every model tying. Encoding effects may then sit inside fold-to-fold variance, which makes the Gold-level "what changes the results" harder to show. The qubit-count concentration experiment works on any dataset, so Depth of insight still has an anchor.

Two Pima specifics the agent should have flagged:

- **Hidden missing values.** Zeros in glucose, blood pressure, skin thickness, insulin and BMI mean "missing". From memory, about half of the insulin values are zero. Imputation has to sit inside the fold pipeline (TR-D1), and a judge who knows the dataset will ask about it.
- **Citation.** Cite it as the NIDDK dataset via UCI or Kaggle, with the exact version (TR-C2).

For the shortlist, avoid datasets where everything already scores near 1.0, such as Breast Cancer Wisconsin or banknote authentication. They leave nothing to compare. Candidates from memory, which the agent must verify by loading:

| Dataset | Domain | Size (from memory) | Why it's useful |
|---|---|---|---|
| ILPD (Indian Liver Patient) | Health | 583 rows, 10 features | Keeps the medical story, harder than Pima, 10 features fills the 10-qubit cap |
| Heart Disease Cleveland | Health | 303 rows, 13 features | Medical alternative |
| Ionosphere | Physics | 351 rows, 34 features | Needs reduction |
| MAGIC gamma telescope | Physics | 19,020 rows, 10 features | Needs subsampling |
| German credit | Finance | 1,000 rows, 20 features | Finance option |

ILPD is the best blind alternative.

## Q4. PennyLane or Qiskit

**Agree with PennyLane, but the stated reason is weak.** "Qiskit excluded because the starter APIs no longer import" argues against porting the old notebooks, not against modern Qiskit. The Technical Requirements themselves show that Qiskit 2.6.2 with AerSimulator works. Don't repeat that reason in the report or in Q&A. The reasons that hold up:

- E1 has to be rerun anyway under the new protocol.
- lightning.qubit with adjoint gradients is the requirement for VQC training.
- The rest of the requirements are written around PennyLane.

On defending the code: if you didn't write either version, familiarity favours neither. Doc 2's material is written in Qiskit terms (unitary_overlap, Sampler, transpilation to Heron gates), so be ready to translate. The statevector Gram |SS†|² has no framework dependence.

One honest limitation to state: qml.specs reports logical depth on a simulator, with no transpilation to a hardware gate set. Your depth figures are lower bounds on what hardware would need.

## Q5. Scope conflicts

**VQC: agree, keep it.** It is a MUST, and the Gold level asks for different circuits. But TR-V1 as written has a flaw: angle encoding with entanglement "none" and a ⟨Z₀⟩ readout makes the state a product state, so ⟨Z₀⟩ depends only on feature 0 and qubit 0's parameters. The model ignores the other seven features. Either change the readout to Σᵢwᵢ⟨Zᵢ⟩ or a small classical linear head, or drop "none" for the VQC and keep it only for the kernel (TR-T10). This is a [FIX], not an [IDEA]. It also needs a TR-T11-style test.

Doc 2 also gives the VQC a prediction to pre-register: with a fixed encoding, a kernel SVM on the same encoding should match or beat the VQC on training data (Schuld 2021). Doc 2 notes this result comes from outside its sources, so check it before quoting. Time one epoch before budgeting, as the risk list says.

**Trainable kernel: agree.** Keep it last on the cut list. Its parameters must be fitted inside each training fold (TR-D1), which means recomputing the Gram matrix per optimisation step, so it is the most expensive item per insight gained.

**Statistics: agree on the arithmetic, disagree on the margin.** The agent is right on the numbers. The exact two-sided Wilcoxon minimum p is 2/2⁵ = 0.0625 for 5 pairs, which can never reach 0.05, and 2/2¹⁵ ≈ 6e-5 for 15. Adding Nadeau–Bengio is justified, because the 15 scores aren't independent (training sets overlap and the 3 seeds reuse the same samples), so a plain Wilcoxon overstates significance.

The problem is TOST at ±0.02. That margin was picked by someone who had already seen the models land within about 0.01 of each other, so it is set up to pass. Either justify it independently before any runs (for example, tie it to the fold standard deviation or a clinically meaningful AUC difference) or disclose how it was chosen.

TOST itself is not decoration. If the headline is "quantum matches classical", TOST is the only test that supports that claim, because "not significant" does not mean "equivalent".

What's missing is a pre-registered primary comparison. Many quantum configurations tested against "best classical" invite cherry-picking. PREDICTIONS.md should name which test is primary and which configuration is the headline, chosen inside the training folds.

## Q6. Who has the final say

**Disagree with the agent having the final word on everything.** It's fine for engineering choices, and the rule of one reconsideration, only with new information, prevents churn.

But you are the entrant. You present, you answer questions, and you sign the AI-use statement. You should hold a veto on four things:

- the dataset
- the headline claim and its wording
- what is disclosed (AI role, prior Pima exposure, how the TOST margin was chosen)
- any cut that drops a MUST requirement

The agent should keep the final word on everything else.