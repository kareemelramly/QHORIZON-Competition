# Spoken script and Q&A (9-slide PowerPoint deck)

Speaker: Kareem Abdellatif. The same text is in each slide's speaker notes.

**Length:** 530 words, about 3.8 min at 140 words per minute; with slide changes and pauses about 4:30 (limit 5:00). Rehearse aloud with a timer.

## Script

### Slide 1 (0:00–0:25), 54 words

I asked one question: on real data, does a quantum kernel learn anything that a well-tuned classical model misses? The short answer is no. It ties, and the rest of this talk shows why. Three numbers to remember: a difference of minus 0.004, two classical twins, and one real gain, 133 times fewer circuits.

### Slide 2 (0:25–0:55), 57 words

The data is MAGIC: telescope images where we must tell gamma rays from cosmic-ray background. It has ten features, so ten qubits, with nothing compressed. Of seven public datasets I screened, it showed the largest quantum-versus-classical gap, so there was something to explain. And the rows I test on never touched the rows I used to choose.

### Slide 3 (0:55–1:35), 70 words

How does a quantum kernel work? Run a circuit on one data point, undo it for another, and measure. The chance of reading all zeros is how similar the two points are: the kernel. A standard SVM learns from those similarities. A fidelity kernel needs a circuit for every pair of points; a projected kernel measures thirty numbers per point and compares them classically, so it needs far fewer circuits.

### Slide 4 (1:35–2:15), 65 words

Our headline model is a Heisenberg ring. Because XX plus YY plus ZZ equals two SWAP minus the identity, each data gate is a partial swap: a feature of zero leaves two neighbouring qubits alone, a larger one swaps them more. I chose it before any experiment, as the best of five candidates on separate rows, and read it out with the cheaper projected kernel.

### Slide 5 (2:15–2:40), 63 words

To keep it fair, every model sees the same fifteen splits, all tuning stays inside the training rows, and the quantum input scale gets tuned just like the classical bandwidth. I call two models equivalent only if the whole confidence interval sits within plus or minus 0.02. And I wrote 74 predictions before the results; 21 turned out wrong, and I kept them.

### Slide 6 (2:40–3:15), 51 words

The key numbers. The tuned classical RBF scores 0.908 ROC-AUC; the ten-qubit quantum kernel 0.904. The difference, minus 0.004, sits well inside our equivalence band. It is not better at low false-alarm rates either. The variational classifier is 0.12 behind at the one setting I could afford. So why a tie?

### Slide 7 (3:15–3:50), 57 words

Why the tie? Near any point, a quantum kernel behaves like a Gaussian whose shape the circuit sets. I read that shape once from the circuit and gave it to an ordinary classical kernel. The classical twins matched the quantum kernels to within a thousandth. And entanglement bought nothing: the kernel with zero entangling gates scored highest.

### Slide 8 (3:50–4:25), 59 words

Where does quantum struggle? Left untuned, the ZZ kernel loses about 0.15 at every width, even at two qubits, so the cause is bandwidth, not circuit width. Tune the scale and the gap disappears. On hardware, finite measurement shots cost about 0.03 more. The one real gain: the projected kernel needs 133 times fewer circuits than the fidelity kernel.

### Slide 9 (4:25–4:50), 54 words

So, honestly: on this data a ten-qubit quantum kernel ties a tuned classical kernel, because at the tuned scale it behaves like a Gaussian. Its weaknesses are scale and shot noise; its strength is cost among quantum kernels. One dataset, simulated. I built it with AI agents, and every decision is logged. Thank you.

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
