# Step 9 review questions (E3: width, concentration and shots)

Questions only. Answers are in `step_09_positions.md`.

## Context you need
- **Setup:** the same 1000 MAGIC rows and 15 paired folds. Width n ∈ {2, 4, 6, 8, 10} qubits = n features. The features are the top n by univariate AUC, ranked on outer-training rows inside each fold (pre-registered). Every model at width n is compared with **RBF on the same n features**. n = 10 reuses the E1/E2 rows.
- **Grid rule (from your Step 8 review):** s and t grids × √(10/n), RBF γ × 10/n, 25 configurations each. The edge rule then fired for 9 arms. Biggest surprise: heis-proj wanted **smaller** t at small widths, the opposite of the √(10/n) rule. It is still at its bottom edge at n = 4, 6, 8 after one shift (cap).
- **Shots arms:** zz-fid and heis-proj tuned **under** 1000-shot noise (fidelity: per Gram entry; projected: per Pauli basis).

## Results
ΔAUC vs RBF on the same n features (90% CI):
| n | RBF AUC | zz-fid at s = 1 | zz-fid tuned | heis-proj tuned | zz-fid, 1000 shots | heis-proj, 1000 shots |
|---|---|---|---|---|---|---|
| 2 | 0.864 | −0.134 | −0.002 | n/a (degenerate) | −0.009 | n/a |
| 4 | 0.867 | −0.179 | +0.000 | −0.006 | −0.028 | −0.019 |
| 6 | 0.901 | −0.150 | −0.008 | −0.000 | −0.023 | −0.015 |
| 8 | 0.905 | −0.168 | −0.008 | +0.000 | −0.024 | −0.015 |
| 10 | 0.908 | −0.174 | −0.007 | −0.004 | **−0.034 [−0.051, −0.018]** | **−0.035 [−0.055, −0.016]** |

Concentration (seed 2026 fold 0, 800 training rows), mean off-diagonal kernel value:
| n | zz-fid s = 1 | zz-fid tuned s | heis-fid t = 1 | heis-proj t = 1 | heis-proj tuned t |
|---|---|---|---|---|---|
| 2 | 0.304 | 0.986 | | | |
| 4 | 0.084 | 0.776 | 0.193 | 0.338 | 0.934 |
| 6 | 0.023 | 0.749 | 0.064 | 0.291 | 0.964 |
| 8 | 0.0065 | 0.763 | 0.027 | 0.232 | 0.965 |
| 10 | 0.0018 | 0.732 | 0.017 | 0.272 | 0.900 |

- **Shots needed for 10% relative SE** (fidelity, (1 − K̄)/(0.01·K̄)): at s = 1, from 229 shots at n = 2 to 55,640 at n = 10. At the tuned s it is **37 at n = 10**, yet 1000 shots still cost 0.028 AUC against exact.
- **Under shots, tuning moved to wider kernels and stronger regularisation:**
  - heis-proj: t = 0.5 in 10/15 folds (exact: 0.1 in 15/15);
  - zz-fid: s = 0.1 and C = 1 in 15/15 (exact: s = 0.03, C = 100).
- **Side checks from your Step 8 review:**
  - **Fisher-metric RBF control vs zz-fid:** +0.0006 [−0.0042, +0.0054]. Confirmed.
  - **Rotation-seed control:** rot99 −0.0051, rot7 −0.0058, while the quantum kernel moved −0.0119 and +0.0026. Refuted: at t = 0.1 the linear limit does not explain the seed sensitivity.
  - **VQC training loss:** entangled 0.545 vs CNOT-free 0.486 (constant model 0.645). The entangled model underfits, so trainability, not inductive bias, explains the gap.
- **Runtime (n = 10, exact statevectors, 2 CPU cores):** heis-proj states plus Gram take 1.9 s for 800 rows, roughly linear in N. Time rises about ×5 per 2 qubits from n = 8 to 10.
- **Compute disclosure:** the experiments so far took about 3.5 h on 2 cores, against a 50-minute plan (edge-rule reruns plus review diagnostics). The judges' notebook reads cached results.
- **Figures:** `figures/e3_width.png` (AUC gap, concentration, selected scale vs n), `figures/e3_runtime.png`.

## Q1. Concentration and accuracy do not move together at default scale. Is the agent's reading right?
At s = 1, concentration falls 170-fold from n = 2 to 10, but the AUC shortfall is already −0.134 at n = 2 and does not grow (Spearman ρ = 0.40; H3(b) refuted). The agent's reading: the default-scale failure is a **bandwidth** failure (the kernel varies too fast for the data at every width), and concentration is how that same failure looks at large n. Agree, or is there a better account?

## Q2. Why do 1000 shots cost 0.03 AUC when "37 shots give 10% relative error"?
The agent's explanation: independent noise on each of N² Gram entries adds a random matrix whose spectral norm grows like σ·√N (σ ≈ 0.014 per entry, so about 0.8 at N = 800). That swamps the small eigen-directions where the fine structure lives, so the per-entry error criterion is the wrong yardstick. The projected kernel has noise on 30·N features instead, yet loses the same amount. Is the explanation sound, and what single check would confirm it?

## Q3. The heis-proj t edge at small widths
After one shift, heis-proj still wants smaller t at n = 4, 6 and 8 (15, 15 and 13 of 15 folds). The √(10/n) grid rule assumed the opposite: fewer features means shorter distances, so a larger scale should be needed. Can you explain why fewer qubits want a smaller t?

## Q4. Headline sentence for E3
Proposed: "From 2 to 10 qubits the default-scale ZZ kernel's off-diagonal values fell from 0.30 to 0.0018, but its AUC shortfall stayed at 0.13 to 0.18 from the start, so concentration is not what breaks it. Tuning the scale removed the shortfall at every width (within 0.01 of RBF). What separates the quantum kernels from RBF on this data is sampling: at 1000 shots per circuit both lose about 0.03 AUC at 10 qubits." Agree?

## Q5. The budget overrun
About 3.5 h of compute against 50 minutes planned. The agent proposes disclosure in the README and report, with the notebook running from cache in ≤ 15 minutes. Is that enough, or should E4 be cut further? E4's shots arm can reuse E3's 1000-shot runs, so only the 100-shot level is new.

## Q6. Anything to fix before E4 and E6?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
