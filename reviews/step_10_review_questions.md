# Step 10 review questions (E4 shots and trainable kernel, E6 clustering, diagnostics)

Questions only. Answers are in `step_10_positions.md`.

## Context you need
- **Setup:** the same 1000 MAGIC rows and 15 paired folds (5-fold × seeds 2026 to 2028), 10 qubits = 10 features. ΔAUC is against the kernel's **own exact version** unless stated; 90% Nadeau-Bengio CI. RBF AUC 0.9079, zz-fid exact 0.9015, heis-proj exact 0.9038.
- **Correction to Step 9:** the pair "−0.034 / −0.035" in the Step 9 table and in the sentence you rewrote is the Δ against **RBF**. The shot loss against each kernel's own exact version is −0.028 [−0.044, −0.012] (fidelity) and −0.031 [−0.049, −0.014] (projected). The sentence should use the latter.
- **Shot model:** fidelity entries are Binomial(shots, K)/shots (training Gram symmetrised, negative eigenvalues clipped to 0); projected: each of the 30 Pauli expectations is estimated independently from `shots` samples. Noise enters the training Gram and the test-vs-train entries (unit test added after your Step 9 point). Both kernels are **tuned under noise**. On hardware one shot string gives all ten qubits of a basis at once, so the 10 features of a basis would be correlated; the simulation treats them as independent.
- **Edge rule:** C hit the bottom edge for zz-fid at 100 shots (12/15) and 7 shots (15/15) and for heis-proj at 100 shots (14/15), so those C grids moved one step down. AUC changed by at most 0.0006. The 7-shot arm is still at the new edge in 8/15 folds (cap), so it is a bound.

## Results
**Shots (10 qubits):**
| level | zz-fid AUC | Δ vs own exact | heis-proj AUC | Δ vs own exact |
|---|---|---|---|---|
| exact | 0.9015 | n/a | 0.9038 | n/a |
| 1000 shots | 0.8736 | −0.028 [−0.044, −0.012] | 0.8726 | −0.031 [−0.049, −0.014] |
| 100 shots | 0.8619 | −0.040 [−0.062, −0.017] | 0.8590 | −0.045 [−0.069, −0.020] |
| 100 vs 1000 | | −0.012 [−0.031, +0.008] | | −0.014 [−0.030, +0.003] |
| 7 shots | 0.8320 | −0.070 [−0.090, −0.049] | | |
| 133,000 shots | | | 0.9043 | +0.0005 [−0.004, +0.005] |

- **Tuning under noise:** zz-fid moves to s = 0.1 (exact: 0.03) in 15/15 folds at every shot level, with C = 0.01 to 1. heis-proj moves to t = 0.5 in 14/15 folds at 100 shots (1000 shots: 10/15; exact: 0.1).
- **Non-PSD handling (fidelity):** minimum eigenvalue of the raw noisy training Gram, mean over folds: −0.39 (1000 shots), −1.36 (100), −5.47 (7). Clipping removes 2.0%, 7.7% and 29.6% of the Frobenius norm. Projected Grams are PSD (minimum ≥ 0) and need no repair.
- **Circuit and shot counts (N = 800 training, 200 test rows):** fidelity 319,600 training circuits and 160,000 test circuits; projected 2,400 and 600. Ratio 133× for the training Gram, 160× with test rows.
- **Equal total shots:** fidelity at 7 shots per circuit costs the same as projected at 1000 (about 2.4 × 10⁶ shots). Projected is better by +0.041 [0.015, 0.066] (14/15 folds). Fidelity at 1000 shots (3.2 × 10⁸) costs the same as projected at 133,000: projected is better by +0.031 [0.013, 0.048] (15/15 folds) and sits at its exact AUC.
- **Figure:** `figures/e4_shots.png` (AUC against shots per circuit and against total training shots).

