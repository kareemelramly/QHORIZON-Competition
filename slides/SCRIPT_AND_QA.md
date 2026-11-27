# Spoken script and Q&A (final deck: 12 talk slides + 10 backup slides)

Deck: Claude Slides artifact (export to PowerPoint or PDF from Share › Export); a PDF copy is in the submission folder. Speaker: Kareem Abdellatif.

**Length:** 538 words, 3.8 min at 140 words per minute; with slide changes and pauses, about 4:30 (limit 5:00). The times in brackets are targets. Rehearse aloud with a timer.

**Thread:** slides 7 to 10 run as a short case file: the result is a tie, and three suspects (a classical twin, circuit width, entanglement and shots) are checked in turn. Slide 12 gives the verdict.

## Script

### Slide 1 (0:00–0:15): Do quantum kernels beat a tuned classical kernel? — 36 words

Quantum machine learning promises a lot. I asked one narrow, testable question: on real data, does a quantum kernel learn anything that a well-tuned classical model misses? First, three ideas you need, in under a minute.

### Slide 2 (0:15–0:40): A qubit is a direction, and a feature can set it — 45 words

A qubit is a direction on this sphere. Reading it gives zero with probability cos squared of half the angle. Angle encoding writes a data feature into that angle with one rotation. MAGIC has ten features, so ten qubits, one per feature. Nothing is compressed.

### Slide 3 (0:40–1:05): Two gates make entanglement — 53 words

Two gates make entanglement: a Hadamard, then a controlled-NOT. The result cannot be written as two separate qubits. The ZZ feature map uses exactly this trick: the RZ gate in the middle is the only place where two features meet. If quantum kernels have an edge, it should come from steps like this.

### Slide 4 (1:05–1:35): Circuit = feature map, overlap = kernel — 58 words

To use a circuit for learning, run it on one point, undo it for another, and measure. The chance of reading all zeros is their similarity: the kernel. A fidelity kernel needs one circuit per pair of points. A projected kernel measures thirty numbers per point and compares them classically. Either way, a standard SVM does the learning.

### Slide 5 (1:35–2:00): Each feature sets how much two neighbours swap — 48 words

Our headline model uses a Heisenberg ring. Because XX plus YY plus ZZ equals two SWAP minus the identity, each data gate is a partial swap: a feature of zero leaves two neighbours alone, a larger feature swaps them more. We read it out with the projected kernel.

### Slide 6 (2:00–2:25): MAGIC: 10 features on 10 qubits, none dropped — 47 words

The data is MAGIC: telescope images of gamma rays against cosmic-ray background, ten features for ten qubits. To keep it fair, every model sees the same fifteen splits, all tuning stays inside the training rows, and the quantum input scale gets tuned just like the RBF bandwidth.

### Slide 7 (2:25–2:55): The best quantum kernel ties a tuned RBF SVM — 43 words

The result: the ten-qubit kernel scores 0.904, the tuned RBF 0.908. The difference, minus 0.004, sits well inside our equivalence band. It is not better at low false-alarm rates either, and the variational classifier trails by 0.12. So why a tie? Three suspects.

### Slide 8 (2:55–3:30): Each quantum kernel has a classical twin — 49 words

Suspect one: maybe the quantum kernel is a classical kernel in disguise. Near any point it decays like a Gaussian shaped by the circuit. We measured that shape once, gave it to an ordinary RBF, and the twin matched the quantum kernel to within a thousandth on average. Guilty.

### Slide 9 (3:30–3:55): Bandwidth, not concentration, broke the default kernel — 49 words

Suspect two: circuit width. The textbook says wider circuits concentrate and fail. But at two qubits the default kernel is not concentrated, and it already loses 0.13. The real culprit is bandwidth: the phase wraps around. Tune the scale, and the gap disappears at every width. Width is cleared.

### Slide 10 (3:55–4:20): Entanglement bought nothing; shots cost accuracy — 46 words

Suspects three and four. Entanglement: the kernel with zero entangling gates scored highest, and in the variational classifier removing entanglement helped. Shots: real hardware estimates each entry from samples, which costs about 0.03. One genuine gain: the projected kernel needs 133 times fewer circuits than fidelity.

### Slide 11 (4:20–4:35): 74 predictions, each written before its result — 31 words

Can you trust this? I wrote 74 predictions before the results and kept the wrong ones: 21 were refuted. A re-split flipped none of 20 conclusions. The limits: one dataset, simulated.

### Slide 12 (4:35–4:50): Not on this data. Tuned quantum kernels tie a tuned RBF because, at that scale, they behave as Gaussian kernels. — 33 words

The verdict: not on this data. At the scale that tuning picks, quantum kernels behave like Gaussian kernels, so they tie. Bandwidth decided accuracy, not entanglement. Thank you; I'm happy to take questions.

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
