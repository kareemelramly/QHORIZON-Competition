Step 3 review: headline models and Q1 to Q5

Summary. Use two headline models: the tuned RBF SVM on the classical side and heis-proj on the quantum side, with zz-fid kept central in E2 and E3. Two conditions apply before heis-proj is final. First, check its qubit count: Bowles et al. build this kernel on d + 1 qubits, which for MAGIC's 10 features is 11 qubits and breaks the competition rules. Second, E2 needs a classical-features control that answers the question Bowles et al. leave open, so "it's an RBF on quantum features" can be tested rather than only admitted.

Don't add a model with more than 10 qubits, even if it scores better. "Keep circuits to 10 qubits or fewer" is a ground rule in the problem statement and a MUST in TR-C1, so a larger model would be disqualifying.

Your direct questions

Classical model: tuned RBF SVM. It tied for best on MAGIC (0.863), and it is the natural twin of every kernel model. Logistic regression (0.831) and KNN (0.839) stay in the table but not in the headline. Adding gradient boosting would probably raise the classical ceiling on tabular data like MAGIC, but you said you'd prefer fewer models, and it doesn't change the quantum story.

Is the Hamiltonian encoding better? Not on accuracy. Its lead is within noise on your dev data. Bowles et al. found the projected kernel did no better than the SVC across their benchmarks, and in higher dimensions its Gram matrices resembled the SVC's more than those of the other quantum kernels. Its real advantages are cost and measurement, covered below. That is a design argument, not an accuracy argument, and it should be presented that way.

The Heisenberg gate also has a plain-language reading for the slides. XX + YY + ZZ = 2·SWAP − I, so each data gate exp(−iθ(XX+YY+ZZ)) is, up to a global phase, cos2θ·I − i·sin2θ·SWAP. In plain terms: each feature sets how much two neighbouring qubits swap their states. That one line covers the 4-point "how your quantum model works, in plain terms".

Don't confuse this with the "Hamiltonian encoding" in Doc 1 §11 (Ising or HHL-style). That is a different, fault-tolerant idea.

Quantum kernel vs density kernel. There are three different things here:

Kernel	What it compares	Status
Fidelity kernel tr[ρ(x)ρ(x′)] (zz-fid, angle-fid)	The full 10-qubit states	Needs one circuit per pair (O(N²)). Concentrates as width grows. Exponentially many shots once values are tiny
Projected kernel (heis-proj)	Only the single-qubit reduced density matrices: 30 numbers tr[Pρₖ] per sample, fed into an RBF	One circuit per sample (three measurement bases). Each feature needs about 1/ε² shots regardless of qubit count
Schuld's density-matrix trick (Doc 2 §7)	Builds the whole Gram matrix as one density matrix	Fault-tolerant only, not runnable. Mention only if asked

The projected kernel is the most useful of the three for this project because it is the only one whose shot cost doesn't grow with width. That links it to the E3 shot story.

Q1. Headline quantum model

Agree with heis-proj, under three conditions.

Qubit count. If the build follows Bowles et al. (n = d + 1), it is 11 qubits. Two legal fixes:
Use a 10-qubit ring, giving 10 bonds for 10 features.
Use a 10-qubit chain with 9 features, dropping FConc1, which correlates with FConc at 0.98. This option is easier to defend, because the dropped feature is almost redundant.
TR-T10's "11 qubits raises an error" test should cover this model too.
A control for the Bowles question. In the Heisenberg embedding, data enters only through two-qubit gates, so there is no "remove entanglement" ablation with the same data path. Add a product-projected twin to E2: RY(xᵢ) on each qubit, local Pauli expectations, then the same RBF. Its features are just sin xᵢ and cos xᵢ. If heis-proj ≈ product twin ≈ RBF, the Heisenberg dynamics adds nothing. If heis-proj beats the twin, it does. Either way it is a direct answer to Bowles et al.'s open question, which is strong Depth of insight material.
Equal tuning budget. heis-proj has three hyperparameters (t, γ and C), while RBF has two. Count configurations, not parameters, as in Phase B.

On the agent's point 1: picking the model that led on dev data is selection on results. It is acceptable only because the dev set and the experiment pool don't overlap. State that in DECISIONS.md, along with "lead within noise".

Q2. VQC

Agree with (b), with two fixes.

Arithmetic. 5 epochs × 15 folds × 12 s is 900 s, or 15 minutes, not 25. Either the estimate includes something unstated or one number is wrong. Measure it in Step 3, as planned.
Untuned is not comparable. An untuned VQC against tuned classical models is the same tuned-vs-untuned comparison we rejected for the gap rule. Label it as fixed settings, exclude it from any significance claim, and show its loss curve. Five epochs may leave it undertrained, and the curve is how a judge would see that.

Also confirm the Step 0 readout fix (⟨Z₀⟩ only means the no-entanglement VQC sees only one feature) is in the build.

Q3. Gap rule

Agree on the substance: keep MAGIC, drop the reframe, report that the original rule failed. One check: in Step 2 I chose option (b) as labelled there. If the labels were renumbered in this step, make sure DECISIONS.md records the substance rather than the letter.

Q4. Predictions

Agree with the first two. The TPR prediction is underpowered as written.

MAGIC's negatives are the hadrons, 35% of the data. With test folds of a few hundred rows, FPR 0.05 corresponds to just a handful of hadrons, so TPR at that point will swing by several points between folds. "Within 0.03" could then pass or fail on noise. Two options:

Pool decision scores across the five folds within each seed before reading off the TPR.
Use partial AUC over FPR from 0 to 0.1, which is more stable.

Yu et al. supply a risky prediction worth registering. They claim QML is better at controlling false positives. But their evidence is a precision gap (0.90 vs 0.85) for one model pair on a 4-qubit image task, and precision at a default threshold reflects the threshold as much as the model. My prediction: at matched FPR, heis-proj's TPR is not significantly higher than RBF's. That directly tests a published claim on your data, and the rubric rewards that kind of test.

My ±0.01 ZZ-vs-RBF prediction moving to E2 is fine.

Q5. Mechanism story

Agree with the narrowing, and I'm updating my Step 2 claim. The data support "the data-dependent entangling term is present but unused", not "tuning switches the quantum part off". The s² argument showed the term is weak, but it didn't show the term is absent. Use the agent's wording, but only once E2 repeats the diagnostic on the experiment pool.

The E3 comparison between projected and fidelity kernels has a fairness trap. As the state becomes more entangled, single-qubit reduced states approach maximally mixed, so all 30 Pauli features shrink toward 0. With exact simulation, the classical γ can rescale that shrinkage away, so the projected kernel will look as if it never concentrates. The shrinkage only becomes a problem once shot noise is comparable to the feature values. E3 must therefore compare both kernels at the same finite shot budget, or the comparison favours the projected kernel by construction.

From memory, Thanasilp et al. (2024) show that projected kernels can also concentrate exponentially, so "projected kernels delay concentration" shouldn't go into the report untested. My prediction: at default settings, the projected kernel's off-diagonal spread decays more slowly with width than zz-fid's. At a fixed shot budget, its advantage at 10 qubits is smaller than exact simulation suggests.