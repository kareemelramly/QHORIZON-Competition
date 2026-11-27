Step 8 (E2) review: answers to Q1 to Q6

Summary. E2 supports a stronger and more general explanation than the agent's Q1 reason. At small input scales, every fidelity kernel tested reduces to a Gaussian kernel whose metric is set by the circuit. Entanglement only changes which directions in input space count as "far". That covers the angle, ZZ, z-only and Heisenberg arms with one idea.

Before E3, two things matter more than raising C:

The t and s grids must scale with width, or the small-width arms will hit their top edge.
At 1,000 shots, shot noise is about the size of heis-proj's feature signal at t = 0.05, and larger below it. The regime that makes heis-proj good is the one most exposed to shots.

Correction accepted. In Step 7 I gave two cases for the γ₀ rule. The data show the fixed-γ₀ case is the right one: the pooled variance is dominated by the features' fixed offsets, so t acts as the bandwidth and large C compensates. The linear-projection limit stands.

Q1. Does "entanglement is present but unused" hold

The conclusion holds. [FIX] the stated reason. "Pair phases dominated by their constant part" doesn't explain it. For one rep, the constant part cancels exactly in the fidelity overlap, whatever its size. What matters is the small-difference expansion.

For any encoding |ψ(x)⟩ and a small difference Δ = x − x′, the fidelity is:

|⟨ψ(x)|ψ(x + Δ)⟩|² ≈ 1 − ¼·ΔᵀFΔ ≈ exp(−¼·ΔᵀFΔ)

F is the quantum Fisher information (Fubini–Study) metric of the encoding. So at a tuned, small scale, every fidelity kernel is approximately an RBF with metric F. The data fit this:

Angle kernel: F = s²·I, which gives γ = s²/4. That is the 0.999999 correlation in H2(f).
ZZ, one rep: every gate is diagonal after the first Hadamard layer. Phase terms on different Pauli products don't mix, so F is constant: per-qubit terms plus, from each pair gate, extra weight along the direction xᵢ + xⱼ for ring or chain neighbours. Entanglement changes the metric, not the kernel's shape.
z-only is best: its metric is diagonal. The pair gates add weight to neighbour pairs chosen by column order, which has nothing to do with the data, so they slightly distort the metric.
zz-noquad (Gram correlation 1.000): the s²xᵢxⱼ term is higher order in this expansion, so removing it changes nothing.

[IDEA] Test it the same way as heis-proj. Compute F analytically for one-rep zz-fid (it is constant), then run a classical RBF with metric F on the same folds. Prediction: it matches zz-fid within 0.003 AUC. That gives one sentence covering every arm: at small scale, each quantum kernel is a classical Gaussian with a circuit-chosen metric.

On z-only's "Wilcoxon p = 0.015": the primary readout is the corrected CI, which includes 0. Report it as "not significant by the primary test; Wilcoxon nominally below 0.05, which ignores fold overlap". That's an example of why the corrected test was added.

Q2. "A classical RBF on a random linear projection"

Agree with the wording, with three additions:

"In the regime where it performs best (t = 0.03 to 0.05), the 10-qubit Heisenberg projected kernel is numerically reproduced, within 0.002 AUC, by a classical RBF kernel on a fixed 30 × 10 linear projection of the inputs, set by the circuit's random rotations, with t acting as the bandwidth. At t = 0.1, where higher-order terms matter, the classical control does 0.009 better."

The last sentence matters. Where heis-proj departs from its classical limit, it gets worse, not better. "Reproduced" is the right verb: it claims a numerical match, not identity.

Q3. The fixed-t = 0.05 number

Agree: keep the t = 0.1 headline. [FIX] the sentence.

"+0.007" is ambiguous. It is the gain over the headline, not over RBF. Give both: +0.007 over the t = 0.1 headline, and +0.003 vs RBF [−0.008, +0.014].
It was chosen on the test folds. t = 0.05 is the best of four t values compared on those folds, so the number is optimistic.

