# Reviewer Notes

Discussion format (set by the reviewer, Thu Nov 26 22:21): three voices. Agent (builds, decides per §2); Reviewer (Kareem); Prior-session report (inputs/DECISIONS_REPORT_prior_session.md, written 21:21 to 22:05 before kit v3) as a third participant whose positions are quoted on each question and weighed, not binding.

## Step 0: Setup
### Pre-step notes
(none)
### Round 1 (2026-11-26 22:35)
**Reviewer said (verbatim):**
> give me review questions in full to add another opinion and u continue what u like. can u run the commands of python urself even in conda python 3.11
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | (request) | Full review questions for an outside opinion | ACCEPTED | Written to reviews/step_00_review_questions.md, self-contained |
| 2 | (new info) | Laptop Python is conda 3.11 | ACCEPTED WITH CHANGES: separate conda env with Python 3.13, pins unchanged | Check run 22:40: `pip download --python-version 3.11 --platform win_amd64` fails for numpy==2.5.3 (max 2.4.6) and scipy==1.18.1; full stack resolves on 3.12 and 3.13 |
| 3 | (question) | Can the agent run the commands itself | DECLINED (not possible now) | device shell fails: "too little free disk space ... needs up to 17 GB"; computer use gives terminals click-only access. Provided scripts/setup_env.bat instead |
Open answers still due from the reviewer and the outside opinion: Q1 to Q6 in reviews/step_00_review_questions.md (they feed Steps 1 and 3; none blocks Step 0).

Impact Check (round 1): Section 10 evidence row already logged; setup_env.bat added; no other downstream or upstream impact.

**Step verdict:** PASS (2026-11-26 22:45). Scaffold, pins, tests and the §10 check pass in the agent workspace; the laptop check is carried as an open item into Step 1 (run scripts/setup_env.bat), because nothing in Step 1 depends on the laptop and the late start leaves no slack to block on it.


### Round 2 (2026-11-26 22:45, after round 1 PASS; handled as comments on a passed step plus Impact Check)
**Reviewer said (verbatim):**
> another person answer: [outside review, verbatim in reviews/step_00_outside_review.md]
> another another person notes:
> it must run on 3.11 change req to it but if it is impossible then stick to it
> I want dataset to show variance between classical and quantum (this opinion is a must override others) and it is unsupervised algo
> (clarified via question 23:00: "Add a clustering experiment")

| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | reviewer | Must run on Python 3.11 | ACCEPTED | Possible: numpy 2.4.6, scipy 1.17.1; tests and compat check pass on 3.11.15 and 3.13 (results/compat_check_workspace_py311.json) |
| 2 | reviewer (override) | Dataset must show quantum vs classical variance | ACCEPTED WITH CHANGES: gap > probe fold std, either direction, is a mandatory Step 1 criterion; selection effect disclosed | Choosing on an observed gap biases E1 toward a gap; disclosure keeps it honest |
| 3 | reviewer | Unsupervised algorithm | ACCEPTED WITH CHANGES: E6 clustering added; classification stays the required task | Brief §1 requires a classifier; E4 depolarizing check cut to pay |
| 4 | outside Q1 | Who did what separates human and agent; derivation checklist | ACCEPTED | step_13 v2, step_14 v2 |
| 5 | outside Q2 | Jupyter kernel, Windows wheel, environment.yml, laptop timing | ACCEPTED | cp311 win_amd64 wheel exists for lightning 0.45.0 (pip download --only-binary); setup_env.bat registers kernel; step_12 v2 |
| 6 | outside Q3 | Pima with disclosure; ILPD as blind alternative | ACCEPTED WITH CHANGES: shortlist added; Pima reference only | Superseded by item 2: prior run showed all models tied on Pima |
| 7 | outside Q4 | PennyLane reason weak; specs depth is a lower bound | ACCEPTED | Brief §10.1 reason restated; step_08 v2 |
| 8 | outside Q5 [FIX] | VQC with ⟨Z0⟩ ignores features under entanglement none | ACCEPTED (factual, checked) | Check output: none → ⟨Z0⟩ change for features 1..3 = [0, 0, 0]; linear, 2 layers → [0.094, 0, 0]; Σwᵢ⟨Zᵢ⟩ readout → 0.60. step_05 v2 |
| 9 | outside Q5 | Keep VQC, trainable kernel last; Wilcoxon + Nadeau–Bengio | ACCEPTED | Matches agent position |
| 10 | outside Q5 | TOST margin chosen after seeing Pima; pre-register primary comparison | ACCEPTED | step_02 v2 |
| 11 | outside Q6 | Reviewer veto on dataset, headline wording, disclosures, MUST cuts | ACCEPTED WITH CHANGES: agent cannot edit §2, but chooses to defer on those four | Logged in DECISIONS.md |

Impact Check (round 2): see PLAN_CHANGELOG.md rows 22:55 and 23:00 (9 step files bumped, brief §7/§8/§10). RERUN NEEDED: Step 0 laptop check with the new pins (scripts\setup_env.bat), about 10 min, carried into Step 1.

**Step verdict:** PASS stands (2026-11-26 23:00). All changes applied and verified in the workspace on Python 3.11.
