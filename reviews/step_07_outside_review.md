# Step 7 (E1) review: answers to Q1 to Q7

**Summary.** E1 is sound, and the final grid should be the headline. The edge-rule history also shows something worth more than the headline itself. As t shrinks, the Heisenberg circuit's measured features become linear in x, so heis-proj tends toward a classical RBF kernel on a fixed linear transformation of the inputs. That explains why t keeps running to its lower edge, why the geometric difference is small, and why the model ties RBF. A two-minute classical control can test it in Step 8.

There is one wording error in the Q5 sentence: a 5% false-positive rate is not a "5% contamination rate".

## The mechanism behind t running to its edge

Each data gate is e^{iθ}(cos2θ·I − i·sin2θ·SWAP), with θ = (t/L)·xⱼ. For small t, every gate is close to the identity plus a term linear in θ. The 30 measured features then become:

φ(x) ≈ φ(0) + t·A·x

A is a fixed 30 × 10 matrix set by the seed-2026 rotations. So:

‖φ(x) − φ(x′)‖² ≈ t²·‖A(x − x′)‖²

The projected kernel approaches exp(−γt²·‖A(x − x′)‖²). That is an RBF kernel with the metric AᵀA, which is fully classical.

The small-t limit is therefore not "less quantum but still quantum". It converges to a classical model the RBF family already contains. The data's own preferences fit this picture:

- In Step 4, the tuned RBF picked the widest kernel in its grid.
- Here, heis-proj picks small t and C at the top edge.

Both models are moving toward wide, nearly smooth kernels. How the γ₀ rule behaves decides one detail. If γ₀ adapts to the feature spread, it rescales the t² factor away. If γ₀ is fixed, the kernel widens as t falls, and the large C compensates. Either way the limit is a classical RBF.

## Q1. Is any model favoured

**Agree it's fair.** The trigger was written before any quantum model ran on these rows, and it looks only at inner-CV choices. Firing for heis-proj and not for RBF reflects where each model's optimum sits, not who wrote the rule.

**[FIX] Disclose total configurations explored, per model.** Each final selection chooses from 25, but the adaptive sequence explored 75 configurations for heis-proj (3 grids) against 50 for RBF (2 grids). Selection still never touched test rows, so the conclusion holds. A judge counting budgets should still find both numbers in the report.

KNN at k = 49 in 2 of 15 folds and RBF at C = 1000 in 2 of 15 are below the trigger. Report them in the edge-hit log and leave them alone. Shifting them now would be applying the rule after the fact.

## Q2. Which heis-proj row is the headline

**Agree with the final grid as headline, grid 1 printed beside it.** The edge rule is part of the pre-registered protocol, so its output is the result. Promoting grid 1 because it looks worse would be selecting a row by its outcome.

Tighten the wording by naming the direction of the flip:

> "With t restricted to ≥ 0.2, heis-proj trailed RBF significantly (ΔAUC −0.028). Extending the range down to t = 0.1, where the circuit is closest to a classical RBF, closed the gap to an equivalence. RBF's own grid shift moved it by only 0.0005."

That makes the honest headline explicit: **the quantum model matches RBF once it is tuned toward the regime where it behaves like RBF.** Its sensitivity to the tuning range is itself a finding. It needed more tuning care than the classical model to reach the same place.

## Q3. t still at its edge

**Agree: no re-tuning of the headline and no lifting the cap.** Lifting a pre-registered cap after seeing results would undo the protection the rule gives.

**[IDEA] Extend the Step 8 diagnostic in two ways (a few minutes):**

1. Add t = 0.01, and report the geometric difference g at every t.
2. Add the linearised classical control. Estimate A by finite differences of the 30 features at a small t, then run a classical RBF SVM with metric AᵀA on the same folds, giving it the same C grid.

My predictions, to record before it runs:

- heis-proj's AUC stays flat or rises slightly as t falls.
- g falls toward 1 to 3.
- The AᵀA control matches heis-proj within 0.005 AUC at t ≤ 0.05.

If all three hold, the report can show that the quantum circuit reduces to a random linear projection followed by an RBF in this regime. That answers the research question directly. If heis-proj's AUC keeps rising below t = 0.1, say the headline understates it.

## Q4. Is the classical ceiling separated

