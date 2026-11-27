# Step 8 review questions (E2: what drives the quantum kernels)

Questions only. Answers are in `step_08_positions.md`.

## Context you need
- **Setup:** the same 1000 MAGIC rows and 15 paired folds as E1. Every arm has 10 qubits on 10 features and 25 configurations tuned by inner CV. Each sub-experiment changes **one factor** against a named reference arm. ΔAUC is given with its 90% Nadeau-Bengio CI. E1 reference: RBF 0.9079, heis-proj 0.9038.
- **Edge rule** (one shift per parameter) fired for angle-fid and prod-proj (s = 0.3 in 10/15 → grid {0.15 … 1.5}; afterwards s = 0.15 in 11/15, cap reached) and for zz-ring (C = 1000 in 8/15 → C up to 10⁴). heis-fid sat at t = 0.1 in 15/15, but the shared Heisenberg t grid had already been shifted once, so it got the same fixed-t sweep as heis-proj instead.

## Results: one factor at a time
| Sub-exp. | Arm vs reference | ΔAUC [90% CI] | Two-qubit gates (arm / ref) |
|---|---|---|---|
| E2a kernel type | heis-fid vs heis-proj | +0.0030 [−0.0030, +0.0091] | 180 / 90 (fidelity runs U·U†) |
| E2b encoding (projected) | zz-proj vs heis-proj | −0.0054 [−0.0195, +0.0086] | 36 / 90 |
| | prod-proj (no entanglement) vs heis-proj | +0.0036 [−0.0078, +0.0151] | 0 / 90 |
| E2c encoding (fidelity) | angle-fid vs zz-fid | +0.0022 [−0.0051, +0.0094] | 0 / 72 |
| | heis-fid vs zz-fid | +0.0054 [−0.0062, +0.0169] | 180 / 72 |
| E2d entanglement | zz-ring vs zz-fid | −0.0030 [−0.0096, +0.0037] | 80 / 72 |
| | z-only (no pair gates) vs zz-fid | +0.0080 [−0.0018, +0.0177], Wilcoxon p = 0.015 | 0 / 72 |
| E2e pair term | zz-noquad vs zz-fid | −0.0001 [−0.0020, +0.0018] (Gram corr 1.000) | 72 / 72 |
| | zz-fixedpair (constant entangler) vs zz-fid | +0.0060 [−0.0051, +0.0172] (Gram corr 0.96) | 72 / 72 |
| E2f input scale | zz-fid at s = 1 vs tuned | **−0.168 [−0.211, −0.124]**, mean off-diagonal kernel 0.0018 | 72 / 72 |
| | angle-fid at s = 1 vs tuned | −0.011 [−0.024, +0.001] | 0 / 0 |

- **Best quantum kernel:** z-only, with **no entangling gates**: 0.9094 (RBF 0.9079).
- **Geometric difference g against RBF** (median over folds, √N = 28): every tuned arm 2.0 to 5.2; zz at s = 1: 21,392; angle at s = 1: 3,494.
- **H2(f):** the tuned angle Gram correlates 0.999999 with an RBF Gram at matched γ = s²/4.
- **Amplitude test (TR-T8):** amplitude-fid (4 qubits) and its classical twin SVC(poly 2) agree to within 0.00011 AUC on every fold (0.8754 each).
- **E2g (seed 2026 folds, 5):** rotation seed 7 +0.0026, rotation seed 99 −0.0119 [−0.0227, −0.0010], column permutation −0.0034. The prediction was < 0.013; rot99 is just inside.
- **VQC entanglement (seed 2026, 5 folds, fixed settings):** removing all CNOTs **raised** AUC by +0.081 [+0.051, +0.111], 5/5 folds (0.872 vs about 0.79).

