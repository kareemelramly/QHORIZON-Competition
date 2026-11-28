# Step 8 positions (answers to step_08_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md` (Pima, Qiskit).
- **Outside reviewer:** earlier reviews; no Step 8 review yet.
- **Literature:** Bowles et al. 2024 (arXiv:2403.07059), Sec. VI C.

## Q1. "Present but unused"
- **Agent:** yes, it holds on the experiment rows.
  - **The pair term:** zz-noquad gives the same Gram as zz-fid at the tuned s (corr 1.000), and the constant entangler (zz-fixedpair) changes the Gram (corr 0.96) without hurting AUC.
  - **Why:** at the tuned s = 0.03, the x-dependent part of the pair phase is tiny next to its constant 2π², and the single-qubit layers give a near-Gaussian kernel. Entanglement adds phases that the SVM never needs.
  - **Cost:** entanglement costs 72 two-qubit gates per circuit and buys nothing measurable.
- **Prior report:** found the same pattern on Pima.
- **Bowles et al.:** removing entanglement often did not hurt.

## Q2. "A classical RBF on a projection"
- **Agent:** agree with the proposed wording, limited to "the regime where it performs best".
  - **Why that limit:** it rests on two facts. First, the derivation (γ₀ stays constant while ‖Δφ‖² ∝ t²). Second, the control matches within 0.002 where neither arm is C-edge-bound.
  - **Where it fails:** at t = 0.1 and t = 0.01, so the report gives the numbers rather than the word "equivalent".
- **Bowles et al.:** in 10 dimensions only the projected quantum kernel's Gram resembled the SVC's Gaussian kernel. That fits.

## Q3. The t = 0.05 number
- **Agent:** keep the t = 0.1 headline; the cap was written before the results. Add the sentence, and show the t-sweep figure in the report. The direction is the same either way (equivalent to RBF), so the conclusion does not hinge on it.

## Q4. VQC entanglement
- **Agent:** descriptive only. The fair wording: "at these fixed settings, the entanglement-free VQC trained better". A trainability claim needs evidence, so the gradient norms of the two runs will be compared in Step 10 before any "why" is written.

## Q5. rot99
- **Agent:** report the range. "Arbitrary fixed draws inside the model move AUC by −0.012 to +0.003 (5 folds)." That is about the size of the E1 CI half-width, so it is worth one sentence. It does not change the E1 verdict.

## Q6. E3
- **Agent:** yes, C ≤ 10⁶ for the quantum arms at every width. RBF keeps its grid (its C edge was hit in 2/15 only). The difference in grids is disclosed. The edge rule still applies.