**Mostly. One fact needs stating, and the table needs a visual split.**

**[FIX] State that the ceiling and the head-to-head coincide here.** TR-B2's classical ceiling is an RBF on all original features. MAGIC needed no reduction, so that is the same tuned RBF as in the head-to-head. Say so in one line, or a judge will look for a ceiling row that doesn't exist.

In the table, add a "role" column (head-to-head / linear bound / nonparametric reference / fixed-settings reference) and a rule line under the pair. Keep the paired-lines figure for the pair only.

The heis-proj vs LogReg result (+0.029, 15 of 15 folds) is worth one sentence, labelled descriptive. Under the linearisation above, that gain over a linear model comes from the RBF stage, not from the circuit. That's why it isn't evidence for quantum features.

## Q5. Is the sentence honest about significance

**[FIX] Mostly honest, with one misused term and two missing qualifiers.**

- **"Contamination" is the wrong word.** FPR 0.05 means 5% of hadrons are accepted as gammas. Contamination in a selection usually means the share of the accepted sample that is hadrons, which here would be around 15%, judging from the default-threshold confusion matrices. Say "false-positive rate".
- **The TPR pair needs its spread.** Three seeds are too few for a test.
- **The equivalence margin needs its disclosure,** plus the smallest supported margin.

Suggested replacement:

> "On 15 paired folds (1,000 rows, 800 for training), the 10-qubit projected Heisenberg kernel and a tuned RBF kernel differ by ΔAUC = −0.004 (90% CI −0.015 to +0.006; Wilcoxon p = 0.17), which is not significant. Equivalence holds at ±0.02, a margin chosen after the pilot and disclosed; the data support any margin down to ±0.015. At a 5% false-positive rate, gamma acceptance is 0.482 vs 0.505, with per-seed differences from −0.057 to +0.017 over 3 seeds, too few to test. The quantum model's t was at the lower edge of its grid in every fold."

**[IDEA] The confusion matrices reproduce Yu et al.'s pattern in miniature.** At default thresholds, heis-proj has higher specificity (731/1041 = 0.702 vs 0.689) and slightly higher precision (0.855 vs 0.851). At matched FPR, RBF accepts more gammas. That's exactly how a "quantum model controls false positives better" claim can arise from where the threshold sits rather than from better ranking. One sentence and both numbers in the report turn the Yu prediction into a demonstrated point.

## Q6. Reading the geometric difference

**The reading is slightly too strong, though the direction is right.**

In Huang et al.'s criterion, g enters a worst-case bound on how much more data the classical model might need, as a factor of g². With g ≈ 4, that factor is about 16. So the correct reading is: no quantum advantage that grows with data size is possible over this RBF kernel, for any labelling. It does not say that RBF matches exactly.

Two refinements:

- **λ.** Report g at three values of the regularisation λ per fold, since g depends on it.
- **One RBF Gram is enough for the "no advantage" direction.** Adding more classical kernels could only lower g, so testing against a single classical kernel is enough to rule out advantage, not a weakness. Say that, because it's the obvious judge question.

**[IDEA] Use the grid-1 value as a teaching point.** On grid 1, g was about 213, far above √N ≈ 28, and that model did worse. A large geometric difference means the quantum kernel could win on some labelling, not on these labels. Being far from classical is not the same as being better. That's a sharp Depth of insight sentence, and it matches Huang et al.'s own warning that a large g is necessary but not sufficient.

## Q7. VQC row wording

**Agree, with three additions:**

- **Show learning against the right baseline.** Training loss ends at 0.545 against 0.645 for a model that always predicts the 65/35 split. It learned, ending about 15% below that baseline. Draw that baseline on the loss figure.
- **Separate the threshold issue from ranking.** A specificity of 0.29 at the default threshold is partly a threshold effect, like KNN's. But its TPR at FPR 0.05 (0.254, against 0.482 for heis-proj) doesn't depend on any threshold, so its ranking is weaker too. Say both.
- **Present the 0.121 gap as descriptive.** A CI next to a gap reads as a test. Either drop the interval or label it "descriptive, not budget-matched (1 setting vs 25, 5 epochs)". Add the cost: 46.5 s per fold against 13.1 s for heis-proj, which is 3.5 times the cost for a worse model. That matches Bowles et al., where the QNN family generally trailed the kernel methods.