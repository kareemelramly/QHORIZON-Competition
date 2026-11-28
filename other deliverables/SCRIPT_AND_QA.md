# Spoken script and Q&A (11-slide PowerPoint deck)

Speaker: Kareem Abdellatif. The same text is in each slide's speaker notes.

**Length:** 553 words, about 4.0 min at 140 words per minute; with 11 slide changes and pauses about 4:50 (limit 5:00). Rehearse aloud with a timer.

## Script

### Slide 1 (0:00–0:20), 43 words
I asked one question: on real data, does a quantum kernel learn anything a well-tuned classical model misses? The short answer is no: they tie, and this talk shows why. Remember three numbers: minus 0.004, two classical twins, and 133 times fewer circuits.

### Slide 2 (0:20–0:45), 53 words
The data is MAGIC: telescope images where we tell gamma rays from cosmic-ray background. Ten features, so ten qubits, nothing compressed. Of seven datasets I screened, the default quantum kernel trailed the best classical model by the widest margin, and the rows I test on never touched the rows I used to choose.

### Slide 3 (0:45–1:10), 46 words
First, two quantum basics. A qubit is a direction on this sphere: straight up reads 0, straight down reads 1, and in between the angle sets the odds. Angle encoding writes one feature into that angle, so each of our ten features gets its own qubit.

### Slide 4 (1:10–1:35), 65 words
Second, entanglement. A Hadamard and a CNOT turn two zeros into a state where both qubits always agree, yet neither has a state of its own: it cannot be split into two separate qubits. Feature maps use such two-qubit gates to mix features; in the ZZ map, this phase is the only step that combines two. Whether that mixing helps is one thing we test.

### Slide 5 (1:35–2:05), 55 words
Now the kernel. Run a circuit on one point, undo it for another, and measure. The chance of reading all zeros is their similarity, and a standard SVM learns from it. The fidelity kernel needs a circuit for every pair of points; the projected kernel measures thirty numbers per point, so it needs far fewer.

### Slide 6 (2:05–2:35), 60 words
Our headline model is a Heisenberg ring. Since XX plus YY plus ZZ equals two SWAP minus the identity, each data gate is a partial swap: a feature of zero leaves two neighbouring qubits alone, a larger one swaps them more. I chose it on separate development rows, as the best of five candidates, by a rule written in advance.

### Slide 7 (2:35–2:55), 46 words
Every model sees the same fifteen splits, tuning stays inside the training rows, and the quantum scale is tuned like the classical bandwidth. Equivalent means the whole interval sits within plus or minus 0.02. I wrote 74 predictions first; 21 were wrong, and I kept them.

### Slide 8 (2:55–3:25), 43 words
The tuned classical RBF scores 0.908 ROC-AUC; the ten-qubit quantum kernel 0.904. The difference, minus 0.004, sits well inside the equivalence band, and it is not better at low false-alarm rates either. The variational classifier is 0.125 behind RBF. So why a tie?

### Slide 9 (3:25–3:55), 48 words
Near any point, a quantum kernel behaves like a Gaussian whose shape the circuit sets. I read that shape once from the circuit and gave it to a classical kernel. These twins matched the quantum kernels within the noise. And entanglement bought nothing: zero entangling gates scored highest.

### Slide 10 (3:55–4:25), 45 words
Left untuned, the ZZ kernel loses 0.13 to 0.18 at every width, even at two qubits, so the cause is bandwidth, not width. Tuning removes the gap. Finite shots cost about 0.03 more. The one real gain: the projected kernel needs 133 times fewer circuits.

### Slide 11 (4:25–4:50), 49 words
So, honestly: on this data a ten-qubit quantum kernel ties a tuned classical kernel, because at the tuned scale it behaves like a Gaussian. Its weaknesses are scale and shots; its strength is cost among quantum kernels. One dataset, simulated, built with AI agents, every decision logged. Thank you.

