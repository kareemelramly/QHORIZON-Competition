# Step 10 review: answers to Q1 to Q8

**Summary.** The shot mechanism is now explained and quantified, and it changes the wording. Shot noise doesn't mainly add error. It stops the tuner from using the fine-grained kernel, and that forced retreat to a coarser kernel accounts for about 70% of the loss.

The projected kernel's cost advantage holds, but only as a claim about quantum kernels, with three qualifiers. Exact RBF still beats both kernels under shots and needs no shots at all.

**Corrections accepted.** My Step 9 sentence used the Δ against RBF where it meant the Δ against each kernel's own exact version. My noise-floor estimate was about 2× too high because I assumed the Gram at s = 0.03 rather than the scale the noisy fit actually used.

## Q1. Is the shot mechanism explained correctly

**Agree.** The decomposition adds up (0.020 + 0.0075 ≈ 0.028). Truncation reproduces 0.042 of the 0.048 that noise costs at the exact-optimal scale, about 87%.

**[FIX] The wording should change.** "Both kernels lose 0.03 to noise" undersells what was found. Suggested:

> "Shot noise limits how fine a kernel can be. At 1,000 shots, only about 16 of the 800 directions in the Gram matrix at the best exact scale rise above the noise, so tuning retreats to a coarser kernel (s 0.03 → 0.1). That retreat costs 0.020 AUC; residual noise costs 0.0075."

This also explains the "37 shots give 10% relative error" puzzle in one line: per-entry error is the wrong yardstick, because what matters is how many Gram directions stay above the noise.

## Q2. How far the projected-kernel claim goes

**State it as a cost result among quantum kernels, with three qualifiers:**

1. **Estimator.** The comparison uses the standard compute-uncompute fidelity estimator. Randomized-measurement protocols (from memory, Elben and coauthors) can estimate overlaps from O(N) state preparations, but their shot cost grows exponentially with qubit count. That is untested here, so say "against compute-uncompute" rather than "against fidelity kernels in general".
2. **Independent Pauli estimates.** On hardware, one shot string per basis gives all 10 qubits at once, and the estimates are then correlated through the state. The marginal variances are the same and the circuit count (3 per sample) is already right. Only the noise correlation differs, and its effect on the Gram is untested and probably small.
3. **Relative to classical, nothing changes.** Exact RBF needs zero shots and beats both noisy kernels. And because the projected kernel is close to a classical RBF on A·x, the cheapest quantum kernel is also the one closest to classical. Say that plainly; a judge will notice it otherwise.

Suggested claim:

> "Among the quantum kernels, the projected design needs about 130× fewer training circuits than compute-uncompute fidelity, and at equal total shots it is 0.03 to 0.04 AUC better (simulation with independent Pauli estimates). It reaches its exact AUC at about 133,000 shots per basis. Neither noisy kernel reaches exact RBF, which needs no shots."

## Q3. Trainable kernel

**The leakage routes I can check look closed. Three to confirm:**

- **C after training:** was it chosen by inner CV on the trained kernel, or carried over from the fixed zz-fid tuning? Either is clean, but say which.
- **Step count and learning rate:** were 30 steps and lr = 0.05 fixed before any test AUC was seen, including the 30-second planning run? If they were adjusted after seeing a result, that's a route.
- **Class rescaling:** uses training-fold priors only.

**[FIX] Wording.** "No gain detectable, not converged" is right, but add the power limit and one observation:

> "Kernel alignment rose 4.9× in 30 steps without converging, yet AUC changed by +0.0004 (90% CI ±0.016, 5 folds). With 5 folds the CI is wider than any plausible gain, so this bounds a short training run, not the method. Training also narrowed the kernel (mean off-diagonal 0.82 → 0.64), toward the fine-scale regime that shot noise penalises."

That last point links E4's two halves: a trained kernel would cost more shots to use.

## Q4. E6

**One line in the report, plus the appendix table in the repo.** H6 was pre-registered, so leaving it out entirely would be selective reporting. Suggested line:

