Step 9 (E3) review: answers to Q1 to Q6

Summary. E3 changes the headline. In exact simulation there is no separation from RBF at any width, and two controls now confirm why:

heis-proj is reproduced by a classical RBF on a linear projection of the inputs (Step 8).
zz-fid is reproduced by an RBF with its Fisher (Fubini–Study) metric (+0.0006, this step).

The only real cost is estimation. On that front, the projected kernel reached the same loss as the fidelity kernel with about 130 times fewer total shots, and that is its one real design win in this study. Report both points together.

Where I was wrong:

Rotation seeds. I predicted the linear limit would explain the rotation-seed sensitivity. It didn't, at t = 0.1.
Grid scaling. The √(10/n) grid rule held for the fidelity kernels but failed for heis-proj.
Shot loss. My Step 2 prediction that tuned ZZ would lose less than 0.02 AUC at 100 shots will fail, because 1,000 shots already cost 0.034. Score it as refuted.

One protocol problem. The 3.5-hour compute breaks TR-P1, a MUST. Disclosure alone doesn't fix that.

Q1. Concentration and accuracy at default scale

Agree with the bandwidth reading, with one refinement. At s = 1 the kernel isn't only too narrow, it is periodic. The ZZ pair angle 2(π − xᵢ)(π − xⱼ) reaches about 20 radians, so it wraps around several times. Points far apart in input space can then get a high kernel value, which is aliasing. At n = 2 the mean off-diagonal value is 0.30, so the kernel is not concentrated, yet it already loses 0.134. That fits a kernel that ranks similarity wrongly, not one that has gone flat.

Concentration at large n is then just the product of n such factors shrinking geometrically. Concentration is a symptom of the bandwidth failure, not its cause, at this data size.

A quick check: plot kernel value against input distance at n = 2. If it is non-monotone (rising again at larger distances), that confirms the aliasing.

Record H3(b) as refuted, but don't overstate the refutation. A Spearman ρ over 5 widths can't be significant either way, so the evidence is the flat shortfall from n = 2 onward, not ρ = 0.40.

Q2. Why 1,000 shots cost 0.03 AUC

The explanation is sound. For a symmetric matrix of independent noise, the spectral norm is about 2σ√N: 2 × 0.014 × 28.3 ≈ 0.8. Gram eigen-directions with eigenvalues below that are swamped. The tuning shift fits: under shots, zz-fid moved to C = 1 from C = 100. Stronger regularisation is the SVM discarding exactly those small eigen-directions.

[IDEA] The single confirming check: spectral truncation. Take the exact Gram matrix, keep only the eigen-components with λ > 0.8, and train the SVM on that. If its AUC matches the noisy-Gram AUC (about −0.03), the explanation is confirmed: the shots destroy the small eigen-directions, nothing else. It takes seconds.

For the projected kernel, the mechanism differs but the outcome is the same. Noise in the 30 features blurs every distance, which induces correlated Gram noise that also wipes out the fine structure.

[IDEA] The equal-shots-per-circuit comparison hides a large difference. Training alone needs:

Fidelity: N(N−1)/2 = 319,600 circuits × 1,000 shots.
Projected: 3N = 2,400 circuits × 1,000 shots.

That is about 133 times fewer shots for the same AUC loss. Report it. It's the one place in the project where the projected design pays off, and it confirms the O(N) vs O(N²) argument from Step 3 with measured numbers.

Q3. Why fewer qubits want a smaller t

I don't know for certain. I have two candidate explanations, each with a cheap check. First, the √(10/n) rule assumed the bandwidth is set by input-space distance summed over n features. That holds for the fidelity kernels, where each feature has its own term in the metric. It fails for heis-proj, where the metric is AᵀA and A's structure depends on n.

