# Step 6, Gate B review: answers to Q1 and Q3

**Summary.** The table is believable. Two of the numbers back up earlier reasoning:

- The VQC's training loss starts almost exactly at the loss of a model that always predicts the 65/35 class split. Measured against that baseline, the VQC has barely learned anything yet.
- KNN's specificity at default settings (0.585) is higher than when tuned (0.392). That supports the Step 4 point that its low tuned specificity comes from the decision threshold, not from poor ranking.

One real gap: the smoke run covers only the E1 models, not the E2 code paths, which is where the depth of insight comes from.

## Q1. Is the table complete and believable

**The levels are believable. The table is complete for E1 only.**

**RBF at default settings (0.902) close to tuned (0.908) is expected.** sklearn's default γ is 1/(n_features · Var(X)). After the quantile transform the features are roughly uniform on [0, π], so the variance is about π²/12 ≈ 0.82, which gives γ ≈ 0.12. That is a sensible bandwidth for this data.

**heis-proj untuned at 0.858, below LogReg, is plausible.** Its bandwidth is set by t, and t = 1 is an arbitrary starting point. Bowles et al. found that smaller t improved this kernel, so tuning should move it up. The timing also adds up: about 1.9 s per feature computation, times the number of t values in the grid, plus the SVM fits, lands near the 12.4 s per tuned fold measured earlier.

**The VQC check worth doing.** A constant model that always predicts the 65/35 prior has a cross-entropy of −(0.65 ln 0.65 + 0.35 ln 0.35) ≈ 0.647 nats. The loss starts at 0.66, which is what the prior-bias initialisation should produce. It ends at 0.62, only about 0.03 below that constant model. Put 0.647 as a horizontal line on smoke_vqc_loss.png. It makes the VQC's real progress visible, and a judge can read it at a glance.

**Two gaps:**

- **The E2 models are missing.** zz-fid, angle-fid, Heisenberg-fidelity, the product twin, the amplitude kernel and the E2e pair-term variants each have their own code path. A bug in any of them would first surface after Gate B, when the time budget is tighter. Add one fold of each to the smoke notebook. At about 4.5 s per fold for ZZ, that costs under a minute.
- **The partial AUC needs a label.** Values from 0.53 to 0.74 can't be raw partial AUC up to FPR 0.1, which tops out at 0.1. They are presumably sklearn's standardised version (roc_auc_score with max_fpr), where 0.5 means chance, and the VQC's 0.532 fits that. Say so in the table header and in the report, or a judge will misread them.

**Two smaller points:**

- Add sensitivity next to specificity. Specificity alone can't show the trade-off at the default threshold.
- This run shows default-setting heis-proj results on the experiment rows before E1. That's harmless because nothing was tuned, but add it to the "seen" list in PREDICTIONS.md for completeness.

## Q3. Is one epoch enough to call the VQC "working"

**Agree for Gate B, which asks whether it runs and reproduces, on two conditions.** It isn't enough to trust the E1 row.

For Gate B:

- **TR-T11 must pass.** The loss has to fall on a toy separable dataset. That, not the MAGIC curve, is the evidence that training works.
- **Gradient norms must be clearly above zero** in the TR-V2 log. At 10 qubits, a near-zero gradient would mean a barren plateau, and 5 more epochs wouldn't fix it.

For E1: if 5 epochs still leave the loss near 0.647, the VQC row will report "untrained", not "a VQC on MAGIC". Before E1, run 5 epochs on one training fold (about 54 s). Fix the pass criterion in writing first, using training loss only, for example ending below 0.58, which is about 10% under the constant-model loss. If it falls short, adjust the learning rate or epoch count within the fixed-settings budget, and log the change. Because the criterion uses training loss and never test AUC, this is a settings fix, not tuning on results.

Also check that the readout fix from Step 0 is in place: a weighted sum of ⟨Zᵢ⟩, not ⟨Z₀⟩ alone. A specificity of 0.055 fits either a model that is mostly stuck at the prior or one that sees a single feature.