## Likely judge questions (short, accurate answers)

1. **Is computing the kernel from statevectors cheating?** No. It is the exact infinite-shot value of the same ≤10-qubit circuit that hardware would run. E4 then adds finite shots: about −0.03 AUC at 1000 shots, measured against each kernel’s own exact version.
2. **Is the comparison fair?** Same 1000 rows, the same 15 outer folds for every model, all tuning inside training rows only, preprocessing fitted on training rows only, paired corrected CIs. Every grid edge hit triggered one recorded shift.
3. **Any leakage?** Preprocessing is fitted on training rows only (the starter notebook 09 fits its scaler on test data; we did not reuse it). Experiment rows are disjoint from the rows used to pick the dataset.
4. **Why MAGIC?** 10 features fit 10 qubits with no reduction, it had the largest pre-registered gap in screening (t = −5.31), and no missing values. Score 93 vs 81 (SAheart) and 70 (Phoneme).
5. **Why the Heisenberg encoding?** It was the best of five candidates on the development rows under a rule fixed in advance, and it follows Bowles et al. 2024, the main benchmark paper. All differences between candidates were within noise.
6. **Is the projected kernel just an RBF kernel?** Yes: an RBF on 30 quantum-measured features. The quantum part is the feature map. Our control shows that at t ≤ 0.05 an RBF on a fixed linear projection taken from the circuit matches it (−0.0007); Bowles et al. 2024 found the same resemblance.
7. **Why did quantum lose or tie?** At the tuned scale the quantum kernels are matched by classical Gaussians with a circuit-set metric. Entanglement and 10-qubit encodings changed AUC by ≤ 0.01 once the scale was tuned.
8. **Did quantum win anywhere?** Not in accuracy. Among quantum kernels the projected design needs about 133 times fewer training circuits than compute-uncompute fidelity, and is 0.03 to 0.04 AUC better at equal total shots. Exact RBF needs no shots.
9. **Why not more than 10 qubits, or 11 as in Bowles?** The competition caps us at 10. The ring coupling keeps all 10 features, so nothing is dropped.
10. **Would more qubits help?** Our width sweep (2 to 10) shows no trend in the tuned gap; at default scale the ZZ kernel concentrates further with width (mean off-diagonal 0.30 at 2 qubits, 0.0018 at 10), which needs more shots.
11. **Why not the starter Qiskit code, HHL or QBoost?** The starter notebooks use Qiskit 0.x and Aqua, whose imports fail on current Qiskit; porting adds nothing to a kernel study. HHL and QPE need deep, many-qubit circuits beyond 10 qubits; annealing methods are out of scope. We used the starter ideas (kernel framing, Born-rule shot model, gate counts, hybrid loop, similarity-graph clustering).
12. **How did you use AI?** A build agent (Claude) wrote the code, ran experiments and drafted documents under a written protocol; a second AI agent (Claude), not a human expert, reviewed every step. Every comment and decision is logged in reviews/ and REVIEWER_NOTES.md. I set the direction, supplied the papers, gave the dataset input, ran the laptop checks and approved the final wording.
13. **Why is the VQC so far behind?** One fixed setting (2 layers, 5 epochs) for budget reasons; the entangled circuit underfits, and removing entanglement improved it by +0.081 (one seed). It is descriptive, not a budget-matched comparison.
14. **How sure are you about the tie?** The 90% CI is [−0.015, +0.006]. Caveats: the quantum scale sat at its grid edge, and other random rotation draws moved AUC by −0.012 and +0.003. A re-partition with a new seed flipped none of 20 conclusions, but it reused the same rows.

## 30-second answers to rehearse (from the independent review)