## Results: the small-t diagnostic (your Step 7 idea, plus a correction)
- **Your mechanism, corrected:** γ₀ does **not** cancel t². It is computed from the pooled variance of the 30 Pauli features, which is dominated by their fixed offsets (fold 0, t = 0.01: pooled variance 0.318, within-feature 0.00014). So at small t the kernel is exp(−γ₀·t²·‖A(x − x′)‖²): **an RBF on a fixed linear projection A·x, with t acting as the bandwidth.** I had marked your claim "checked"; that was wrong and is now reversed in the notes.
- **heis-proj at fixed t** (C tuned):
  | t | 0.1 | 0.05 | 0.03 | 0.01 |
  |---|---|---|---|---|
  | E1 C grid (≤ 10⁴) | 0.9038 | 0.9112 | 0.9049 | 0.8746 |
  | C ≤ 10⁶ | (0.9038) | 0.9112 | 0.9096 | 0.9054 |
  | Bandwidth-matched classical control, C ≤ 10⁶ | 0.9123 (E1 grid) | 0.9105 | 0.9112 | 0.8987 |
  | g vs RBF | 3.99 | 1.99 | 2.12 | 2.21 |
  The drop at t = 0.01 was C running out, not the kernel. Where neither arm is stuck at its C edge, the classical control matches heis-proj within 0.002 (t = 0.05, and t = 0.03 at C ≤ 10⁶). At t = 0.1 the control is slightly better (+0.0086).
- **The headline understates heis-proj a little:** fixed t = 0.05 gives 0.9112, ΔAUC vs RBF +0.0033 [−0.0078, +0.0144]. It is still equivalent to RBF. The E1 headline stays at t = 0.1 (the cap of one shift).
- **Figures:** `figures/e2_ablation.png`, `figures/e2_tsweep.png`; circuits in `figures/e2_circuits.txt`.

## Q1. Does "entanglement is present but unused" hold, and why?
No entangling choice moved AUC beyond the noise: ring, the pair term, a constant entangler, and removing all pair gates, which gave the best kernel. The agent's reason is that at the tuned (small) scales the pair phases 2(π − s·xᵢ)(π − s·xⱼ) are dominated by their constant part, and the kernel becomes a near-Gaussian on the inputs. Is that convincing, or is there a better explanation?

## Q2. Is "the Heisenberg kernel is a classical RBF on a random linear projection" stated too strongly?
It is shown at t ≤ 0.05 within 0.002 AUC where C is not edge-bound, but not at t = 0.01 with C ≤ 10⁶ (both arms at the 10⁶ edge, −0.0067) or at t = 0.1 (+0.0086, where the second-order terms matter). Proposed wording: "In the regime where it performs best, the 10-qubit Heisenberg projected kernel is numerically reproduced by a classical RBF kernel on a fixed 30 × 10 linear projection of the inputs, with t acting as the bandwidth." Agree?

## Q3. How should the headline handle the fixed-t = 0.05 number?
It is seen on the test folds and comes from a fixed t, not from tuning. The plan is to keep the t = 0.1 headline and add one sentence: "a fixed t = 0.05 gives 0.911 (+0.007), still equivalent to RBF; the cap understates heis-proj slightly." Agree, or should the report go further?

## Q4. VQC: entanglement hurt by 0.081 (5 folds, 1 setting). What do we say?
The agent's reading is that with 5 epochs and lr 0.01 the CNOT-free circuit is easier to train (it is a product of single-qubit rotations, with a smoother loss), not that entanglement is harmful in general. The VQC is untuned, so this is descriptive. Is a trainability explanation fair without gradient evidence? The gradient norms are logged and could be compared.

## Q5. The rot99 sensitivity (−0.0119, CI excluding 0)
One of two alternative fixed rotation seeds lowers heis-proj by about 0.012 on 5 folds. Should the report say "the headline depends on an arbitrary draw by up to ~0.01", or is 5 folds too few to say anything?

## Q6. Anything missing before E3 (the width sweep)?
E3 will reuse these arms at n < 10. Lesson from this step: C must be allowed above 10⁴ whenever t or s is small, or the arm gets stuck at its C edge. The agent plans C up to 10⁶ for every E3 quantum arm. Agree?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