Suggested sentence:

"In a post-hoc sweep on the test folds, fixed t = 0.05 gave 0.911, +0.003 vs RBF [−0.008, +0.014]; this is still equivalent, and as the best of four values on these folds it is optimistic. The capped headline therefore understates heis-proj slightly, without changing the conclusion."

Don't go further.

Q4. VQC entanglement (−0.081)

The trainability explanation is fair as a hypothesis. Gradient norms alone won't settle it, but training loss can.

If the entangled VQC ends with a higher training loss, it is underfitting, which supports trainability.
If the two training losses are similar but the entangled model's test AUC is worse, the cause is inductive bias, not trainability.

Compare final training loss first. Gradient norms are supporting evidence.

[IDEA] The CNOT-free VQC scores 0.872, logistic regression 0.875. That's not a coincidence. With a product circuit and a weighted Σ⟨Zᵢ⟩ readout, each term depends on one feature only, so the model is additive: a sum of per-feature trigonometric functions. That sits in the same class as logistic regression on smooth per-feature transforms, so landing at its level is expected. It also matches the earlier prediction that the VQC would sit closer to logistic regression than to RBF.

Suggested wording:

"Removing CNOTs turned the VQC into an additive model, which reached the logistic-regression level. With 5 epochs at fixed settings, the entangled version did not reach that level. Descriptive, 5 folds, untuned."

Bowles et al. report the same direction for some of their quantum neural networks.

Q5. The rot99 sensitivity

Say it, with its range and its limits. Five folds aren't nothing:

"Across three fixed rotation draws, heis-proj's AUC moved by −0.012 to +0.003 (5 folds each), about the size of the headline CI's half-width. The equivalence conclusion survives; the point estimate depends on the draw by up to about 0.01."

Also note that one of three comparisons excluding 0 at 90% is close to what chance alone produces.

[IDEA] The mechanism explains this. The rotations fix A, so a rotation seed is a random choice of RBF metric AᵀA. Some random metrics fit the data worse than the plain identity metric that RBF uses. Prediction: the classical control built from seed 99's A drops by the same ≈0.012. If it does, the sensitivity is explained, not just measured.

Q6. Before E3

Agree with C up to 10⁶, plus three items, two of them [FIX].

[FIX] Width-scaled t and s grids. With n features, the summed squared distance grows roughly with n. So the best bandwidth parameter should grow as width falls, roughly as √(10/n), which is the earlier "optimal s ∝ 1/√n" prediction. A grid fixed at its 10-qubit values will push 2- and 4-qubit arms to the top edge. Scale each grid by √(10/n), keep 25 configurations, and record the rule before E3 runs.

[FIX] Shot noise against signal at small t, quantified with your numbers. At t = 0.01, the spread of each Pauli feature across samples is about 0.012 (√0.00014). That spread grows linearly with t:

t	Feature signal (sd across samples)	Shot noise at 1,000 shots (per feature)	Ratio
0.01	about 0.012	up to about 0.03	about 0.4
0.05	about 0.06	up to about 0.03	about 2
0.1	about 0.12	up to about 0.03	about 4

Prediction for E3 and E4: at 1,000 shots, heis-proj loses clearly at t ≤ 0.05, and tuning under shots pushes t back up. So the setting that makes heis-proj best in exact simulation is the one most damaged by sampling. That's the concentration story for projected kernels, with numbers, and a stronger Depth of insight result than the exact-simulation tie.

Large-C runtime. C up to 10⁶ on nearly flat kernels slows libsvm and can stop it on its iteration limit. Log convergence warnings and fit times per configuration. Check that the 25 configurations still fit in the 60-minute cap, and if they don't, cut E3 to one seed first, as the cut list allows.

Still open from Step 3: the degenerate 2-qubit Heisenberg ring (two bonds on the same pair of qubits). Decide in writing how the Heisenberg arm is defined at n = 2 before E3 runs.