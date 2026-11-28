# Step 13 review questions (report)

Context: `report/report.pdf` is the 4-page report required by the competition (question, dataset, approach, results, lessons, AI use, who did what). It is built by `scripts/build_report.py` from `results/` and FINDINGS.md; no new experiment and no new number. `scripts/check_report_numbers.py` checks that every number in the body appears in FINDINGS.md, DATASET_SELECTION.md, README.md, PROJECT_BRIEF.md or a summary file in `results/` (a test fails otherwise). Style: the reviewer's document style (Montserrat Bold headings, hex colours, US Letter, 1 in margins, body 10.5 pt). Merriweather could not be installed in the build workspace, so the body uses the style's listed fallback, Liberation Serif. Figures: E1 paired AUCs with low-FPR ROC; quantum kernels against their two classical controls; AUC against shots per circuit and total shots.

Headline sentences, as printed:
- "The Heisenberg projected kernel (heis-proj) is equivalent to RBF within ±0.02: Δ −0.0041 [−0.0147, +0.0064]", followed by the grid-edge and first-grid caveats.
- "Two classical kernels with no circuit reproduce the quantum kernels in AUC (Figure 2) ... (Matched in AUC; Gram matrices were compared only for ZZ.)"
- E2 section heading: "the quantum kernels behave as classical Gaussians".
- "Helps: not in accuracy. The one design gain is cost: the projected kernel needs about 133 times fewer circuits."
- "Why: at the tuned scale each quantum kernel acts as a classical Gaussian with a circuit-set metric. Bandwidth matters; entanglement does not."

## Q1. Which sentences overclaim?
Candidates the agent sees: the E2 heading and the "Why" bullet state the Gaussian equivalence more firmly than the AUC-only evidence for heis-proj; "entanglement does not" rests on point estimates within 0.01 and on one VQC seed going the other way; "133 times fewer circuits" assumes compute-uncompute fidelity estimation. Which of these, or others, should be weakened, and to what wording?

## Q2. Are AI use and who-did-what accurate?
The report says Kareem Abdellatif "set the project and its protocol; gave the dataset input and agreed the choice; relayed and answered the reviews at each step; ran the setup and timing on the judging laptop; approves the final claims and wording of this report and presents the work." The outside reviewer is described as reviewing each step, proposing controls and checks, and writing scored predictions. The AI agent "built the project ... made the final build decisions". Is each statement true as written? Should the outside reviewer be named?

## Q3. Content cut to fit 4 pages
Not in the report (all are in FINDINGS.md): the stability table, the prediction scoreboard, the trainable-kernel alignment figure, the E3 width figure, the rotation-seed open item. k-NN vs RBF has no p-value because it was not pre-registered. Anything that must come back, and what should give way?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
