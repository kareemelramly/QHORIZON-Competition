# Step 2 positions (answers to step_02_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md` (Pima, Qiskit, written before kit v3).
- **Outside reviewer:** `reviews/step_00_outside_review.md` and `reviews/step_01_outside_review.md`.

## Q1. Research question in one sentence
- **Prior report:** "does entanglement make a fidelity quantum kernel learn anything a classical kernel can't, and what explains the answer?" It is narrower and centred on entanglement.
- **Agent:** keep the kit's form, which covers both the kernel and the VQC and asks "under what conditions". That suits the Gold level ("what changes the results, and why").
  - **Spoken version for the stage:** "When does a quantum classifier match a classical one on gamma-ray data, when does it fall short, and why?"
  - **What the prior report adds:** its entanglement focus survives as H2.

## Q2. Bold enough?
- **Outside reviewer (Step 1):** warned that choosing on a seen gap makes the predictions circular. It asked for a pre-registered primary comparison and a winner's-curse prediction; both are in.
- **Agent, honest assessment:**
  - **Too safe:**
    - H1(a): Phase B already showed −0.005.
    - H2(b): Phase B showed −0.107.
    - H2(d): mathematically certain; it is a correctness check, not a finding.
    - H3(d): computable from the seen 0.0038 as about 2.6 × 10⁴ shots.
  - **Genuinely risky:**
    - H3(b): monotone growth across 5 widths. At 2 qubits ZZ might even beat RBF.
    - H3(c): ZZ within 0.02 at *every* width after tuning.
    - H4(a): the trained kernel does not help.
    - H1(b): VQC ≥ 0.02 below the kernel.
    - H2(c): ring ≈ linear.
    - H6.
    - P5 on disjoint rows.
  - **A risky prediction that is missing, which I'd add if the reviewer agrees:** "the tuned angle kernel is within 0.005 of RBF in E1". The outside reviewer's Step 1 argument (angle ≈ RBF with fixed width) predicts it. It is falsifiable and sharper than H2(a).

## Q3. Reviewer predictions
- **Prior report (adapted from its Pima hypotheses H1 to H4):**
  - The ZZ kernel does not beat the best classical model (≈ H1).
  - Removing entanglement makes no practical difference (≈ H2a).
  - Concentration appears at large scale and hurts AUC (≈ H3, framed by scale, not width).
  - Quantum Gram matrices are geometrically close to classical ones at the scales that perform well, measured by Huang's g_CQ and Bowles' d(G|G′). This has no counterpart here; it could become an E2 or E4 analysis if time allows.
- **Agent:** the reviewer fills this in themselves. The agent does not write the reviewer's predictions.

## Q4. MAGIC and the reframed rule (reviewer veto)
- **Outside reviewer (Step 1):** "drop the rule and report the null result" if nothing passes after tuning. MAGIC was its first choice for technical reasons.
- **Agent:** recommends (a), accept MAGIC and the reframe. Confidence: high.
  1. **It keeps the reviewer's intent.** A real, significant quantum-vs-classical difference is on the table, with a measured mechanism.
  2. **It is honest.** The original form fails everywhere, and that fact is reported, not hidden.
  3. **The cost of (c) buys nothing.** About 40 minutes, and SAheart and Phoneme show the same pattern, only weaker.
  - **The risk:** the headline then has two parts: "the textbook entangled kernel loses by 0.11; tuned, it matches classical; this is why". That suits the rubric's "where quantum works, where it struggles, and why".

## Q5. The equivalence margin
- **Prior report:** used ±0.02, picked after seeing Pima results. The outside reviewer criticised exactly this.
- **Outside reviewer (Step 0):** justify it independently or disclose how it was chosen.
- **Agent:** recommends (a), keep it with disclosure plus the smallest supported margin.
  - **Why not (b):** no data-independent argument for a specific AUC margin on simulated telescope data was found. The UCI notes point to low false-positive operating points rather than an AUC tolerance, so any number picked now would be just as arbitrary and less honest.
  - **What makes (a) acceptable:** reporting the smallest supported margin lets a judge apply their own threshold.
  - **Why not (c):** TOST is the only test that supports the word "equivalent" (outside reviewer, Step 0).
