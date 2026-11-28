Version: 6
Changed in Step 10 (Step 9 review): shots reduced to the 100-shot level at n = 10 plus an equal-total arm, clip diagnostics, spectral-truncation check; trainable kernel and E6 kept (cut list not triggered); rot-seed retest at t = 0.05 (see EXPERIMENT_PLAN.md §2 E4)
Changed in Step 0: adds E6 quantum-kernel clustering (reviewer request); depolarizing check (part 3) cut to pay for it
Changed in Step 2: shot model for the projected kernel (per-sample Pauli estimates, O(N) circuits) next to the fidelity kernel's O(N²)
Changed in Step 3: trainable kernel on 5 folds (seed 2026) by budget; random 150-row subsample (the file is class-sorted)
Changed in Step 3: Gate A: trainable kernel framed as a negative-result note (no significance possible on 5 folds); shots at equal per-circuit and equal total budgets; clip not shift; projected noise stays PSD

### Goal
Test whether training the embedding improves on a fixed kernel (QHack 2021 winners: kernel-target alignment), and whether results hold under finite shots.
### Scope and deliverables
1. Trainable embedding kernel optimised by kernel-target alignment on training folds only: ZZ with a Rot layer per rep (zero init), 30 Adam steps on a random stratified 150-row subsample, 5 folds of seed 2026 (budget deviation, stated); compare to fixed ZZ kernel and RBF SVM on identical folds. Report alignment before/after; with 5 folds no significance claim is possible (minimum two-sided Wilcoxon p 0.0625), so report the corrected CI only, as a short negative-result note.
2. Shot-noise check: headline heis-proj (each of the 30 Pauli expectations per sample estimated from shots: binomial on (1+⟨P⟩)/2, O(N) circuits) and ZZ fidelity (binomial on P(0…0), O(N²) circuits), shots ∈ {100, 1000, exact}; report circuits × shots per Gram for both using the binomial model on the compute-uncompute P(0…0) (Section 6); accuracy vs shots figure; report the min eigenvalue of each noisy training Gram; repair fidelity Grams by clipping negative eigenvalues (stated), not by a diagonal shift; projected Grams stay PSD because noise enters the features; report results at equal shots per circuit and at equal total shots. Compare with the E3 shots-needed estimate.
3. CUT at Step 0 (pays for part 4). Was: optional depolarizing check (cut-list item 2): best fixed kernel at visibility v ∈ {1.0, 0.9, 0.7, 0.5} with the closed form v²K + (1−v²)/2ⁿ (starter notebook 03 mixing model). Report whether accuracy changes; if it does not, explain that the map is affine in K, so an SVM can absorb it into C and the bias, and say that this holds only for this global noise model, not for gate-level noise.
4. E6 unsupervised: quantum-kernel clustering (reviewer request, Step 0). SpectralClustering(affinity="precomputed", n_clusters = number of classes) on the fidelity Gram (angle and ZZ, best fixed configuration) vs the same on the RBF Gram and plain k-means on the same features; identical folds, clustering fit on training rows without labels; labels used only for scoring: adjusted Rand index and normalised mutual information, mean ± std, paired test vs the RBF Gram. Hyperparameters (s, γ) taken from the E1 inner-CV choice per fold, stated as such. Link to E3: report ARI against the off-diagonal kernel mean, since a concentrated Gram (off-diagonals near 0) leaves spectral clustering no structure. Starter notebook 10 (max-cut clustering) is the related course material; cite it.
- Credit the PennyLane kernel-alignment tutorial and arXiv:2105.02276.
### Acceptance criteria
- Test folds never touched in alignment training. Every shot or noise result states its simulation model.
### Review questions
1. Is there any route for test data into alignment training?
2. Is the shot-noise result interpreted correctly?
3. Is the depolarizing result's scope (global noise only) stated clearly enough?
