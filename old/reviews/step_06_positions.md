# Step 6 positions (answers to step_06_review_questions.md)

Voices:
- **Agent:** the build agent.
- **Prior report:** `inputs/DECISIONS_REPORT_prior_session.md`.
- **Outside reviewer:** `reviews/step_00` to `step_05_outside_review.md`.

## Q1. Complete and believable?
- **Agent:** yes.
  - **RBF:** at defaults (0.902) it is already close to tuned (0.908), so the defaults suit this data.
  - **heis-proj untuned (0.858):** below its tuned dev-set level relative to RBF, which is expected. t = 1 with C = 1 is one point of a 25-point grid.
  - **VQC:** at 0.662 after one epoch, with specificity 0.055, it predicts gamma for almost everything. That is the class-prior starting point, slowly leaving it.
  - **Timings:** consistent with the Step 3 benchmark (VQC about 11 s per 800-row epoch).
- **Outside reviewer (Step 2):** predicted the VQC lands closer to LogReg than to RBF *after training*. This one-epoch number is not a test of that.

## Q2. Gate B audit
- **Agent:** has to come from a new session; the agent cannot audit its own work.
  - **Expected focus areas:**
    - inner tuning reuses outer-train preprocessing (disclosed, Step 4);
    - the γ₀ rule uses the training-row feature variance;
    - the laptop has not yet run the environment check.
  - **The laptop check is the real Gate B risk.** Everything so far ran in the agent's Linux workspace, and the laptop's Python 3.11 install was interrupted by a network error in Step 0.

## Q3. Is a one-epoch VQC "working"?
- **Agent:** working, yes; trained, no.
  - **What Gate B asks:** that every model runs end to end and produces every metric, which it does. Its loss falls in every fold (Step 5 tests and the smoke curve).
  - **What it is not:** a performance claim.
  - **E1:** gives it 5 epochs at fixed settings, about 15 minutes, with its loss curves shown.
- **Outside reviewer (Step 3):** "an untuned VQC against tuned classical models is the same tuned-vs-untuned comparison we rejected". Hence the label, no significance claim, and the loss curve.
