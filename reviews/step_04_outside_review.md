Step 4 review: answers to Q1 to Q5

Summary. The harness is sound, but two checks are weaker than they look. First, the shuffled-label tolerance (±0.1) is too loose to catch the most likely leak, tuning on test rows. Second, the "development set is just harder" explanation doesn't survive a look at the numbers: 0.878 sits about 5 standard deviations below the other four samples. Check that before the quantum runs, because the development set chose heis-proj and the quantile transform.

Q1. Leakage and shuffled labels

The leakage test convinces me for preprocessing. The shuffled-label test doesn't, at its current tolerance.

The tolerance is too loose. With about 130 gamma and 70 hadron rows per test fold, a single fold's AUC under shuffled labels has a standard error near 0.04, and the mean over 15 correlated folds is around 0.01 to 0.02. Now suppose hyperparameter selection leaked onto outer test rows. Picking the best of 25 configurations on noise inflates AUC by roughly 0.03 to 0.05, and that passes "within 0.1 of 0.5". Two changes:

Tighten the tolerance to a mean within ±0.03.
Run the shuffled test through the full nested tuning, not default settings. If it currently uses defaults, it can't see tuning leakage at all.

Untested paths:

Inner refit. TR-D1 requires the preprocessor to be refit inside every inner tuning fold, not fitted once on the outer training rows and reused. The second pattern leaks inner validation rows into the inner fit. Add a test that the pipeline sits inside the search object.
E3 feature selection and the E4 trainable kernel. Both fit something to data and need the same test.
One test that covers everything. Replace the outer test rows' features with random values and their labels with a random permutation, then rerun. The chosen hyperparameters and fitted model must be bit-identical. That catches leakage through preprocessing, tuning, feature selection and kernel training at once.
Median imputation does nothing here. MAGIC has no missing values, so the imputer never changes anything. That's harmless, but say so in the README so a judge doesn't ask what it was for.

Duplicates are covered by the sample-hygiene test.

Q2. Baseline numbers

Plausible overall, with one reporting fix.

The RBF lead over logistic regression (+0.033) fits MAGIC's known nonlinearity. RBF's ±0.0203 fold spread next to the earlier ±0.010 to ±0.013 CI on paired differences is also consistent, since pairing cancels most of the shared fold difficulty.

KNN's specificity of 0.392 is a threshold effect, not a ranking failure. Its AUC is 0.868 but its balanced accuracy is only 0.683. Majority voting on a 65/35 sample pushes predictions toward gamma. The same problem affects every threshold metric in TR-E1. Each model is tuned on AUC and then scored at its own default threshold, so sensitivity, specificity and F1 compare thresholds, not models.

Report threshold metrics at a matched FPR, or with a threshold chosen inside the training folds. This matters most for the Yu et al. false-positive claim, which is the comparison the TPR-at-matched-FPR metrics were added for.

Q3. One test, explained to a judge

The leakage test with its negative control. A script you can say in two sentences:

"Our scaler is fitted on training rows only, and a test checks that. To prove the test can catch a leak, we also built the starter notebook's wrong version, which fits on test rows, and the test fails on it. A test that has never failed proves nothing."

Follow-up you should expect: "What leak would that miss?" The answer is tuning on test rows, covered by nested search and, once added, the test-row perturbation test.

Q4. The grid-edge rule

Agree it's fair, but not because "it can only help".

The strong argument is that the trigger looks only at which hyperparameter was chosen in the inner folds, never at outer test AUC. So seeing the experiment folds didn't drive the decision.

"Can only help" isn't strictly true. A wider grid can't lower the inner selection score, but it can pick a more extreme value that does slightly worse on the outer folds. The +0.0005 change is noise either way.

Three conditions:

Cap the shifts. Allow one shift, or at most two, so the rule can't keep extending.
Apply it to every parameter. That includes heis-proj's t, γ and C, ZZ's scale s, and every C. Log edge hits per model per fold.
Timestamp it. Record the rule in DECISIONS.md before any quantum model runs on the experiment sample.
Q5. The sample gap

Disagree that "harder sample" is settled. The four non-development samples score 0.908, 0.899, 0.911 and 0.903: a mean of about 0.905 with a spread of about 0.005. The development sample's 0.878 is about 0.027 below that, roughly five spreads away. That's unlikely for random draws from the same pool, so look for something systematic first:

Same pipeline? Was 0.878 computed with today's loader, quantile pipeline and post-edge-rule grid? If not, the gap is a pipeline difference.
Same source? The screen loaded PMLB's copy. The experiment uses the checksum-verified UCI file. If PMLB preprocessed or reordered MAGIC, the development rows differ in more than their selection.
Truly random? Given the class-sorted file, confirm the development draw was random. A quick check is to compare its class ratio and per-feature distributions (KS tests) against the pool.

Why it matters: the development set chose heis-proj and the quantile transform. If it's an unusual subset, those choices were tuned to it. The headline survives either way, because only paired differences on the experiment rows count. But the report should say which explanation holds.

A consequence for PREDICTIONS.md. Any absolute AUC prediction is now hard to score, because absolute levels shifted between samples. That includes my own VQC range of 0.81 to 0.84, which was set against development-level numbers (logistic regression at 0.831 there, 0.875 here). Don't edit the file. Score it as written, and add a dated note in a separate file explaining the shift. The relative part of that prediction ("closer to logistic regression than to RBF") is the real test, and it survives.