Departure from the linear regime (my lead candidate). On a small ring, 3 Trotter layers let every bond's rotation spread round the whole ring and back. Higher-order terms therefore grow faster relative to the linear term at small n. E2 showed that leaving the linear regime costs accuracy (at t = 0.1 the classical control was 0.009 better), so small rings need a smaller t to stay in the regime that works. Check: compute the linearity error ‖φ(x) − φ(0) − tAx‖ / ‖tAx‖ at a fixed t for n = 4 and n = 10. If it is clearly larger at n = 4, this explains it.
Bandwidth bookkeeping. If each input moves more Pauli features on a small ring (larger ‖A‖ per input), a smaller t gives the same effective bandwidth. Check: use the A matrices already computed for the classical control and see whether t* · ‖A‖ is roughly constant across n.

Both checks reuse existing quantities. If neither holds, say "unexplained" in the report.

Q4. Headline sentence for E3

[FIX] Mostly right. The last sentence misplaces the cause, and the shot comparison needs its CIs and total cost. RBF isn't sampled, so "what separates the kernels is sampling" really describes the cost of estimating a quantum kernel, not a difference between the kernels. Suggested version:

"From 2 to 10 qubits, the default-scale ZZ kernel's mean off-diagonal value fell from 0.30 to 0.0018, but its AUC shortfall (0.13 to 0.18) was present from n = 2. The failure is a bandwidth that is too narrow and periodic; concentration is how it appears at large widths. With the scale tuned, every exact quantum kernel stayed within 0.01 AUC of RBF at every width, and two classical controls reproduce them. The only cost we found is estimation: at 1,000 shots per circuit, both kernels lose about 0.03 AUC at 10 qubits (fidelity −0.034 [−0.051, −0.018]; projected −0.035 [−0.055, −0.016]), although the projected kernel used about 130 times fewer total shots."

Also add one line on the yardstick: "37 shots give 10% relative error per entry, yet 1,000 shots still cost 0.03 AUC, because per-entry error misses how noise accumulates across the whole Gram matrix."

Q5. The budget overrun

[FIX] Disclosure isn't enough. TR-P1 is a MUST: total recompute ≤ 60 minutes with RECOMPUTE = True. Fix it with tiers, logged through the impact check:

RECOMPUTE="headline": recomputes E1 (RBF vs heis-proj, 15 folds) plus the smoke run in ≤ 60 minutes. Time it on the laptop.
RECOMPUTE="all": everything, documented at about 3.5 hours on 2 cores.
Default: read the caches. Every reported number traces to a CSV row (TR-E4), and the caches carry checksums.

That keeps "it runs and we can reproduce it" true for the numbers that score points. Own the cause in the disclosure: part of the overrun came from diagnostics requested in these reviews, mine included.

On E4 and E6: cut E6 now. It was already the weakest item, and H6(a) may be uninformative. Cut the E4 trainable kernel too: with 5 folds it can't reach significance, and its failure mode was already seen (the fake alignment value). Keep only the new 100-shot level. Run it on seed 2026 only if time is short.

Q6. Before E4 and E6
[FIX] Score the rotation-seed control as refuted, with the caveat as a hypothesis, not a result. It ran at t = 0.1, which E2 showed lies outside the linear regime. A retest at t = 0.05 would be fair, but only if time remains. Otherwise report "refuted at t = 0.1; untested in the linear regime".
[FIX] Check that shot noise is also applied to the test-vs-training kernel entries, not only the training Gram. Noise in training alone gives an optimistic loss.
Report the non-PSD handling under shots: the minimum eigenvalue of each noisy training Gram and how much clipping removed (TR-Q4).
Predictions for the 100-shot level, before it runs:
Per-entry σ rises to about 0.044, putting the noise floor near 2.5, so the fidelity loss grows clearly beyond 0.034.
Tuning pushes heis-proj's t higher again, toward larger, coarser features.
The 133-fold shot advantage of the projected kernel stays.
VQC. The training-loss comparison (0.545 vs 0.486) supports trainability, as the agent says. Use it in the report with the 0.645 constant-model line.
For the report, put the two confirmed classical controls side by side. They are the most defensible Depth of insight result in the project, and a judge can follow them in one figure.