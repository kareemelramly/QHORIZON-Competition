# Step 2 review questions (research question, hypotheses, data audit)

Questions only. Answers from the agent and earlier reviewers are in `step_02_positions.md`.

## Context you need
- **Competition (Q//Horizon 2026):** a quantum ML classifier vs classical models on a public dataset; explain where quantum helps or fails and why. Beating classical is not required.
  - At most 10 qubits.
  - Scoring: fair comparison 20 (tiebreaker 1), depth of insight 15 (tiebreaker 2), quantum design 20, working and reproducible 20, code and report 10, presentation 15.
  - Deadline: Sat 28 Nov, 23:59 Cairo.
- **Dataset chosen in Step 1: MAGIC Gamma Telescope** (UCI 159), 19,020 rows. Task: tell gamma-ray showers (signal, 65%) from cosmic-ray hadron showers (35%) using 10 image-shape measurements. The data are Monte Carlo simulated. 10 features means 10 qubits with no reduction.
- **How it was chosen.** The reviewer required a dataset with a measurable quantum-vs-classical difference.
  1. **Screen:** 7 public datasets screened with default settings.
  2. **Phase B:** 3 probed with equal tuning (25 configurations per model, 15 paired folds, Nadeau–Bengio corrected t-test).
  3. **Result after fair tuning:** no dataset showed a significant difference between the best quantum and best classical model. This was predicted in writing before the run.

  | Model on MAGIC, 10 qubits | ROC-AUC |
  |---|---|
  | Tuned RBF SVM | 0.863 |
  | Tuned angle kernel (no entanglement) | 0.863 |
  | Tuned ZZ kernel (entangled, Havlíček et al. 2019) | 0.858 |
  | LogReg | 0.831 |
  | KNN | 0.839 |
  | **ZZ at its default input scale** | **0.756** (−0.107 vs RBF, t = −5.31) |

  - **Why the default ZZ loses:** its kernel matrix is almost the identity, with a mean value between different samples of 0.0038 ("kernel concentration").
  - **The fix:** shrinking the inputs about 30-fold (s = 0.03) removes the loss.
  - **Proposed reframe** of the reviewer's rule: "a significant difference for a pre-registered quantum configuration". MAGIC meets it best.
- **Data audit:** no missing values; 115 duplicate rows; strong correlations (FConc ~ FConc1 0.98); heavily skewed features. 12 duplicate groups straddle the screened rows and the remaining rows, so experiments use rows never screened, with those duplicates removed.
- **Pre-registered** (PREDICTIONS.md, 03:36, before any experiment):
  - **Research question:** "On MAGIC gamma-ray telescope data, under what conditions does a quantum model (a fidelity-kernel SVM or a variational quantum classifier) match or fall short of classical models, and why?"
  - **Primary comparison:** tuned ZZ kernel vs tuned RBF SVM, judged by an equivalence test (TOST) with margin ±0.02 AUC. The margin is about one fold-to-fold sd from Phase B, chosen after seeing a −0.005 difference there, and disclosed as such.
  - **Hypotheses:**

    | ID | Experiment | Prediction |
    |---|---|---|
    | H1 | E1 | Tuned ZZ ≈ tuned RBF within ±0.02; the VQC is ≥ 0.02 below the ZZ kernel |
    | H2 | E2 | Entanglement only changes the kernel's effective width: at tuned scale ZZ ≈ angle within 0.02; at default scale ZZ trails angle by > 0.05; ring ≈ linear entanglement within 0.01; amplitude encoding equals its classical polynomial twin; VQC with vs without entanglement within 0.02 |
    | H3 | E3 | At default scale, concentration grows with qubit count (2 to 10) and so does ZZ's shortfall (Spearman ρ > 0.8); with scale tuned per width, ZZ stays within 0.02 of RBF at every width; at 10 qubits more than 10⁴ shots per kernel entry would be needed |
    | H4 | E4 | A trained (alignment-optimised) kernel gains ≤ 0.01; tuned ZZ loses < 0.01 at 1000 shots and < 0.03 at 100 shots |
    | H6 | E6 | Clustering on the tuned quantum kernel ≈ RBF (ARI within 0.05); on the default-scale ZZ kernel ARI < 0.05 |
    | P5 | E1 | Any Phase B gap is smaller in E1 (winner's curse) |

  - **Disclosed as already seen:** most Phase B numbers. These strongly inform H1(a), H2(b) and H3. Blind or nearly blind: H3's trend at intermediate widths, H4, H6(a), H2(c to e), H1(b), P5.

## Q1. Can you defend the research question out loud in one sentence?
Is it the right question for this competition's rubric? Would you change its wording?

## Q2. Are the predictions bold enough to be proven wrong?
Which ones are too safe (nearly certain from what was already seen), and which risky predictions are missing?

## Q3. Add your own predictions.
For each of H1, H2, H3, H4 and H6, write your own prediction with a direction or a threshold. Disagreements with the agent are kept side by side in PREDICTIONS.md.

## Q4. (Carried from Step 1: reviewer veto) Accept MAGIC and the reframed gap rule?
- **Original rule:** best tuned quantum vs best tuned classical. It is not met by any dataset.
- **Reframed rule:** a significant difference for a pre-registered quantum configuration (the default-scale ZZ kernel). MAGIC meets it with t = −5.31.
- **Options:**
  - (a) accept MAGIC and the reframe;
  - (b) keep the original rule and accept that no dataset meets it (report the null);
  - (c) choose another dataset (SAheart or Phoneme), which means redoing Step 2, about 40 minutes.

## Q5. The equivalence margin (±0.02 AUC) was chosen after seeing Phase B. Keep it?
- **Options:**
  - (a) keep it with the disclosure and also report the smallest supported margin (current plan);
  - (b) replace it with a margin set by an argument independent of any seen data (which argument?);
  - (c) drop TOST and report only the confidence interval.

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have.
