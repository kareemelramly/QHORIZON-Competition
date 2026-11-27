# Step 11 review questions (Gate C: stability, findings, freeze)

Questions only. Answers are in `step_11_positions.md`. The document under review is `FINDINGS.md`.

## Context you need
- **Your Step 10 review:** every point was accepted (REVIEWER_NOTES Step 10 round 1), with one exception to "no new experiments". The Step 11 spec requires one extra unseen outer seed on E1 to E4, so it was run as a stability check of existing arms only. That meant seed 2029, 5 folds, the same 1000 rows with new partitions, final grids and 20 comparisons, taking 23 minutes. The trainable kernel was not repeated.
- **Flip criteria (fixed before the run, PREDICTIONS.md Revision 8):**
  - **Sign:** a 15-fold Δ whose CI excluded 0 reverses sign.
  - **Equivalence:** an "equivalent" Δ exceeds |0.025|.
  - **Shots:** a shot loss of at least 0.02 shrinks below 0.005.
- **How FINDINGS.md is built:** it is rendered from `report/FINDINGS.tmpl.md`. Every number is a key in `results/findings_numbers.csv` (222 keys, each with value, CI, comparator, source file and selector). A test fails if FINDINGS.md differs from a fresh render. `results/MANIFEST.sha256` freezes all 90 result files. 51 tests pass.
- **Your Q5 idea (check the RBF selections at small width), done at no cost:** at n = 4, RBF chose its widest γ in 9/15 folds, so the data want a wide kernel there. At n = 6 and 8 RBF sat mid-grid while heis-proj stayed at its bottom t edge (15/15, 13/15), so the cause there is unexplained. No extended-grid run was made.
- **Your Q3 checks:**
  - C was chosen by inner CV on the trained kernel.
  - 30 steps and lr 0.05 were fixed at Gate A, and no run on experiment rows preceded them.
  - Class rescaling uses the subsample's own counts.

## Results
- **Stability:** 0 of 20 conclusions flip (FINDINGS.md §3). The largest moves are:
  - heis-proj at 100 shots vs its exact version: −0.045 → −0.057.
  - zz-fid at 1000 shots: −0.028 → −0.036.
  - heis-proj vs RBF: −0.004 → −0.001.
  - z-only minus zz-fid is +0.008 at 15 folds (CI includes 0) and +0.007 on seed 2029, where the CI excludes 0.
- **Scoreboard (FINDINGS.md §4):** 74 pre-registered predictions from the agent and from you, each scored as written. 45 were confirmed, 21 refuted, 4 inconclusive and 4 uninformative. Rule: predictions that name a CI are scored on the CI; "within X" predictions are scored on the point estimate.
- **Answer in brief (FINDINGS.md §1, 146 words):**
  - No quantum model beat tuned RBF.
  - heis-proj is equivalent to RBF within ±0.02.
  - Both quantum kernels are reproduced by classical controls.
  - The struggles are the default scale and shots.
  - The one design gain is about 133× fewer circuits for the projected kernel.

## Q1. Which conclusion in FINDINGS.md is weakest? (step-file question)

## Q2. Is there any explanation in FINDINGS.md you would replace with your own? (step-file question)

## Q3. Scoring rule and borderline scores
Check these four:
- "within X" is scored on the point estimate.
- Your H1 ZZ prediction (point −0.0065, CI to −0.018) is scored Confirmed.
- H3(c) is split into c1 (refuted: s does not fall from n = 2 to 4) and c2 (confirmed).
- D8(a) is scored Inconclusive (it holds where C is not edge-bound).

Is any of them scored too generously?

## Q4. z-only vs zz-fid
The unentangled map is ahead of the entangled one on both seed sets (+0.008, then +0.007 with a CI that excludes 0 on 5 folds). FINDINGS.md says "no structural change moved AUC by more than 0.01 (point estimates)". Should the report also say that removing entanglement was, if anything, slightly better? Or is that over-reading one 5-fold interval among about 20?

## Q5. Gate C verdict
The agent proposes PASS: no flips, full numeric trace, and all open items listed (FINDINGS.md §6). After PASS no result number changes, and you run `git tag results-frozen`. Anything that must change first?

**How to answer:** for each question, write agree / disagree, a reason, and any new information the agent may not have. Comment with [FIX] or [IDEA], or reply NO COMMENTS.
