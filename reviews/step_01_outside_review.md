Step 1 review: answers to Q1 to Q5

Summary. The gap rule is the weakest part of this step, and I'd change it before Phase B rather than after. In five of the six rows that list a "best quantum" model, it is the angle kernel. The angle kernel is a classical cosine kernel, and for small differences it is close to an RBF kernel with a fixed width. So the screen mostly compared two classical kernels, one of them untuned. After fair tuning I expect the gap to close on every dataset (confidence moderate to high). Send MAGIC, Phoneme and SAheart to Phase B, and write that prediction into PREDICTIONS.md before Phase B runs.

The rule itself (challenging the premise)

The rule selects a dataset because it shows a gap and then reports that gap as a finding. That is circular. Three things make it worse:

Chance alone. Seven datasets were screened and one passed narrowly (Phoneme, gap −0.038 against an sd of 0.036). That is roughly what chance alone would produce.
Wrong noise measure. It compares a gap between means with the sd of individual folds. The noise that matters is the spread of the paired per-fold differences divided by √5. Because both models see the same folds, that is usually much smaller than either model's own spread.
It favours size. Small datasets have large fold sd, so they fail almost automatically. The rule ends up selecting large datasets more than it selects a quantum effect.

The rubric doesn't need a quantum-vs-classical gap ("You do not need to beat the classical model"). What it rewards is something to explain. That already exists: ZZ trails angle by 0.06 to 0.17 AUC on every dataset in the table, because of kernel concentration. That is a real, explainable effect.

Q1. Which candidates interest me

MAGIC. First choice, for technical reasons:

Its 10 native features fill the 10-qubit cap with no PCA, so the E3 qubit sweep from 4 to 10 qubits comes naturally.
It has the smallest fold sd (0.017), so a real difference would be easiest to detect.
Gamma-ray vs hadron detection is a good physics story for a quantum audience.

Phoneme. Second. It has 5 native features and is the only dataset that passed. The story (telling nasal from oral vowels, as I recall) is clear but less gripping on stage.

SAheart. Keeps a medical option at 9 native features. On defaults it trails classical by 0.021, inside the fold sd of 0.033.

Each of these has a real "why this dataset" answer: the native feature count fits the qubit budget, so PCA doesn't confound the results. That answer is worth more in the 4-point "Problem and approach" line than a medical framing.

Q2. Add or remove

ILPD: disagree with adding it. It is small (583 rows), so its fold sd will be large and it would fail the rule for the same reason Heart and Ionosphere do. The download is cheap, but the expected payoff is low.

Remove:

German credit. It carries a fairness problem (more on that below) and fails the rule.
Heart Cleveland. Only 303 rows. It ties on defaults (+0.002) with a 0.032 fold sd, so it is unlikely to pass.
Ionosphere. Its 34 features need PCA, which conflicts with the native-width plan. It has the largest fold sd in the table (0.046), and from memory one of its features is constant.

Cite both sources. PMLB repackages UCI data, recoding labels and encoding categorical features. Cite the PMLB commit together with the original UCI ID (TR-C2), and say what PMLB changed.

Q3. Things the table doesn't show

All of these are from memory, so the agent should verify each one by loading the data.

MAGIC. The data come from Monte Carlo simulation, not telescope observations. Labels are exact, but "real-world data" in the challenge question needs a sentence of honesty. The original papers judged performance at low false-positive rates, not overall AUC. Mention that if asked.
Phoneme. The classes are imbalanced, about 70/30, and the 5 features are normalised harmonic amplitudes. Report balanced accuracy next to AUC.
SAheart. This is a retrospective sample with cases oversampled, so prevalence isn't real-world. It is fine for comparing models but not for clinical claims. One feature (family history) is categorical and needs encoding inside the pipeline.
German credit. Its features include combined sex and marital status, and foreign-worker status. A judge could raise this. Another reason to drop it.
Heart Cleveland. A few rows have missing values in two columns, and the label is binarised from a 0 to 4 scale.
Subsampling. For MAGIC and Phoneme, save the subsampled indices, not just the seed (TR-D3).
Medical story. It matters less than it seems. It invites "would you deploy this?" questions, which a 10-qubit simulator study can't answer well.
Q4. Default-settings gap vs tuned gap

Agree with tuning, and report both. Your read of ZZ is supported by the numbers. In the Havlíček map, the angle for each feature pair is 2(π − xᵢ)(π − xⱼ). With features in [0, π] that reaches about 20 radians and wraps around several times. The phases come out nearly random, which matches the 0.09 mean off-diagonal kernel value you measured.

The angle kernel tells the same story. Its fidelity Πcos²(Δᵢ/2) ≈ exp(−ΣΔᵢ²/4) for small differences, which is an RBF kernel with γ = 1/4 and no tuning. On Phoneme, the 0.038 shortfall is very likely a mismatched width, not anything quantum. Tuning the input scale should make the angle kernel close to RBF.

Two conditions for Phase B:

Equal budget. Count configurations, not parameters. For example, 5 scales × 5 values of C for each quantum kernel, against 5 values of γ × 5 values of C for RBF. Logistic regression gets a C grid of the same total size.
Paired measure. Measure the gap with the per-fold paired differences, not the classical fold sd.

If nothing passes after tuning: drop the rule and report the null result. The headline becomes something like "a tuned quantum kernel at this width behaves like a classical RBF kernel, and entanglement mainly changes the effective bandwidth." Variation then comes from E2 to E4.

Expect any surviving gap to shrink in E1 relative to Phase B, because of winner's curse: the dataset was chosen partly because its gap looked large. Record that prediction too.

Q5. Phase B candidates

Recommendation: MAGIC, Phoneme and SAheart. Drop Ionosphere. Three is enough with about 24 hours left. They cover 5, 9 and 10 native qubits and span physics, speech and health.

Phase B should also time one VQC epoch at 10 qubits on MAGIC. That is the largest runtime risk in the project, and it remains unmeasured.

One disclosure point: Phase B is effectively a preview of E1 on the chosen datasets. PREDICTIONS.md should say that the screen and Phase B results were seen before the main run, the same treatment as Pima's prior results.