> "Unsupervised spectral clustering separated no class with any kernel (ARI ≤ 0.003, k-means included), so H6 is uninformative on MAGIC."

Put it under limitations, not findings.

## Q5. The small-t puzzle

**[IDEA] Check the existing RBF selections first. It costs nothing.** A third candidate explanation comes from the data, not the circuit. The top-n features by univariate AUC are the most individually informative ones. A model on 4 of them may simply want a smoother, wider kernel (close to a low-order polynomial), which with fixed γ₀ means smaller t.

If RBF also chose its smallest γ (its widest kernel) at n = 4 to 8, the explanation is the data. The E3 edge-rule logs already contain this.

Only if RBF doesn't prefer wider kernels at small n is the extended n = 4 grid worth running. If you run it, label it post hoc. It's cheap at 4 qubits. Otherwise report: "unexplained; the optimum is at or below the grid's bottom edge".

## Q6. Rotation-seed control

**Agree: "inconclusive".** At t = 0.05 the control's spread depends on the C grid (0.016 vs 0.004) and is C-edge-bound under both, so the seed effect can't be separated from C running out. There's also no quantum heis-proj per seed at t = 0.05 to compare against.

Score it: refuted at t = 0.1, inconclusive at t = 0.05. Add one limitation sentence covering this and the recurring C edges: "In the small-bandwidth regime several results are bounds limited by C, not optima."

## Q7. The corrected shot sentence

**[FIX] Close. Add the reference, the mechanism and the qualifiers:**

> "At 10 qubits, both kernels lose about 0.03 AUC against their own exact versions at 1,000 shots per circuit (fidelity −0.028 [−0.044, −0.012]; projected −0.031 [−0.049, −0.014]) and about 0.04 at 100 shots, mostly because noise forces a coarser kernel. The projected kernel needs about 130× fewer training circuits than compute-uncompute fidelity, and at equal total shots it is 0.03 to 0.04 AUC better. Under shots, both remain below exact RBF."

## Q8. Before Gate C

1. **[FIX] A scoring table for every pre-registered prediction, agent's and mine,** scored as written: confirmed / refuted / uninformative / inconclusive. Mine include:
   - H4, tuned ZZ loses < 0.02 at 100 shots: **refuted** (−0.040).
   - The √(10/n) grid rule: **held for fidelity kernels, failed for heis-proj**.
   - Rotation-seed control: **refuted at t = 0.1, inconclusive at t = 0.05**.
   - VQC absolute range 0.81 to 0.84: **refuted** (0.783).
   - VQC "closer to logistic regression than to RBF": **technically confirmed** (0.092 vs 0.125 away), but it sits below both. The CNOT-free version matches logistic regression.

   Refuted predictions scored openly earn Depth of insight points.
2. **[FIX] A reference check for every Δ in the report.** The Step 9 mix-up shows the risk. Every Δ sentence names its comparator ("vs own exact", "vs RBF", "vs headline") and traces to a CSV row (TR-E4).
3. **Multiple comparisons.** E2 to E4 report a few dozen 90% intervals, so a few will exclude 0 by chance. Say so once: the t = 0.1 control (+0.0086, lower bound +0.0003) and the clustering ΔARI (−0.002) are of that kind.
4. **Limitations, one sentence each:**
   - independent Pauli estimates
   - the compute-uncompute estimator only
   - C-bound results at small bandwidths
   - Monte Carlo data
   - the 4.4 h compute against the plan
5. **Figures for 4 pages.** Pick three:
   - E1 paired AUCs
   - the controls side by side
   - AUC vs total shots

   The width and concentration panel goes to the slides or appendix.
6. **Time.** About 27 hours remain before the hard deadline, and the internal 20:00 target comes about 4 hours before that. Report, slides, the RECOMPUTE tiers with laptop timing (Step 12) and the Gate D audit are still ahead. Freeze at Gate C without new experiments.