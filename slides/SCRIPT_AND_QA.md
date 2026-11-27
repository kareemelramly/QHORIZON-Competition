# Step 14: slides, spoken script and Q&A

Deck: Claude Slides artifact “Do quantum kernels beat a tuned classical kernel? (Q//Horizon 2026)” (link in chat; export to PowerPoint or PDF from Share › Export). Speaker on every slide: Kareem Abdellatif (sole team member). Script = the speaker notes, copied here.

**Length:** 579 words, 4.14 min at 140 words per minute (limit 4:45). Rehearse aloud with a timer; the times below are targets.

## Script

### (0:00–0:30) I Question and answer (59 words)

I asked one question: on a real problem, does a quantum kernel learn anything a well-tuned classical model does not? The answer is no, it ties, and the rest of this talk shows why. Three numbers: a difference of minus 0.004 AUC, two classical kernels that match the quantum ones, and one real design gain, 133 times fewer circuits.

### (0:30–1:05) T Why this dataset (71 words)

The data is MAGIC, a telescope that must tell gamma-ray showers from cosmic-ray background. It has ten features, which fit ten qubits exactly, so no compression is needed and I can sweep width from two to ten qubits. Out of seven screened datasets it showed the largest quantum-versus-classical gap, so there was something to explain. And the rows I test on never touched the rows I used to choose the dataset.

### (1:05–1:55) H How the quantum model works (112 words)

Here is the quantum model in plain terms. Each pair of neighbouring qubits on a ring gets a gate whose angle is one feature. Because XX plus YY plus ZZ equals two SWAP minus the identity, that gate is a partial swap: a feature of zero does nothing, a larger feature swaps the two qubits’ states more. After three layers I measure X, Y and Z on every qubit, which gives 30 numbers per data point, and put a Gaussian kernel and a standard SVM on top. That is the projected kernel. The other kind, a fidelity kernel, compares two quantum states directly and needs a circuit for every pair of points.

### (1:55–2:35) T Fair comparison (87 words)

To make the comparison fair, every model sees the same fifteen train–test splits, and all tuning happens inside the training rows, including the scaling. I report each difference with a corrected confidence interval that accounts for overlapping training sets, and I call two models equivalent only if the whole interval sits within plus or minus 0.02 AUC. I wrote 74 predictions, each before its result, and kept the wrong ones. And I built classical control kernels to test whether each quantum kernel is just a Gaussian in disguise.

### (2:35–3:20) T Key numbers, both models (86 words)

The key numbers. The tuned RBF scores 0.908 ROC-AUC. The ten-qubit Heisenberg kernel scores 0.904. The difference is minus 0.004, and its interval runs from minus 0.015 to plus 0.006, so the two are equivalent. It is not better where false alarms are rare either. The variational classifier is 0.12 behind at the one setting I could afford. Two caveats I report rather than hide: the quantum scale hit the edge of its grid, and changing the random rotations moved its score by up to 0.012.

### (3:20–4:10) W Why quantum did not win (93 words)

Why didn’t quantum win? Because at the scale tuning picks, each quantum kernel is matched by a classical Gaussian kernel. Two classical kernels, whose metric I read once from the circuit, match the quantum ones on average within a thousandth. Entanglement and encoding changed nothing once the scale was tuned. Quantum kernels did struggle twice: at their default scale, minus 0.17, and under finite measurement shots, about minus 0.03. The one real design gain is cost: the projected kernel needs 133 times fewer circuits than a fidelity kernel, but exact RBF needs none.

### (4:10–4:45) S Honest conclusion and credits (71 words)

So, honestly: on this data, a ten-qubit quantum kernel ties a tuned classical kernel, and the controls show why: at the tuned scale it is a Gaussian kernel. Its real weaknesses are scale and shot noise, and its one strength is cost among quantum kernels. This is one dataset, simulated. I built it with an AI agent and an AI reviewer, and every decision is logged in the repository. Thank you.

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
12. **How did you use AI?** A build agent (Claude) wrote the code, ran experiments and drafted documents under a written protocol; a second Claude conversation reviewed every step. Every comment and decision is logged in reviews/ and REVIEWER_NOTES.md. I set the direction, supplied the papers, gave the dataset input, ran the laptop checks and approved the final wording.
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
