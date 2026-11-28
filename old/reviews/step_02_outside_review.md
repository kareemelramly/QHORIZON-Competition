Step 2 review: answers to Q1 to Q5

Summary. Keep MAGIC but reject the reframed rule. The reframe makes the headline a tuned model beating an untuned one, which is the kind of comparison the 20-point Fair comparison line penalises.

I also see a mechanism the agent hasn't stated. At the tuned scale s = 0.03, the data-dependent entangling term in the ZZ map shrinks with s², while the single-qubit terms shrink with s. So tuning may simply switch off the data-dependent quantum part. That makes "tuned ZZ ≈ RBF" close to built in, and it is the most important thing to test in E2.

The mechanism behind tuned ZZ ≈ RBF

The ZZ map's pair angle is 2(π − s·xᵢ)(π − s·xⱼ). Expanded, that is a constant, plus a term linear in s, plus 2s²·xᵢxⱼ.

The constant cancels in the overlap for one rep. For more reps it becomes a fixed entangling gate that doesn't depend on the data.
The linear part behaves like extra single-qubit phases.
Only the s² term couples features, and at s = 0.03 it is about 30 times weaker than the linear terms.

So the tuned ZZ kernel should behave almost like a product (non-entangling) kernel. It isn't a sign that entanglement adds nothing at this width. It's a sign the hyperparameter search chose to remove it. That is a strong Depth of insight result, and it can be tested directly.

Q1. Research question

Agree with the direction, change the wording. Phase B already answered "does it match" (yes), so the current question risks being answered before E1 runs. The interesting part is why it matches. Proposed version:

"On MAGIC gamma-ray data, does a quantum kernel capture anything a tuned classical kernel does not, and when it falls short, is the cause bandwidth, qubit count or sampling cost?"

Defended in one sentence: "We tested whether entanglement gives the classifier anything a tuned RBF kernel lacks, and found that tuning mostly removes the part that is quantum."

That fits the rubric's "where it works, where it struggles, and why".

Q2. Are the predictions bold enough

Too safe: near-certain from what was seen, or true by definition

H1(a) and H2(b). Already seen in Phase B: a −0.005 gap, and default ZZ at −0.107. Keep them, but they are confirmations, not tests.
H2, amplitude vs polynomial twin. This is a mathematical identity and TR-T8 already tests it. Move it out of the hypotheses.
H3, more than 10⁴ shots at 10 qubits. At the default scale this is arithmetic: with K̄ = 0.0038, (1 − K̄)/(0.01·K̄) ≈ 26,000. The scale isn't stated, and a prediction without its condition can't fail. Say "at default scale", and add a separate prediction for the tuned scale.
H3, Spearman ρ > 0.8 for concentration vs width at default scale. Concentration growing with width is close to a known result.
H6(b), ARI < 0.05 on a near-identity Gram matrix. Near certain.

Possibly empty: H6(a). Gamma and hadron showers overlap heavily, so an unsupervised RBF clustering may itself score an ARI near 0. Then "quantum ≈ RBF within 0.05" passes trivially. Add a condition: H6(a) counts only if the RBF clustering's ARI is above 0.1.

Missing risky predictions

