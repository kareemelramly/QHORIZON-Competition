# Step 1 positions (answers to step_01_review_questions.md)

Three voices:
- **Agent:** the build agent; decides under brief §2 and defers to the reviewer on the dataset.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`, written before kit v3.
- **Outside reviewer (Step 0):** `reviews/step_00_outside_review.md`.

## Q1. Which candidates interest you?
- **Prior report:** Pima. Medical domain, 8 features means 8 qubits, and it has "headroom above majority class".
- **Outside reviewer (Step 0):** Pima with disclosure, with ILPD as the blind alternative.
- **Agent:** Pima now fails the mandatory gap rule (+0.008 against a fold sd of 0.026), so it drops out on the reviewer's own criterion. The only dataset that passes is Phoneme.
  - **Interest:** it is the most nonlinear candidate (RBF 0.860 vs LogReg 0.783), so kernel shape matters most there, which favours a gap.
  - **Qubits:** its 5 native features fit 5 qubits with no PCA.
  - **Drawback:** the story is speech (telling nasal from oral vowels, from memory, to verify), not medical.
  - **Alternatives:** MAGIC (physics, 10 qubits with no reduction) is the strongest for the concentration story. SAheart (9 qubits) is the best medical option, but it fails the rule at 4 features.

## Q2. Add or remove?
- **Prior report:** no position (it skipped the shortlist).
- **Agent:**
  - **Remove** Heart Cleveland and German credit. Both are nearly linear (LogReg is the best model), so every kernel ties: the same pattern as Pima, with no route to a gap.
  - **ILPD:** add it only if the reviewer downloads it. It would not change the plan unless it shows a gap.
  - **BUPA:** stays excluded because of its invalid label.

## Q3. Domain knowledge
- **Prior report:** medical story preferred. It warns that a dataset's provenance comes up in Q&A, so it planned a provenance-and-limits slide.
- **Agent:** keep that slide idea for whichever dataset is chosen.
  - **Phoneme:** documentation in PMLB is thin. The ELENA project origin is from memory and must be checked before it goes on a slide.
  - **MAGIC:** its data is Monte Carlo simulated, not real measurements (from memory, to verify). It is still a real-world physics task, but that must be stated.

## Q4. Measure the gap after fair tuning?
- **Prior report:** its E1 lesson applies. On Pima, ZZ chose the smallest input scale in all 50 folds, and was grid-limited until the scale grid was widened. Untuned or edge-limited scale makes ZZ look worse than it is.
- **Outside reviewer (Step 0, related):** warned that choosing on an observed gap is a selection effect and must be disclosed. It also asked for a pre-registered primary comparison.
- **Agent:** measure both and decide on the tuned gap. Report the default-settings gap as context. Reasons:
  1. **Fairness:** the fair-comparison line (tiebreaker 1) requires equal tuning in E1. A dataset chosen for an untuned gap is likely to tie in E1, and then the headline the reviewer wants disappears anyway.
  2. **Grid width:** the tuned probe uses a wide scale grid so ZZ is not edge-limited (the prior report's Q1 problem).
  3. **If nothing passes after tuning:** pick the dataset with the largest tuned gap relative to its fold sd and say so. The "variance" story then moves to E2 and E3 (quantum configurations differ strongly from each other), and the headline becomes "fairly tuned quantum kernels match classical here; untuned or high-width ones fall short, and this is why".
  - **Confidence:** moderate. This rests on the screen plus the prior Pima result, not yet on a tuned probe.

## Q5. Phase B set
- **Prior report:** no position.
- **Agent:** Phoneme, MAGIC, Ionosphere, plus SAheart if the medical story matters to the reviewer.
  - **Cost:** about 5 minutes of compute for all four, so including SAheart costs almost nothing.
  - **Widths:** Phoneme at 5 qubits, SAheart at 9, MAGIC at 10, Ionosphere with PCA to 10.
