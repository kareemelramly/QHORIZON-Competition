# Step 7 positions (answers to step_07_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md` (Pima, Qiskit; all models within about 0.01 AUC, ZZ edge-limited at the smallest scale).
- **Outside reviewer:** `reviews/step_00` to `step_06_outside_review.md`. No outside review of Step 7 has arrived yet; the entries below are what the reviewer said earlier on the same topics.

## Q1. Any model favoured?
- **Agent:** not by design, but the history is asymmetric and has to be disclosed.
  - The edge rule and its trigger are the same for every model and were written before heis-proj ran on these rows.
  - It fired for RBF in Step 4 (improved RBF by 0.0005 AUC) and for heis-proj in Step 7 (improved it by 0.0233 AUC). Both shifts followed outer-fold AUCs that had been seen, though the trigger itself looked at inner selections only.
  - The remaining edge hits are below trigger: KNN k = 49 in 2/15, RBF C = 1000 in 2/15. No change.
- **Outside reviewer (Step 4):** asked for the edge rule as a fairness issue; accepted that only inner selection triggers it.

## Q2. Headline grid
- **Agent:** the final grid is the headline, with the grid-1 row printed next to it. The first grid was simply too narrow at the bottom (8/15 at the edge), and reporting grid 1 as the result would measure a mis-specified search range. But the report says plainly that the verdict was "significantly worse" before the rule fired.
- **Outside reviewer (Step 2):** "a tuned quantum model against a tuned classical model, with the grids logged". That requires the final grid.

## Q3. t at its edge
- **Agent:** keep the cap; no re-tuning of the headline. A fourth shift would turn the rule into a search that stops when the quantum model catches up.
  - **What the edge says:** the best t is at or below 0.1. The final model is the quantum kernel closest to its classical limit; that is a finding about this dataset, not a tuned optimum.
  - **Diagnostic (Step 8, labelled sensitivity):** t ∈ {0.03, 0.05} on seed 2026 (5 folds). If AUC keeps rising towards RBF's, say so; if it plateaus, the edge is not binding.
  - **Mechanism (unverified):** at small t each data gate is close to the identity, so the Pauli features move almost linearly with x and the kernel behaves like a Gaussian kernel on them. The geometric difference (213 → 4) is consistent with this, but nothing here proves it.
- **Prior report:** its ZZ kernel was also edge-limited at the smallest scale; the same pattern with a different dataset.

## Q4. Classical ceiling
- **Agent:** separated. The head-to-head is one pair; LogReg, KNN and the VQC are labelled reference rows in the table and figures. RBF beats LogReg by 0.033 and heis-proj beats it by 0.029, both with CIs excluding 0, so the problem has nonlinear structure that both kernels capture, and neither kernel gains over the other.
- **Outside reviewer (Step 2):** instructed one classical and one quantum model in the head-to-head.

## Q5. Wording
- **Agent:** agree with the sentence, with the t-edge clause added. It must not say "equivalent" without the grid caveat, nor "no quantum advantage" (equivalence at N = 1000, one dataset, 10 qubits).
- **Outside reviewer (Step 2):** TOST post-hoc origin must be disclosed; the CI is primary.

## Q6. Geometric difference
- **Agent:** partly. g_gen ≪ √N says a classical kernel can match this quantum kernel's generalisation on any labels at the tuned λ; it does not say the two kernels are the same. It is one λ per fold (the largest with g_tra < 0.045), against the tuned RBF Gram. Report it as supporting the equivalence result, not as proof.

## Q7. VQC wording
- **Agent:** reference row, no significance claim in the main text (the paired test is in the appendix table), loss curves shown, and the budget mismatch stated beside every VQC number. Its training loss falls (0.630 → 0.545), so it is training; what it lacks is tuning and enough epochs. The report does not claim the VQC architecture is worse in general.
- **Outside reviewer (Step 3):** an untuned VQC against tuned classical models repeats the tuned-vs-untuned mistake; hence the label.