**The classical twins.** "Near any point, a quantum kernel falls off like a Gaussian, and the circuit sets the shape of that Gaussian. For ZZ, the shape is the quantum Fisher metric; for the Heisenberg kernel at small scale, it is the Jacobian of the 30 measured Pauli values. I computed that shape once from the circuit and gave it to an ordinary RBF kernel. Fold by fold, the twins land within about 0.001 AUC of the quantum kernels: +0.0006 for ZZ, −0.0007 for Heisenberg at t = 0.05, both with intervals inside ±0.006. At the headline t = 0.1 the Heisenberg twin is actually better, +0.0086, so the twin explains the tie rather than losing to the quantum kernel."

**The corrected intervals.** "My 15 folds share training rows, so their scores are correlated, and an ordinary t-test would be overconfident. Nadeau and Bengio's correction inflates the variance by adding the test-to-train ratio, 200 over 800, to one over the number of folds. That widens the interval honestly. I call two models equivalent only if the whole corrected 90% interval sits inside ±0.02 AUC; the headline interval is −0.015 to +0.006."

**The grid edge.** "The headline quantum kernel picked the smallest scale on its grid in every fold, so its true optimum could lie lower. After the review I retuned it over a grid that goes further down in scale and further up in C, with the same inner cross-validation. It picked t between 0.02 and 0.05, scored 0.9086, and the difference from RBF became +0.0006, interval −0.011 to +0.012: still a tie. C then sat at its new top, and larger C was too slow to fit, so I report it as a bound, not an optimum."

**Why PennyLane.** "The starter notebooks use old Qiskit and Qiskit Aqua, whose imports fail on current versions. PennyLane gives exact statevector simulation and the same circuits, including finite shots, in a few lines, and it runs on the judging laptop. Every circuit stays at or below 10 qubits, and the projected kernel needs only 3N circuits, which makes the 15-fold protocol affordable."

**What the AI did versus what I did.** "An AI build agent, Claude, wrote all the code, ran the experiments and drafted the documents, following a written step-by-step protocol. A second AI agent reviewed every step; it was not a human expert. I am the only person on the team. I set the headline comparison, supplied the papers the headline model and the false-positive test come from, approved the protocol and every gate, relayed the reviews, ran the checks on the judging laptop, and I approve the final wording. All decisions and reviewer comments are logged, with the evidence for each."

## Plain-language line (must say correctly)

XX + YY + ZZ = 2·SWAP − I, so each data gate is, up to a global phase, cos(2θ)·I − i·sin(2θ)·SWAP with θ = (t/L)·xⱼ: each feature sets how much two neighbouring qubits swap their states (identity verified numerically, Step 2).

## Derivations to do from scratch, without notes

- **A fidelity kernel is positive semidefinite:** Σᵢⱼ cᵢ* cⱼ ⟨φᵢ|φⱼ⟩ = ‖Σⱼ cⱼ φⱼ‖² ≥ 0 for the state Gram matrix; the fidelity kernel is its elementwise product with its conjugate, which is PSD by the Schur product theorem.
- **Angle-encoding kernel in closed form:** with RY(xᵢ) on |0⟩, ⟨ψ(x)|ψ(x′)⟩ = Πᵢ cos((xᵢ − x′ᵢ)/2), so K = Πᵢ cos²((xᵢ − x′ᵢ)/2). A product of one-dimensional cosines: computable classically in O(n), so no quantum advantage is possible.
- **Compute-uncompute vs swap test:** compute-uncompute runs U(x′)†U(x) on n qubits and estimates P(0…0) = K; the swap test needs 2n + 1 qubits (two registers and an ancilla) and gives P(0) = (1 + K)/2.
- **What concentration looks like:** off-diagonal Gram entries all near 0 (near-identity Gram) or all near 1 (near-constant), so the SVM sees almost no structure; shot noise K(1 − K)/shots then swamps the small differences.
- **Why the comparison is fair:** same rows and folds, tuning only on training rows, both sides get a tuned bandwidth, paired corrected intervals, predictions written before results.

## Question drill

Sole team member: Kareem answers all 14 aloud before Nov 30 and marks any he cannot answer in the Step 14 review.
