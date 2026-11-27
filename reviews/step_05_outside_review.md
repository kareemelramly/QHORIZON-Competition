# Step 5 review: design reasons and circuit choices

**Summary.** I agree with Q1, Q2, Q4 and Q5, with small additions. On Q3 I disagree in one place: the seed-2026 random rotations and the feature order are part of the model, and checking them is a sensitivity analysis, not tuning, provided every result is reported and the headline stays on seed 2026. It costs about 5 minutes.

There's also a cheap addition from Huang et al. 2021 that speaks directly to the competition's "when is it worth it" question.

## Q1. Design reasons

**Agree, with one thing to pin down.** "γ fixed by the γ₀ rule" needs its formula stated in DECISIONS.md. Fixing γ can only handicap heis-proj, so it's fair to the classical side. But if the rule adapts to the data (for example, γ₀ = 1/(30 · Var of the measured features), computed on training rows), it automatically rescales the feature shrinkage that comes with more entanglement. Exact-simulation E3 results would then hide concentration for the projected kernel by construction. That's the trap I raised in Step 3, and it makes the E3 comparison at 1,000 shots essential, not optional.

**Addition: Huang et al.'s geometric difference.** In their 2021 paper (Power of data in quantum machine learning), they define a geometric difference between a classical Gram matrix and a quantum one:

g = √‖√K_Q · K_C⁻¹ · √K_Q‖

Roughly, if g is small, the classical kernel can match the quantum one on any labels, so no prediction advantage is possible. I'm quoting this from memory; check the exact form and the regularisation before using it.

It costs seconds on the Gram matrices E1 already produces, with no new runs. It turns "heis-proj ties RBF" into "heis-proj could not have beaten RBF on this data, and here is the number." Log it as an analysis-only addition through the impact check. Use a regularised inverse, K_C + λI.

## Q2. Hand-derived test

**Agree. Both derivations are correct.**

- **Angle:** RY(sx)|0⟩ sits at Bloch angle sx, two such states overlap by cos(s(x − x′)/2), and squaring gives the kernel.
- **ZZ-style:** H then P(2sx) gives (|0⟩ + e^{2isx}|1⟩)/√2, so the fidelity is cos²(s(x − x′)).

**A point the agent didn't draw out:** at the same s, the ZZ-style kernel oscillates twice as fast as the angle kernel. Tuned s values are therefore not comparable across encodings: s_ZZ ≈ s_angle/2 gives the same single-qubit kernel. That matters for the "optimal s falls with width" prediction and for any slide that puts s values side by side. A judge who spots the factor of 2 will ask about it.

**Expected follow-up to the product test:** "Then why run it on a quantum computer?" Answer: "We don't need to. It's the control that shows what entanglement has to add."

## Q3. Circuit choices

**Agree on L = 3, ZZ reps = 2 and VQC depth 2. Disagree on leaving the rotations and column order unexamined.**

The random single-qubit rotations (seed 2026) and the feature order (which sets the ring neighbours) are arbitrary draws inside the headline model. If AUC moves by more than the CI half-width (±0.010 to ±0.013) when either changes, the headline depends on chance rather than design. A judge asking "would a different random draw change your result?" deserves an answer from data.

Proposal, pre-registered before it runs:

- 2 alternative rotation seeds and 1 random column permutation, on one fold seed (5 folds).
- At 12.4 s per fold, that's about 3 to 5 minutes.
- The headline stays on seed 2026 and the original order whatever happens. All results are reported.

Done this way it's a sensitivity analysis. Picking the best of them afterwards would be tuning. If time is short, do the rotations first: they're the less defensible choice, since column order at least has a stated rationale from the Step 2 audit.

## Q4. VQC bias initialisation

**Agree it's fair, with two corrections.**

- **"AUC ignores a constant shift" is true only at the start.** The initial bias changes the gradient path, so the trained model differs. The fair argument is a different one: every classical model also fits an intercept (logistic regression's intercept, the SVM's b), so starting the VQC's classical bias at the class prior gives it the same thing. With only 5 epochs, it lets the few updates go to discrimination rather than to learning the base rate. Say that in the disclosure.
- **Compute the prior on the training fold only,** not the full sample. It's a tiny leak, but the leakage test should cover it.

## Q5. Heisenberg diagram

**Agree.** Two additions for the slide:

1. **Write the identity as one line:** exp(−iθ(XX+YY+ZZ)) = e^{iθ}(cos2θ·I − i·sin2θ·SWAP), with θ = (t/L)·xⱼ. The plain-language reading: each feature sets how much two neighbouring qubits swap their states.
2. **Show the whole pipeline as one row of boxes:** data → Heisenberg circuit → 30 numbers (X, Y, Z on each qubit) → RBF SVM. That one picture makes the honest statement without a sentence of hedging. The quantum circuit is a feature extractor, and the classifier is classical. It also sets up the product-twin and geometric-difference results as the answer to "does the circuit matter?".

Label the 4-qubit sketch as a ring with 4 bonds, so it matches the 10-qubit, 10-bond model.