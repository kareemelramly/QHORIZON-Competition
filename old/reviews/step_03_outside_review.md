Step 3, Gate A review: answers to Q1 to Q5

Summary. Pass Gate A once three things are fixed:

The VQC must not be cut. It is a MUST, so the cut-list slot should shrink it to one seed instead. Cutting a MUST is on the veto list from Step 0.
E2c and E3 are not one-factor designs as specified. Both change the number of features as well as the factor they are meant to vary.
One positive-class convention for every metric. The current mix will make sensitivity, specificity and F1 inconsistent.
Q1. Does every experiment vary exactly one factor

Mostly, with two exceptions and one wording issue.

E2c confounds encoding with feature count. At 4 qubits, angle, ZZ and Heisenberg each see 4 features (Heisenberg on a chain sees 3). Amplitude encoding on 4 qubits holds 16 amplitudes, so it can take all 10 features. If it does, encoding and information content change together. If it is limited to 4 features, it needs only 2 qubits, so width changes instead.

Fix: run angle, ZZ and Heisenberg fidelity kernels at 10 qubits, which is cheap (ZZ takes 4.5 s per fold), and reuse the E2a Heisenberg arm. Treat amplitude separately against its polynomial twin on the same features (TR-B3, TR-T8).

E3 changes information as well as width. Going from 10 features to 2 removes information, so a lower AUC at small width isn't concentration. Three things are needed:

Judge AUC against RBF on the same features at each width, as H3 already does. Use the concentration metrics, not AUC, for the width claim.
Fix the feature count per width across encodings. A Heisenberg chain carries n − 1 features on n qubits, while angle and ZZ carry n. A 2-qubit Heisenberg ring is degenerate (a double bond). Either define width by feature count or use the chain and give every encoding n − 1 features.
E3 crosses width × scale (default and tuned) × kernel type × shots. That's a factorial design, which is fine, but report it as interactions, not as "one factor".

Wording. E2d and E2e are one factor away from a ZZ reference, not from the headline heis-proj. Name the reference arm for each E2 sub-experiment in the plan, so a judge can see what each comparison isolates.

E2a has one built-in asymmetry: projected adds a classical γ that fidelity doesn't have. That is part of what "kernel type" means, so it's fine with configuration-count budgeting, but say so.

Q2. Anything included only to look impressive

E6 clustering: yes. It is the weakest link to a classification question. H6(a) may be empty if the RBF clustering's ARI is near 0, and H6(b) is predictable on a near-identity Gram matrix. Cut it early.

E4 trainable kernel: partly. With 5 folds, the smallest two-sided Wilcoxon p-value is 0.0625, so no result can be significant by construction. The earlier fake alignment value (from the class-sorted file) is also a warning about this experiment's fragility. It stays as a short negative-result note tied to Schuld's learn-the-kernel route, but it shouldn't be the most protected item.

Amplitude level: keep it as a test, drop it as an experiment. Its result against the polynomial twin is fixed by maths, so running it only confirms the code. Bowles et al. found amplitude-encoded models were the worst performers. One sentence on why (normalising discards each vector's length) gives the insight without an experiment row.

VQC reference: not decorative. It is required by TR-V1 and TR-V2.

Q3. Cut-list order

Disagree. The VQC can't be cut. The Technical Requirements define MUST as required for submission. Only SHOULD items may be cut under kit Section 8. The VQC is the largest single cost (11.8 s × 5 epochs × 15 folds ≈ 15 minutes), so shrink it instead: one seed, 5 folds, disclosed. It is a reference row never used in significance claims, so 15 folds aren't needed.

Proposed order:

Learning curve (cut)
Depolarizing noise (cut)
E6 clustering
E4 trainable kernel
VQC reduced to one seed (never removed)
Amplitude row (the TR-T8 test stays)
E3 on one seed
E4 shots, last, because the shot story is part of the concentration mechanism at the centre of the report
Q4. Is N = 1000 right

Agree, keep N = 1000. Doubling N narrows the CI by only about √2, from ±0.013 to about ±0.009. The current width already sits well inside the ±0.02 margin, so a larger N wouldn't change the headline conclusion. The 50-minute estimate against a 60-minute cap leaves no room either.

The "quadruples per doubling" premise doesn't hold for heis-proj. Its quantum part is one circuit per sample, so it scales linearly with N. Only the classical RBF and the SVM on top scale with N² or worse, so most of its 12.4 s would roughly double. Verify that with the micro-benchmark (TR-P2) before relying on either number.

The pool has about 15,900 unused rows. If time remains after results are frozen, an optional confirmation run of RBF vs heis-proj only at N = 2000 would be a cheap robustness line. It must be labelled as added after the freeze.

Q5. Common protocol risks

Positive-class convention: fix it. ROC-AUC doesn't care which class is positive, as long as the scores are flipped to match. TPR, FPR, sensitivity, specificity and F1 do care, and TR-E1 reports all of them. Use gamma = positive everywhere, as UCI recommends, and recode labels once at load time. Add a unit test: AUC computed with gamma positive and negated scores equals AUC with hadron positive. sklearn's roc_curve pos_label and the sign of decision_function are where this goes wrong in practice.

Quantile transform:

sklearn's default of 1,000 quantiles exceeds 800 training rows. Set n_quantiles ≤ n_train explicitly, or it will warn and silently reduce the count.
The −0.107 default-scale ZZ result was measured with min-max scaling. Under the quantile pipeline, "default scale" means something different, so E2f must re-measure it rather than carry the Phase B number into the report.

Noisy Gram matrices. Clipping applies only to fidelity kernels. For heis-proj, shot noise enters the 30 measured features, and an RBF on noisy features is always PSD. The two kernels therefore suffer noise in structurally different ways: fidelity in its entries, which breaks PSD, and projected in its features, which keeps PSD. That's an E4 finding worth one sentence.

Report whether you clip negative eigenvalues or shift the diagonal by |λmin|. Shifting acts as extra regularisation and changes the effective C.

Shot budget fairness in E4. Fidelity needs shots per pair (N(N−1)/2 circuits). Projected needs shots per sample, split across 3 measurement bases. "1000 shots" means very different total costs for the two. Report results both at equal shots per circuit and at equal total shots. Otherwise the shot comparison quietly favours one kernel.

Grid edges. With 25 configurations for heis-proj's three hyperparameters, the grid is coarse. Log whether the selected configuration lands on a grid edge in any fold. If it does often, the budget is being spent in the wrong range, which is a fair-comparison issue for whichever model it affects.

Class-sorted file. Good catch. Add a test that every subsample and batch has roughly a 65/35 class ratio. Also confirm that the development set and the Phase B subsamples were random draws. If any Phase B number came from a sorted slice, it should be re-verified before it appears in PREDICTIONS.md as "seen".