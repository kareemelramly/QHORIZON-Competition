# Step 2, round 2 positions (answers to step_02_round2_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** `reviews/step_00/01/02_outside_review.md`.
- **Papers:** Bowles et al. 2024 (arXiv:2403.07059); Yu et al. 2026 (arXiv:2607.01197).

## Q1. Headline quantum model
- **Agent:** heis-proj. Confidence: moderate.
  1. **The rule:** it was fixed before the run, and changing it after seeing results would be the cherry-picking the outside reviewer warned about.
  2. **Design argument (20-point line):**
     - **Encoding:** a physical Hamiltonian encoding, Trotterised Heisenberg dynamics.
     - **Cost:** the projected kernel needs one circuit per sample (O(N)) instead of one per pair (O(N²)).
     - **Shot-friendly:** it needs only single-qubit Pauli measurements.
  3. **Honesty:** the report must say it is an RBF kernel on quantum-measured features, and that its lead is within noise.
  - **Weakness:** it is less "obviously quantum" than zz-fid. zz-fid stays central in E2/E3, where the concentration story lives.
- **Bowles et al. 2024:** in higher dimensions only the projected kernel's Gram matrices resembled the SVC's. They ask whether the learning comes from the projected circuit or from the Gaussian kernel applied afterwards.
  - Our dev data partly disagree: angle-fid was closer to RBF than heis-proj on one fold. The resemblance question becomes an E2 analysis.
- **Prior report:** chose a separable vs ZZ comparison, so it had no projected kernel. Its "entanglement is the only difference" design survives in E2.

## Q2. VQC
- **Outside reviewer (Step 0):** "keep it. It is a MUST, and the Gold level asks for different circuits."
- **Prior report:** cut the VQC to save time.
- **Bowles et al. 2024:** the QNN family generally trailed kernel methods, and removing entanglement often did not hurt.
- **Agent:** recommends (b), keep it as a secondary model in E1 at fixed settings with no tuning.
  - **Satisfies:** TR-V1 and covers "training setup" in the design line.
  - **Respects:** your one-model-per-side headline.
  - **Cost:** about 25 minutes of compute (5 epochs × 15 folds × 12 s at 10 qubits; to be measured in Step 3).
  - **Why not (a):** dropping it saves more time but leaves a MUST unmet and the design line thinner.
  - **Fallback:** if time runs short, it is the next item cut.

## Q3. Gap rule
- **Outside reviewer (Step 2):** choose (a). The reframe compares tuned with untuned, which weakens the fair-comparison line (tiebreaker 1), and "default scale" is a convention of our preprocessing.
- **Agent:** agrees with (a). Confidence: high.
  - The −0.107 result is the clearest piece of evidence in the project, and it belongs in the "why" (E2/E3), not the headline.
  - Stating that the rule failed is itself honest reporting, which the rubric rewards.

## Q4. Predictions
- **Agent:**
  - 90% CI inside ±0.02.
  - Dev gap does not grow.
  - TPR at FPR 0.05 within 0.03 of RBF.
- **Outside reviewer (Step 2, for ZZ):** ZZ within ±0.01 of RBF. That is a tighter claim than the agent's, and it now applies to the secondary ZZ comparison in E2.

## Q5. Mechanism story
- **Agent:** two parts are still overclaims until E2/E3 run.
  - **"Tuned quantum kernels behave like RBF":** shown for one fold's Gram geometry and for AUC. H2(f) (angle vs RBF Gram correlation > 0.98) tests it properly.
  - **"Entanglement unused":** rests on the zz-fixedpair diagnostic on the dev set only. E2 should repeat it on the experiment pool.
  - **Missing:** whether the projected kernel concentrates more slowly with width than the fidelity kernel. Projected kernels are often proposed to delay concentration. E3 now compares both.
- **Outside reviewer (Step 2):** proposed that tuning "switches off" the quantum part. The data support the narrower version: the s² term is negligible, and the data-dependent entangling term is present but unused.