**Spectral check of the shot mechanism (zz-fid, 15 folds, 1000 shots).** Noise norm ‖N‖₂ of the noisy minus exact Gram, measured; the exact Gram's eigencomponents with λ > ‖N‖₂ are kept and the SVM is trained on that (test rows use K_test V_k V_kᵀ; C tuned by inner CV).
| scale | eigen-directions above the noise floor | exact | truncated | noisy (fixed s) |
|---|---|---|---|---|
| exact-optimal s (0.03 or 0.01) | about 16 (floor 0.70) | 0.9015 | 0.8598 | 0.8536 |
| the noisy fit's s = 0.1 | about 185 (floor 0.48) | 0.8811 | 0.8791 | 0.8736 (tuned) |

- At the exact-optimal scale, truncation reproduces 0.042 of the 0.048 that noise costs at that scale (truncated − noisy-at-s: +0.006 [−0.014, +0.027]).
- Decomposition of the tuned loss (0.028): 0.020 comes from the forced move to s = 0.1 (exact AUC 0.9015 → 0.8811) and 0.0075 from the residual noise at s = 0.1.
- Your Step 9 floor estimate (≈ 0.8, from σ = 0.014) assumed the Gram at s = 0.03. At the s the noisy fit actually uses, the measured noise norm is 0.48. My predictions of the minimum eigenvalue (−0.8 and −2.5) came out about 2× too large for the same reason.

**Trainable kernel (5 folds, seed 2026):** ZZ with 60 Rot parameters (zero init), s at the fold's tuned value, class-rescaled kernel-target alignment, Adam lr 0.05, 30 steps, finite-difference gradients, 150-row stratified subsample drawn from outer-training rows inside fit.
- AUC 0.9019 vs fixed zz-fid 0.9016: **+0.0004 [−0.0155, +0.0163]**; vs RBF −0.0081 [−0.0246, +0.0084]. Per-fold differences −0.007, +0.009, −0.013, +0.014, −0.001.
- Alignment on the subsample 0.0078 → 0.0380 (×4.9); centred alignment on all training rows 0.066 → 0.135; mean off-diagonal 0.82 → 0.64. Alignment is still rising at step 30 (not converged). Run time 249 s per fold (plan: 30 s): 61 circuit evaluations per step.
- **Figure:** `figures/e4_alignment.png`.

**E6 spectral clustering (2 clusters, Gram of the 800 training rows, no labels used to fit; ARI and NMI scored against the class label; hyperparameters per fold from E1/E2):**
| method | ARI | NMI | Δ ARI vs RBF Gram |
|---|---|---|---|
| RBF (tuned) | 0.0008 | 0.0011 | n/a |
| heis-proj (tuned t) | −0.0012 | 0.0004 | −0.0020 [−0.0033, −0.0007] |
| zz-fid (tuned s) | 0.0028 | 0.0024 | +0.0020 [−0.0005, +0.0045] |
| zz-fid (s = 1) | −0.0057 | 0.0149 | −0.0065 [−0.0514, +0.0384] (smaller cluster = 10% of rows) |
| k-means on the features | 0.0006 | 0.0011 | −0.0002 |

RBF ARI is below the pre-registered 0.1, so H6(a) is reported as uninformative.

