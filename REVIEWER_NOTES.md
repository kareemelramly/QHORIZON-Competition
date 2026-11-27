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

## Step 1: Dataset selection (joint)
### Pre-step notes
(none; Step 0 round 2 input applies: mandatory gap criterion, outside-review shortlist)
### Round 1, Phase A STOP (2026-11-26 23:25)
**Reviewer said (verbatim), 2026-11-27 03:22:**
> [outside review attached, verbatim in reviews/step_01_outside_review.md] continue step1 and then run step 2
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside | Gap rule is circular (select on a gap, then report it) | ACCEPTED WITH CHANGES: the rule stays (reviewer's mandatory override, and the dataset is the reviewer's call), but every number used to choose is disclosed as seen before pre-registration, and P5 (winner's curse) is pre-registered | Rule removal is the reviewer's veto, not mine |
| 2 | outside [factual] | Wrong noise measure: should be paired differences, not one model's fold sd | ACCEPTED | Phase B uses a Nadeau–Bengio corrected paired t over 15 paired folds, pass if abs(t) > 2. Plain paired SE would be anticonservative (overlapping training sets) |
| 3 | outside | Rule favours large datasets | ACCEPTED WITH CHANGES: noted as a limitation; the paired test reduces it, and all three Phase B sets are capped at N ≤ 1000 | Same N removes most of the size effect between the three |
| 4 | outside | Screen compared two classical kernels, one untuned | ACCEPTED | Matches Phase A reading 1; P2 tests it |
| 5 | outside Q1 | MAGIC first, Phoneme second, SAheart medical option | Decided after Phase B | Phase B data decides |
| 6 | outside Q2 | Do not add ILPD; drop German credit (sensitive attributes), Heart Cleveland, Ionosphere | ACCEPTED | Small-N argument holds; German credit uses sex/marital status and foreign-worker status (PMLB metadata lists personal_status, foreign_worker) |
| 7 | outside Q2 | Cite the PMLB commit and the original UCI ID; say what PMLB changed | ACCEPTED | Goes into DATASET_SELECTION.md decision and the report |
| 8 | outside Q3 | MAGIC is Monte Carlo; evaluate at low false-positive rates | ACCEPTED (verified) | UCI dataset 159 page: data MC generated (CORSIKA); accuracy not meaningful, ROC curve required |
| 9 | outside Q3 | Phoneme about 70/30: report balanced accuracy too | ACCEPTED (verified) | Loaded: positive rate 0.293 |
| 10 | outside Q3 | Save subsample indices, not only the seed | ACCEPTED | results/step01_phaseB_subsample_<name>.csv |
| 11 | outside Q4 | Equal budget counted in configurations; tuned and default both reported | ACCEPTED | 25 configurations per model |
| 12 | outside Q4 | ZZ pair term reaches about 20 rad and wraps; angle kernel is close to RBF with gamma = 1/4 | ACCEPTED | Agrees with the 0.09 off-diagonal measurement; P2 and P3 test it |
| 13 | outside Q4 | If nothing passes after tuning: drop the rule, report the null | ACCEPTED WITH CHANGES: recommended to the reviewer, not done by me | Dataset and headline wording are reviewer vetoes |
| 14 | outside Q5 | Phase B: MAGIC, Phoneme, SAheart; time one VQC epoch at 10 qubits | ACCEPTED | Run 03:25 |
| 15 | outside | Pre-register predictions before Phase B; disclose screen and Phase B as seen | ACCEPTED | DATASET_SELECTION.md, P1 to P5, 03:24 |

Phase B delta (03:32): no dataset passes the rule after tuning (P1 confirmed); at fixed default scale ZZ loses on all three, most on MAGIC (−0.107, t −5.31). Decision: MAGIC (93 / 81 / 70). Reviewer veto pending on the reframed rule.

Impact Check (Step 1):
| # | Affected file / step | Section | Old text (short) | New text | Triggering decision | Time impact |
|---|---|---|---|---|---|---|
| 1 | steps/step_03_plan.md | Scope | (none) | + MAGIC constraints: disjoint rows, seeds, no PCA, wider grids, VQC cost | Dataset MAGIC; Phase B | 0 |
| 2 | steps/step_05_quantum.md | Tests | toy-set loss test | + 10-qubit MAGIC loss test | Phase B VQC divergence | +5 min |
| 3 | steps/step_09_E3.md | Scope | capped by features | native 10 | Dataset MAGIC | 0 |
| 4 | Schedule §7 | Step 1 | to 00:15 | ended 03:34; absorbed by the overnight gap | Overrun | 0 |
No RERUN NEEDED (no passed step uses the dataset).

**Step verdict:** PASS (2026-11-27 03:34). Dataset decided with evidence and reviewer input; the reframed gap rule awaits the reviewer's veto (a different choice means redoing Step 2, about 40 min).

## Step 2: Question, hypotheses, data audit
### Pre-step notes
(none)
Built (03:36 to 03:40): audit (results/step02_audit.json, figures/magic_correlation.png), research question, H1 to H4 + H6 + P5 with thresholds, primary comparison and margin, results-seen table (PREDICTIONS.md, pre-registered 03:36), why-this-dataset text. Verification: class counts sum to 19,020 (assert in scripts/step02_audit.py).
Impact Check (Step 2):
| # | Affected file / step | Section | Old text (short) | New text | Triggering decision | Time impact |
|---|---|---|---|---|---|---|
| 1 | steps/step_07_E1.md | Scope | Wilcoxon vs best classical | TOST ZZ vs RBF primary; Wilcoxon secondary | Primary comparison pre-registered | 0 |
| 2 | steps/step_03_plan.md | Scope | (none) | + pool, skew transform, feature order | Audit | +10 min |
No RERUN NEEDED.
### Round 1 (2026-11-27 03:40)
**Reviewer said (verbatim), 03:58:**
> [outside review attached, verbatim in reviews/step_02_outside_review.md] these are papers may be helpful [2403.07059, 2607.01197]. from the results choose one classical model and one model with qubits 10 and you may add more it will add more reasoning and weight to the report but preferrably not. It is preferrable to add a model with more than 10 qubits only if something more will be added like better results than classical. Finally check encoding used like best one maybe hamiltonian maybe better and check quantum kernel and density kernel and the most useful used (ignore my last 2 comments of not useful)
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | reviewer | One classical + one 10-qubit quantum model | ACCEPTED | RBF + heis-proj; LogReg/KNN out of the head-to-head; ablations stay inside E2 to E4 |
| 2 | reviewer | More than 10 qubits only if it beats classical | DECLINED | The competition caps 10 qubits (brief §1), which the agent cannot break (§2). Bowles' projected kernel uses d+1 = 11 qubits; adapted to a 10-qubit ring. No 10-qubit model beat classical on the dev set either. |
| 3 | reviewer | Test Hamiltonian encoding, fidelity vs density kernel, use the most useful | ACCEPTED | Dev set, 5 candidates, rule pre-registered 04:00. heis-proj selected (0.8639 vs RBF 0.8626, t 0.17); all differences within noise |
| 4 | reviewer | Papers 2403.07059 and 2607.01197 | ACCEPTED | Bowles: projected-kernel definition, γ₀, d(G\|G′), 'separable does well'. Yu et al.: toy 4-qubit BAS only; their false-positive claim is untested by significance; adopted only as a reason to report TPR at low FPR, which UCI also recommends |
| 5 | outside Q4 | Reject the reframed rule: it compares tuned vs untuned; 'default scale' is our convention | ACCEPTED (recommended; reviewer veto) | New information: s = 1 depends on our [0, π] rescaling and the factor 2 |
| 6 | outside, mechanism [factual] | Tuning switches off the data-dependent quantum part (s² term) | ACCEPTED WITH CHANGES | Check: removing the s² term alone, Gram correlation 0.99999, AUC +0.003 (the reviewer is right about that term). But the data-dependent part linear in s still multiplies ZᵢZⱼ: replacing the whole pair term with a constant changes the Gram (correlation 0.815) and still barely changes AUC (−0.002). Conclusion: the data-dependent entanglement is present but unused, not switched off |
| 7 | outside Q1 | Reword the research question | ACCEPTED | Revision 2 in PREDICTIONS.md |
| 8 | outside Q2 | Safe predictions; missing risky ones | ACCEPTED WITH CHANGES | Amplitude moved to tests; H3(d) conditioned, H3(e, f), H2(f), H6(a) condition added; the FConc ablation declined (adds a model; reviewer prefers fewer) |
| 9 | outside Q3 | Reviewer predictions | ACCEPTED | Recorded as the outside reviewer's in PREDICTIONS.md |
| 10 | outside Q5 | CI primary, TOST secondary, Hanley–McNeil backstop | ACCEPTED | Revision 2 |
| 11 | outside audit | Skew transform | ACCEPTED WITH CHANGES: decided in Step 3 on the dev set, identical for all models | Step 3 constraint already logged |
| 12 | outside audit | E3 feature order rule | ACCEPTED | Univariate AUC rank inside each fold, pre-registered |

Delta (04:16): dev-set selection run (11.5 min). Headline pair RBF vs heis-proj. D1, D4 and D6 confirmed; D2, D3 and D5 falsified (reported).
Impact Check (round 1): steps 05, 07, 08, 09, 10 and 14 bumped (PLAN_CHANGELOG 04:17). No RERUN NEEDED.
**Step verdict:** ANOTHER ROUND (04:20). The headline model changed, so the reviewer should see it before Gate A; open items: the VQC (TR-V1 MUST) and the gap-rule veto.

### Round 2 (2026-11-27 04:21)
**Reviewer said (verbatim):**
> [outside review attached with no other text; verbatim in reviews/step_02_round2_outside_review.md]
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside | Headline RBF + heis-proj, zz-fid central in E2/E3 | ACCEPTED | Matches round 1 |
| 2 | outside [factual] | heis-proj may be 11 qubits (d+1) | ACCEPTED (already handled) | Built as a 10-qubit ring in step02_devselect.py (N = 10, pairs (j, j+1 mod 10)); 11-qubit guard added to step_05 |
| 3 | outside | Product-projected twin control | ACCEPTED | step_08 v4, H2(g) |
| 4 | outside | Equal budget counted in configurations | ACCEPTED (already true) | heis-proj t × C = 25; γ fixed by the γ₀ rule, not tuned |
| 5 | outside | Selection on results: state the disjoint sets and 'within noise' | ACCEPTED | DECISIONS 04:22 |
| 6 | outside [factual] | VQC arithmetic: 15 min, not 25 | ACCEPTED | 5 × 15 × 12 s = 900 s; the agent's figure was wrong |
| 7 | outside | Untuned VQC: label, no significance, loss curve; confirm readout fix | ACCEPTED | step_07 v4; readout Σwᵢ⟨Zᵢ⟩ + b in step_05 since Step 0 |
| 8 | outside | Record the gap rule by substance, not letter | ACCEPTED | DECISIONS 04:22 |
| 9 | outside | TPR at FPR 0.05 underpowered: pool per seed or use partial AUC | ACCEPTED | Both, step_07 v4 |
| 10 | outside | Register a test of Yu et al.'s false-positive claim | ACCEPTED | H1′(c) |
| 11 | outside | 'Present but unused' only after E2 repeats it on the pool | ACCEPTED | step_08 v4 |
| 12 | outside | E3 fairness trap: compare projected and fidelity at equal shots | ACCEPTED | step_09 v4, H3(g) |
| 13 | outside [factual, from memory] | Thanasilp et al. 2024: projected kernels can concentrate | ACCEPTED (verified) | Nat. Commun. 15:5200 (2024); the paper plots variances of both fidelity and projected kernels vs n |
| 14 | outside [factual] | XX+YY+ZZ = 2·SWAP − I plain-language reading | ACCEPTED (verified numerically) | Both identities checked to machine precision |
| 15 | outside | LogReg, KNN stay in the table | ACCEPTED | Reference rows |
Impact Check (round 2): steps 05, 07, 08, 09, 14 bumped (PLAN_CHANGELOG 04:22). No RERUN NEEDED.
Review files: no open questions remain for Step 2, so no new question file this round.
**Step verdict:** PASS (2026-11-27 04:22). Headline pair, pre-registration (original + Revisions 2 and 3), audit and plan constraints are complete; Step 3 opens at 09:00 (Gate A).