Interaction suppression. At the tuned scale, the ZZ Gram matrix has kernel alignment > 0.98 with the same circuit with the xᵢxⱼ term removed, and removing that term changes AUC by < 0.005.
Angle ≈ RBF mechanism. The tuned angle Gram matrix correlates > 0.98 with an RBF Gram matrix at matched γ. Tuned angle and tuned RBF both scored 0.863, and this test checks whether that is a coincidence.
Optimal scale vs width. The tuned s falls as qubits are added, roughly as 1/√n, keeping the summed effective distance constant.
VQC vs logistic regression. The VQC lands within 0.02 of logistic regression (0.831), not of RBF. This follows from the VQC being a linear model in its feature space with limited readout. It is falsifiable in either direction.
The two concentration features. FConc and FConc1 correlate at 0.98, so two qubits encode almost the same information. Dropping one changes AUC by < 0.005.
Q3. My predictions
ID	My prediction	Confidence	Differs from agent?
H1	Tuned ZZ within ±0.01 of RBF. VQC AUC between 0.81 and 0.84, closer to logistic regression than to RBF	Moderate	Tighter on ZZ, adds a VQC range
H2	ZZ and angle Gram matrices correlate > 0.98 at tuned scale. Ring vs linear within 0.005. VQC with ⟨Z₀⟩ readout and no entanglement trails entangled by > 0.05	High; moderate for the VQC	Yes, on the VQC
H3	Tuned s falls with width. ZZ within 0.02 of RBF at every width. At tuned scale, under 10³ shots per entry suffice for 10% relative error at 10 qubits	Moderate	Adds the tuned-scale shot count
H4	Trained kernel gains ≤ 0.005 and is not significant. Tuned ZZ loses < 0.02 at 100 shots. The noisy training Gram matrix has a negative minimum eigenvalue at both 100 and 1,000 shots	Moderate; high for the eigenvalue	Tighter on the gain, adds the eigenvalue
H6	RBF ARI below 0.1, which would make H6(a) uninformative	Low to moderate	Yes

Notes on two rows:

H2, VQC. This depends on the Step 0 readout flaw. If the readout is still ⟨Z₀⟩ only, the no-entanglement VQC sees only feature 0. Check whether the fix was applied before registering this.
H4, eigenvalue. At the tuned scale the kernel values are large, so 100 shots give small relative errors, and SVMs tolerate symmetric noise.
Q4. MAGIC and the reframed rule

Choose (b) on MAGIC: accept the dataset, reject the reframe, report the null. Three reasons.

It isn't quantum vs classical. The reframe compares an untuned model with a tuned one, a difference in tuning effort. Making it the headline weakens Fair comparison, which is also the first tiebreaker.
"Default scale" is our own convention. It comes from how features were rescaled to [0, π] and from the factor of 2 in the Havlíček map. PennyLane has no standard default, so the rule passes because of a preprocessing choice.
The −0.107 result still has a home. It belongs in E2 and E3 as the clearest evidence of concentration and how to fix it, not as the headline.

Option (c) costs 40 minutes for a dataset that Phase B also showed to be null, so it gains nothing. Record in DECISIONS.md that the reviewer's rule was dropped, and why. Stating the rule and its failure honestly is itself a Depth of insight point.

Q5. The equivalence margin

Choose (a) plus (c): make the confidence interval the primary readout, and keep TOST at ±0.02 as a disclosed secondary. Report the 90% CI of the paired AUC difference, using the Nadeau–Bengio corrected variance. That CI is exactly what an α = 0.05 TOST uses, so readers can apply any margin they like, and the post-hoc choice of 0.02 stops mattering. Also report the smallest margin at which equivalence would pass.

For (b), the most defensible independent argument comes from the design, not the results: the sampling error of AUC on one test fold. With MAGIC's 65/35 split, an AUC near 0.86 and about 200 test rows, the Hanley–McNeil standard error is roughly 0.025 to 0.03. A margin below that can't be resolved by a single fold anyway. That supports 0.02 to 0.03 without reference to Phase B, but it is a backup, not a replacement for the CI.

Data audit
Skewed features. Min-max scaling to [0, π] lets a few outliers squeeze most samples into a narrow angle range. Since s is a single global scale, each feature then gets a different effective bandwidth. A log or quantile transform inside the fold pipeline, before rescaling, would fix this. It applies equally to every model, so fairness holds, but it changes the Phase B setup, so record it as a deviation if adopted.
E3 feature order. E3 varies the width from 2 to 10 qubits on native features, so it needs a fixed rule for which features drop out first. Pick one now (for example, ranked by univariate AUC inside each fold) and write it into PREDICTIONS.md.