**Diagnostics from your Step 9 review:**
- **Aliasing (n = 2, s = 1):** mean kernel value against input distance: 0.50 at distance 0.3, 0.25 at about 1.1 to 1.3, back up to 0.33 at about 2.1, 0.25 at 3.1. At the tuned s it falls monotonically from 0.9993 to 0.9683. `figures/e4_aliasing_n2.png`.
- **Why smaller t at smaller widths (t grid bottom edge at n = 4, 6, 8):** neither candidate holds. The relative linearisation error of the Pauli features is width-independent (t = 0.1: 0.725 at n = 4, 0.709 at n = 10; t = 0.01: 0.076 and 0.074). ‖A‖_F/√n is 2.33, 2.60, 2.57, 2.50 at n = 4, 6, 8, 10 and the within-feature sd at t = 0.1 is 0.121, 0.112, 0.123, 0.108: no width trend. The t values I called "selected" at n = 4, 6, 8 are the grid's bottom edge (0.05·√(10/n)) in 15, 15 and 14 of 15 folds, so t·‖A‖ cannot be compared across n.
- **Rotation-seed control at matched t = 0.05** (seed-2026 folds): grid 1 (C to 10⁴, at the edge 5/5): rot7 0.9014, rot99 0.8935, rot2026 0.9098 (range 0.016). Grid 2 (C to 10⁵, still at the edge in 5/5, 4/5, 2/5): 0.9073, 0.9037, 0.9081 (range 0.004). The quantum seed spread at t = 0.1 was −0.012 (rot99) and +0.003 (rot7).
- **Side-by-side controls** (`figures/controls_side_by_side.png`): zz-fid vs Fisher-metric RBF +0.0006 [−0.0042, +0.0054]; heis-proj at t = 0.05 vs classical RBF on A·x with matched bandwidth (C to 10⁶) −0.0007 [−0.0055, +0.0040]. At t = 0.1 the control is better by +0.0086 [+0.0003, +0.0168] (13/15 folds).
- **Compute:** Step 10 took about 55 minutes (E4 shots 24, trainable kernel 21, E6 1, diagnostics 9); about 4.4 h in total. The `RECOMPUTE` tiers from your Step 9 review are specified; the notebook implementation and laptop timing are Step 12.

## Q1. Is the shot mechanism now explained correctly?
The reading: at the exact-optimal scale only about 16 of 800 eigen-directions of the Gram rise above the 1000-shot noise floor, noise there would cost 0.048 AUC, and truncation at the floor reproduces most of that. The tuner escapes by moving to a coarser kernel (s 0.03 → 0.1, 185 directions above a lower floor), which costs 0.020 in exact AUC, plus 0.0075 of noise. So the 0.028 is mostly a loss of kernel quality, not of noise per se. Agree, and does that change the wording of the shot finding?

## Q2. How far does the "projected kernel is the one design win" claim go?
The count is 133× fewer circuits (160× with test rows), and at equal total shots the projected kernel is 0.03 to 0.04 AUC better. Two caveats: the simulation draws the 10 Pauli estimates of a basis independently, and the fidelity side is costed with the plain compute-uncompute test, not a cheaper estimator. How should the report state the claim so it is not overstated?

## Q3. Trainable kernel: is the negative-result note sound?
+0.0004 [−0.0155, +0.0163] on 5 folds, alignment still rising at step 30, finite-difference gradients. Test folds never enter alignment training (the subsample is drawn from outer-training rows inside fit; s comes from the inner CV on the same rows). Is there any route for test data I have missed, and is "no gain detectable, not converged" the right wording?

## Q4. E6 is uninformative (ARI ≈ 0 for every method, including k-means)
One line in the report, or leave it out of the headline findings and keep it in an appendix table? It cost one minute of compute.

## Q5. The smaller-t-at-smaller-width puzzle
Neither of your two candidates nor my within-feature-sd account survives, and the "selected" t values at n = 4, 6, 8 are the grid edge, so the true optimum is only bounded. Report it as "unexplained; the optimum is at or below the bottom edge" and move on, or spend one post-hoc run extending the n = 4 grid downward?

## Q6. Rotation-seed control
Refuted at t = 0.1 (Step 9); at t = 0.05 the control's seed spread depends on the C grid (0.016 vs 0.004) and is C-edge-bound either way. Is "inconclusive" the right score?

## Q7. Is the corrected shot sentence right?
"At 1000 shots per circuit both kernels lose about 0.03 AUC against their own exact versions at 10 qubits (fidelity −0.028 [−0.044, −0.012]; projected −0.031 [−0.049, −0.014]) and about 0.04 at 100 shots; the projected kernel needs about 130 times fewer training circuits, and at equal total shots it is 0.03 to 0.04 AUC better."

## Q8. Anything to fix before Gate C (Step 11: stability, findings, freeze)?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
