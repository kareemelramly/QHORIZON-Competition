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

## Step 3: Experiment plan (Gate A)
### Pre-step notes
(none)
Built (04:25 to 04:36): skew-transform rule fixed 04:25 then dev test (quantile adopted, +0.0105); micro-benchmark on the dev set; EXPERIMENT_PLAN.md (E1, E2a-f, E3, E4, E6; protocol; budget ≈ 50 min; rubric map; cut list). Self-check found and fixed one error before review: the CI half-width was stated as ±0.009; measured ±0.010 to ±0.013.
Impact Check (Step 3):
| # | Affected file / step | Section | Old text (short) | New text | Triggering decision | Time impact |
|---|---|---|---|---|---|---|
| 1 | steps/step_04_harness.md | Scope | generic k-feature harness, classical_ceiling | MAGIC pool, quantile pipeline, sorted-file tests, no ceiling | Plan | 0 |
| 2 | steps/step_05_quantum.md | Scope | encodings | + E2-E4 encodings; VQC fixed settings | Plan | +20 min |
| 3 | steps/step_06_smoke.md | Scope | ZZ 4q, VQC 4q | RBF, heis-proj 10q, VQC 10q | Headline | 0 |
| 4 | steps/step_10_E4.md | Part 1 | ≤150 subsample | 5 folds, random subsample | Budget | −5 min |
| 5 | Brief §8 | Item 3 | VQC tuning | VQC reference row (approval needed) | Fixed-settings VQC | 0 |
No RERUN NEEDED. The extra 20 min in Step 5 is paid by the schedule lead (Step 3 ran 04:25 to 04:36 against a 09:00 to 10:00 window).
### Round 1 (2026-11-27 04:36)
**Reviewer said (verbatim), 04:41:**
> [outside review attached with no other text; verbatim in reviews/step_03_outside_review.md]
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside | VQC must not be cut; shrink to one seed | ACCEPTED | MUST; reviewer veto |
| 2 | outside [factual] | E2c confounds encoding with feature count (angle/ZZ/Heis at 4 qubits) | ACCEPTED WITH CHANGES | Check: in the plan angle, ZZ and Heisenberg in E2c were already 10 qubits on 10 features; only amplitude (4 qubits, all 10 features) confounded width. Amplitude moved to a test |
| 3 | outside | E3 changes information with width; Heisenberg chain n−1; 2-qubit ring degenerate; factorial | ACCEPTED WITH CHANGES | Ring gives n bonds for n ≥ 3, so n features on n qubits for every encoding; 2-qubit ring degeneracy verified (states equal for (0.3, 1.1), (1.1, 0.3), (0.7, 0.7)); heis-proj at n ≥ 4 |
| 4 | outside | Name reference arms; E2a γ asymmetry | ACCEPTED | Plan §2 table |
| 5 | outside | E6 cut early | ACCEPTED | Cut item 3 |
| 6 | outside [factual] | Trainable kernel on 5 folds cannot reach significance | ACCEPTED | Minimum two-sided Wilcoxon p for 5 pairs is 2/2⁵ = 0.0625 |
| 7 | outside | Amplitude: a test, not an experiment | ACCEPTED | |
| 8 | outside | Cut order (VQC shrink only; E4 shots last) | ACCEPTED | Brief §8 |
| 9 | outside | Keep N = 1000 | ACCEPTED | |
| 10 | outside [factual] | heis-proj does not quadruple per doubling | ACCEPTED (checked) | N 1000 → 2000: heis-proj 10.7 → 25.0 s (×2.3), RBF 2.2 → 6.3 s (×2.9) |
| 11 | outside | Optional N = 2000 confirmation after the freeze | ACCEPTED | Labelled as post-freeze if run |
| 12 | outside | One positive-class convention, gamma positive, recode at load, unit test | ACCEPTED | Supersedes the low-FPR-only fix |
| 13 | outside [factual] | n_quantiles default 1000 exceeds 800 training rows | ACCEPTED (already handled) | The plan set n_quantiles = 500 explicitly; now stated with the reason |
| 14 | outside | E2f must re-measure the default scale under the quantile pipeline | ACCEPTED | |
| 15 | outside | Projected noise stays PSD; clip vs shift | ACCEPTED | Clip chosen and stated |
| 16 | outside | Equal per-circuit and equal total shot budgets | ACCEPTED | |
| 17 | outside | Grid-edge logging | ACCEPTED (already in plan) | |
| 18 | outside [factual] | Were the dev set and Phase B subsamples random? | ACCEPTED (checked) | Random stratified draws (gamma index quartiles 2781/6069/9308 of 0..12331; hadron 13991/15545/17182 of 12332..19019); folds shuffled. Only the agent's own first-k slices were biased (first 800 dev rows: 19% hadron); the VQC loss figure listed as seen is marked an artefact in PREDICTIONS.md |

Impact Check (round 1): EXPERIMENT_PLAN.md, brief §8, steps 04, 07, 08, 09, 10 (PLAN_CHANGELOG 2026-11-27 04:44). No RERUN NEEDED.
**Step verdict:** PASS, Gate A (2026-11-27 04:44). The three conditions (VQC not cut, one-factor fixes for E2c and E3, one positive class) are met. EXPERIMENT_PLAN.md is frozen; changes only through the Impact Check.

## Step 4: Harness + classical baselines
### Pre-step notes
(none)
Built (2026-11-27 04:54): qhorizon data/preprocess/evaluate/stats/classical; tests/test_harness.py (9 tests + 3 from Step 0: 12 passed); scripts/step04_classical.py; E1 classical rows in results/e1_folds.csv and e1_scores.csv.
Classical results (experiment sample, 15 folds, ROC-AUC mean ± sd): RBF 0.9079 ± 0.0203; LogReg 0.8749 ± 0.0266; KNN 0.8676 ± 0.0260.
Verification vs Step 1/2: every model is about 0.03 higher than on the dev rows; explained by sample variation (other pool samples 0.899 to 0.911; dev 0.878 low).
Impact Check (Step 4):
| # | Affected file / step | Section | Old text (short) | New text | Triggering decision | Time impact |
|---|---|---|---|---|---|---|
| 1 | EXPERIMENT_PLAN.md | §0 grids | RBF γ {0.03 … 3} | {0.003 … 0.3} + edge rule for all models | RBF edge hit 15/15 | +0.5 min per edge rerun |
No RERUN NEEDED for passed steps.
### Round 1 (2026-11-27 04:54)
**Reviewer said (verbatim), 05:04:**
> [outside review attached with no other text; verbatim in reviews/step_04_outside_review.md]
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside [factual] | Shuffled test uses defaults; tolerance ±0.1 too loose | ACCEPTED WITH CHANGES | It already used nested tuning (classical.logreg is a GridSearchCV). Tolerance tightened to ±0.03 and switched to tuned RBF over 15 folds: AUC 0.479, balanced accuracy 0.490 |
| 2 | outside [factual] | TR-D1 requires refit inside every inner fold | DECLINED | TR-D1 text: 'refit inside every training fold … no fit ever sees test indices', which outer refit meets. Check: inner refit on RBF moved AUC by −0.0013 (same hyperparameters in 11/15 folds); doing it for quantum models would break TR-P1's 60-min MUST. Disclosed; identical for every model |
| 3 | outside | One perturbation test for all leakage paths | ACCEPTED | tests/test_harness.py::test_test_rows_cannot_influence_fit (random test features, permuted test labels: identical selection and fitted outputs). Quantum, E3 selection and E4 training reuse it in Steps 5 and 9 to 10 |
| 4 | outside | Imputer is a no-op; say so | ACCEPTED | README note |
| 5 | outside | Threshold metrics compare thresholds | ACCEPTED | Labelled 'default threshold'; comparisons at matched FPR |
| 6 | outside | Edge rule: cap shifts, all parameters, timestamp before quantum runs | ACCEPTED | DECISIONS 2026-11-27 05:14; edge_hits column; classical: RBF C = 1000 in 2/15, KNN k = 49 in 2/15 (below the trigger) |
| 7 | outside | 'Can only help' is not strictly true | ACCEPTED | Wording replaced: the trigger uses inner selection only |
| 8 | outside [factual] | Dev sample about 5 spreads below; check pipeline, source, randomness | ACCEPTED WITH CHANGES | Same pipeline and the same PMLB file (the experiment does not use a different UCI copy); class rate 0.648 vs 0.653; KS p ≥ 0.20 for all 10 features; with 12 pool samples the spread is 0.0098, so dev is z = −2.9, not about 5. Unusual but no systematic cause; reported as an unlucky draw |
| 9 | outside | Score absolute predictions as written; note the shift in a separate file | ACCEPTED WITH CHANGES | Scored as written; the note is appended to PREDICTIONS.md's notes section, which kit §5.5 allows, rather than a new file, so all predictions history stays in one place |

Delta: 14 tests pass (98 s). Classical rows rerun with edge logging; numbers unchanged (RBF 0.9079, LogReg 0.8749, KNN 0.8676).
Impact Check (round 1): EXPERIMENT_PLAN.md §0 (edge rule, threshold metrics). No RERUN NEEDED.
**Step verdict:** PASS (2026-11-27 05:14). Harness, tests and classical baselines meet the step's criteria; every review point is decided with evidence.

## Step 5: Quantum module
### Pre-step notes
(none)
Built (2026-11-27 05:23): qhorizon/quantum_kernels.py (FeatureMap: angle, zonly, zz with linear/ring/none and pair modes, amplitude, heisenberg, trainable ZZ; fidelity and projected kernels; shot and depolarizing models; QuantumKernelSearch; SPECS registry for E1-E4), qhorizon/vqc.py, tests/test_quantum.py (29 tests), figures/circuit_heisenberg_10q.png, circuit_zz_10q.png, circuit_vqc_10q.png.
Verification: all 43 tests pass (14 harness/setup + 29 quantum, 123 s). Acceptance timing: a 200-sample × 4-qubit ZZ statevector kernel takes 0.006 s. Circuit cost at 10 qubits: heis-proj 100 gates / 90 two-qubit / depth 91 (one circuit per sample); heis-fid 200 / 180 / 182 and zz-fid 188 / 72 / 74 (compute-uncompute, one per pair). VQC: 11.5 s per epoch on 800 rows; loss falls on toy data and on 200 MAGIC rows at 10 qubits.
Impact Check (Step 5): no downstream or upstream impact. Budget estimates in EXPERIMENT_PLAN.md §1 still hold (VQC 11.5 s vs 11.8 s per epoch).
### Round 1 (2026-11-27 05:23)
**Reviewer said (verbatim), 05:26:**
> [outside review attached; verbatim in reviews/step_05_outside_review.md] then run step 6
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside | State the γ₀ formula; data-adaptive γ hides projected concentration exactly | ACCEPTED | DECISIONS 2026-11-27 05:27; 1000-shot E3 comparison stays essential |
| 2 | outside [factual, from memory] | Huang geometric difference | ACCEPTED (verified) | arXiv:2011.01938 App. L eqs. L8-L9: g_gen at the largest λ with g_tra < 0.045, traces normalised to N, compared with √N; implemented in qhorizon/stats.py with a test (g(K, K) ≤ 1) |
| 3 | outside [factual] | Factor 2 between angle and ZZ-style kernels | ACCEPTED | Matches the hand-derived tests: cos²(sΔ/2) vs cos²(sΔ) |
| 4 | outside | Sensitivity analysis on rotation seed and column order | ACCEPTED | E2g, pre-registered H2(h), headline fixed |
| 5 | outside [factual] | 'AUC ignores a constant shift' only true at the start | ACCEPTED | Disclosure reworded (intercept argument) |
| 6 | outside | Prior from the training fold only | ACCEPTED (already true, now tested) | VQC.fit receives only training rows via fit_fold; test flips test labels and checks identical bias and outputs |
| 7 | outside | Slide: SWAP identity line; pipeline row of boxes; 4-bond ring sketch | ACCEPTED | For Step 14 |
Impact Check (round 1): EXPERIMENT_PLAN.md §2, steps 07 and 08 (PLAN_CHANGELOG 2026-11-27 05:27). No RERUN NEEDED. Tests: 45 (2 added).
**Step verdict:** PASS (2026-11-27 05:27).

## Step 6: End-to-end smoke run (Gate B)
### Pre-step notes
(none)
Built (2026-11-27 05:29): notebooks/00_smoke_run.ipynb (kernel "qhorizon"; executed end to end in 83 s, no errors), results/smoke_folds.csv and smoke_scores.csv, figures/smoke_vqc_loss.png, README run instructions.
Smoke table (defaults, seed 2026, 5 folds, ROC-AUC mean ± sd): RBF 0.902 ± 0.029; LogReg 0.874 ± 0.022; KNN 0.832 ± 0.041; heis-proj (t = 1, C = 1) 0.858 ± 0.022; VQC (1 epoch) 0.662 ± 0.025, specificity 0.055 (it predicts gamma for almost everything after one epoch). Not results: no tuning.
Impact Check (Step 6): no downstream or upstream impact.
Open: tag `working-baseline` (reviewer runs git); Gate B audit (reviewer runs steps/gate_B_audit.md in a NEW session, pastes findings).
### Round 1 (2026-11-27 05:29)
**Reviewer said (verbatim), 05:45:**
> [outside review, verbatim in reviews/step_06_outside_review.md] [Gate B audit, verbatim in reviews/gate_B_audit_findings.md] gate b result:
| # | Tag | Comment (short) | Agent decision | Reason / evidence |
|---|-----|-----------------|----------------|-------------------|
| 1 | outside | Constant-model loss line on the VQC plot | ACCEPTED | 0.645 on the fold prior; drawn in the rerun figure (figures/smoke_rerun_vqc_loss.png) |
| 2 | outside | Smoke run lacks E2 code paths | ACCEPTED | Part 2 of the notebook: 13 quantum paths + the poly twin, one fold each, all run |
| 3 | outside [factual] | Partial AUC must be the standardised version | ACCEPTED (verified) | evaluate.py uses roc_auc_score(max_fpr=0.1), McClish-standardised (0.5 = chance); labelled in the table |
| 4 | outside | Add sensitivity next to specificity | ACCEPTED (already in the notebook table) | The review question file showed a shortened table |
| 5 | outside | Add smoke numbers to 'seen' | ACCEPTED | PREDICTIONS.md note 2026-11-27 05:52, including the E2 code-path values |
| 6 | outside | Gate B needs toy-loss test and non-zero gradients | ACCEPTED (checked) | Toy test passes; gradient norms 0.125–0.142 per fold in the smoke run |
| 7 | outside | Pre-E1 VQC check on training loss with a written criterion | ACCEPTED | Pre-registered 05:45; passed (0.549 < 0.58) at lr 0.01; results/step06_vqc_settings_check.json |
| 8 | outside | Confirm the readout fix | ACCEPTED (checked) | vqc.py readout Σwᵢ⟨Zᵢ⟩ + b; test_vqc_no_ignored_feature_without_entanglement passes |
| 9 | Gate B SHOULD-FIX 1 [factual] | Cache ignores seeds and grid | ACCEPTED | Config key; mismatch recomputes |
| 10 | Gate B SHOULD-FIX 2 | VQC budget not matched | ACCEPTED | Disclosure in plan and report |
| 11 | Gate B SHOULD-FIX 3 [factual] | γ₀ and clip use inner-validation rows | ACCEPTED (fixed) | Hand-written inner CV; preprocessing contamination (all models) disclosed |
| 12 | Gate B MINOR 4 | Quantile chosen on two models | ACCEPTED | Disclosed |
| 13 | Gate B MINOR 5 | Edge rule for quantum models in E1 logs | ACCEPTED | edge_hits logged per fold for every model |
| 14 | Gate B MINOR 6 | KNN grid narrow at top | DECLINED | 2/15 edge hits, below the pre-registered trigger; reported, not changed ad hoc |
| 15 | Gate B MINOR 7 [factual] | Plan line calls hadron the positive class | ACCEPTED | Fixed: hadron rate 0.3475, gamma rate 0.6525 |
| 16 | Gate B MINOR 8 [factual] | 800-row subsample is a no-op | ACCEPTED | Stated |
| 17 | Gate B MINOR 9 | Fixed shot seeds | ACCEPTED (fixed) | Per fold, scale, role |
| 18 | Gate B MINOR 10 | Notebook overwrites committed results; warnings | ACCEPTED (fixed) | smoke_rerun_* plus reproduction check; pytest.ini filter |
Delta: 45 tests pass (121 s, no warnings); smoke notebook 107 s, reproduces committed results to 1.1e-16.
Impact Check (Step 6): EXPERIMENT_PLAN.md §0 wording and scope (PLAN_CHANGELOG 2026-11-27 05:52). E1 classical rows will recompute once under the new cache key (about 1 min). No RERUN NEEDED for passed steps' conclusions.
**Step verdict:** PASS, Gate B (2026-11-27 05:52). Independent audit reproduced every committed number; no blocker, no outer-test leakage; all SHOULD-FIX items fixed or disclosed.

## Step 7: E1 headline comparison
### Pre-step notes
(none)
Built (2026-11-27 11:05): scripts/step07_e1.py, scripts/step07_analyze.py; results/e1_folds.csv, e1_scores.csv, e1_summary.csv, e1_paired.json, e1_confusion.csv, e1_heis_proj_grid1_* and grid2_*; figures/e1_auc_paired.png, e1_vqc_loss.png.
Result: RBF 0.9079, heis-proj 0.9038 (final grid), LogReg 0.8749, KNN 0.8676, VQC 0.7827. ΔAUC(heis-proj − RBF) = −0.0041, 90% CI [−0.0147, +0.0064] (final grid); −0.0275 [−0.0407, −0.0142] on the first grid. g_gen median 3.99 vs √N 28.3.
Edge rule fired twice for heis-proj (t 8/15, then C 9/15); t = 0.1 now at the bottom edge in 15/15 folds (cap reached, reported). Predictions scored in PREDICTIONS.md: H1′(a), H1′(c), H1′(d) confirmed on the final grid; P5 refuted on the point estimate.
Impact Check (Step 7): EXPERIMENT_PLAN.md §0 heis grids (PLAN_CHANGELOG 2026-11-27 11:05); the shifted t grid is shared by every Heisenberg arm in Step 8. E1 classical rows recomputed identically under the new code version. No RERUN NEEDED for passed steps; Step 8 E2a to E2g must use the shifted grids (qhorizon/quantum_kernels.py already does).
Open: reviewer's answers to Q1 to Q7 (reviews/step_07_review_questions.md).

### Round 1 (2026-11-27 11:18): outside review of Step 7 (reviews/step_07_outside_review.md, saved verbatim)
| # | Comment | Point | Decision | Evidence / action |
|---|---|---|---|---|
| 1 | Q1 [FIX] | Disclose total configurations explored per model | ACCEPTED | heis-proj 75 (3 grids; grid 3 changed nothing), RBF 50 (2 grids), LogReg and KNN 25, VQC 1. Added to EXPERIMENT_PLAN.md §0 and the report table |
| 2 | Q1 | Leave KNN k = 49 and RBF C = 1000 (2/15 each) alone | ACCEPTED | Already the decision |
| 3 | Q2 | Final grid headline, flip worded with its direction | ACCEPTED, one change | The reviewer's sentence says t = 0.1 is "where the circuit is closest to a classical RBF". That is a hypothesis until the Step 8 control runs; the report uses it only if D7 confirms it. A feature-level check shows the linear approximation is poor at t = 0.1 (relative error 0.73) and good only near t = 0.01 (0.077) |
| 4 | Q3 [IDEA] | Add t = 0.01, g at every t, and the AᵀA linear control | ACCEPTED | Run on all 15 folds (not only seed 2026; it is cheap). Predictions recorded first (PREDICTIONS.md Revision 5, D7(a) to (e)), including a disagreement on g (reviewer: falls to 1 to 3; agent: stays 3 to 5) |
| 5 | Q3 | Mechanism: γ₀ adapts, so the t² factor cancels | **REVERSED at 2026-11-27 11:31 (was 'ACCEPTED (checked)'; my check was wrong)** | γ₀ = 1/(30·Var φ) uses the pooled variance over all 30 features, which is dominated by the spread of the features' fixed offsets φ(0): fold 0, t = 0.01: pooled var 0.318, within-feature var 0.00014; γ₀ = 0.105 at t = 0.01 and 0.122 at t = 0.1. So γ₀ barely moves and the effective RBF bandwidth on A·x is γ₀·t². t acts as a bandwidth knob. The rest of the row's text below is superseded | γ₀ = 1/(30·Var φ) is computed from training features, and φ − φ(0) ∝ t at small t, so γ₀·t² is constant: the kernel has a finite t → 0 limit, exp(−‖A(x − x′)‖²/(30·Var(Ax))) |
| 6 | Q4 [FIX] | State that the classical ceiling (TR-B2) is the head-to-head RBF | ACCEPTED | MAGIC needed no feature reduction; one line in the report and the table |
| 7 | Q4 | Role column and a rule line under the pair | ACCEPTED | results/e1_summary.csv gets a `role` column; report table follows |
| 8 | Q4 | heis-proj vs LogReg gain comes from the RBF stage | ACCEPTED as conditional | Worded only if D7(c, d) hold |
| 9 | Q5 [FIX] | "5% contamination rate" is the wrong term | ACCEPTED; one number corrected | Use "false-positive rate". The reviewer's "around 15%" is the hadron share of accepted events at the default threshold (heis-proj 310/2142 = 14.5%, RBF 324/2171 = 14.9%). At FPR 0.05 the hadron share is about 5% (0.05·0.347 / (0.05·0.347 + 0.482·0.653) = 5.2%) |
| 10 | Q5 | Suggested replacement sentence | ACCEPTED | Adopted as the E1 report sentence |
| 11 | Q5 [IDEA] | Default-threshold specificity vs matched-FPR TPR reproduces the Yu et al. pattern | ACCEPTED (checked) | Specificity 731/1041 = 0.702 vs 717/1041 = 0.689; precision 0.855 vs 0.851; at matched FPR 0.05 RBF accepts more gammas (0.505 vs 0.482). One report sentence |
| 12 | Q6 | g reading: worst-case sample-complexity factor ~g² ≈ 16, not "RBF matches exactly" | ACCEPTED | Wording changed |
| 13 | Q6 | g at three λ per fold | ACCEPTED | g at λ = 1e-5, 1e-4, 1e-3 for every Step 8 kernel, including heis-proj at t = 0.1 (the E1 model) |
| 14 | Q6 | One classical kernel suffices for the "no advantage" direction | ACCEPTED | Huang's criterion needs large g against every classical kernel; small g against one rules it out. Stated |
| 15 | Q6 [IDEA] | Grid-1 g = 213 with worse AUC: far from classical is not better | ACCEPTED | Report sentence |
| 16 | Q7 | Constant-model baseline on the loss figure | ALREADY DONE | figures/e1_vqc_loss.png has the 0.645 line (0.545 is 15.5% below it) |
| 17 | Q7 | Separate the threshold effect from ranking (TPR at FPR 0.05: 0.254 vs 0.482) | ACCEPTED | Report sentence |
| 18 | Q7 | Gap labelled descriptive, with cost (46.5 s vs 13.1 s per fold, 3.5×) | ACCEPTED | VQC CI moved to the appendix with the label "descriptive, not budget-matched" |
Impact Check (Step 7 round 1): EXPERIMENT_PLAN.md §0 (configurations explored), §2 E2 (diagnostic added). New code: stats.geometric_difference_fast (matches the original to 1e-11 on a test Gram), stats.bowles_d, FeatureMap/QuantumKernelSearch rot_seed (default unchanged, checked), heisenberg_jacobian, HeisLinearControl. E1 numbers unchanged. No RERUN NEEDED.

## Step 8: E2 encoding and kernel-type ablation
### Pre-step notes
(none)
Built (2026-11-27 13:08): scripts/step08_e2.py, step08_diag2.py, step08_analyze.py; results/e2_*, e2g_*, e2t_*, e2_summary.csv, e2_paired.json, e2_tsweep.csv; figures/e2_ablation.png, e2_tsweep.png, e2_circuits.txt. New code: stats.geometric_difference_fast, stats.bowles_d; FeatureMap rot_seed; heisenberg_jacobian; HeisLinearControl (t_match).
Result: every structural factor within ±0.01 at tuned scale; z-only (no entanglement) is the best quantum kernel (0.9094 vs RBF 0.9079); s = 1 ZZ loses 0.168. Amplitude = poly-2 twin (max |Δ| 1.1e-4). E2g within 0.013 (rot99 −0.0119). VQC without entanglement +0.081 (5 folds). Small-t limit: heis-proj = classical RBF on A·x with bandwidth γ₀·t² (matched within 0.002 at t = 0.05); fixed t = 0.05 gives 0.9112.
Self-correction: Step 7 round 1 row 5 reversed (γ₀ does not cancel t²).
Impact Check (Step 8): EXPERIMENT_PLAN.md §0 grids (PLAN_CHANGELOG 2026-11-27 13:08); E3 reuses E2 arms at n = 10 with the shifted grids; E3 must use the extended C grid when t or s is small (C-edge seen here). E1 unchanged. No RERUN NEEDED for passed steps.
Open: reviewer's answers to reviews/step_08_review_questions.md.

### Round 1 (2026-11-27 13:19): outside review of Step 8 (reviews/step_08_outside_review.md, saved verbatim)
| # | Comment | Point | Decision | Evidence / action |
|---|---|---|---|---|
| 1 | Q1 [FIX] | Reason for "present but unused" is the small-difference (Fubini–Study) expansion, not "constant part dominates" | ACCEPTED, one qualification | Fidelity ≈ exp(−¼ΔᵀFΔ) for small Δ is standard. Qualification: our ZZ map has 2 reps with Hadamards between them, so the "constant part cancels exactly for one rep" argument does not carry over exactly, and F is position-dependent. Tested below rather than asserted |
| 2 | Q1 [IDEA] | Fisher-metric classical control for zz-fid | ACCEPTED (Step 9 side run) | F computed numerically (statevector finite differences) at the training-fold mean and the fold's selected s; SVM on exp(−¼ΔᵀFΔ), same C grid, 15 folds. Predictions recorded first (Revision 6) |
| 3 | Q1 | z-only Wilcoxon p = 0.015 vs CI including 0 | ACCEPTED | Wording: "not significant by the primary test; Wilcoxon nominally < 0.05, ignoring fold overlap" |
| 4 | Q2 | Proposed wording with t = 0.03 to 0.05 and the t = 0.1 sentence | ACCEPTED | Adopted verbatim for the report |
| 5 | Q3 [FIX] | Give +0.007 over headline and +0.003 vs RBF; say it is the best of four on test folds (optimistic) | ACCEPTED | Adopted verbatim |
| 6 | Q4 | Training loss, not gradient norms, separates underfitting from inductive bias | ACCEPTED | Side check in Step 9 (cached loss curves; no new run) |
| 7 | Q4 [IDEA] | CNOT-free VQC with Σwᵢ⟨Zᵢ⟩ is additive in the features, so LogReg level (0.872 vs 0.875) is expected | ACCEPTED (checked) | With product states each ⟨Zᵢ⟩ depends on xᵢ only, so the readout is a sum of per-feature functions. Report sentence adopted |
| 8 | Q5 | Report the rot-seed range, note 1 of 3 excluding 0 is near chance | ACCEPTED | Adopted |
| 9 | Q5 [IDEA] | Rotation seed = random metric AᵀA; control from seed 99's A should drop by ≈ 0.012 | ACCEPTED (Step 9 side run) | Linear control with rot seeds 7, 99, 2026, matched t = 0.1, seed-2026 folds |
| 10 | Q6 [FIX] | Width-scaled grids | ACCEPTED | Rule (fixed before E3): s and t grids × √(10/n); RBF γ grid × 10/n (same distance argument: ‖Δ‖² grows with n); 25 configurations each; n = 10 unchanged so E1/E2 rows are reused exactly |
| 11 | Q6 [FIX] | Shot noise vs signal at small t | ACCEPTED (checked) | Within-feature sd at t = 0.01 is √0.00014 = 0.012; a Pauli estimate from 1000 shots has sd √((1 − ⟨P⟩²)/1000) ≤ 0.032. Ratio table adopted; prediction recorded |
| 12 | Q6 | C up to 10⁶ | REVISED | The E3 quantum arms keep their n = 10 C grids (zz-fid 0.1 to 10³, heis-proj 1 to 10⁴) so that n = 10 reuses E1/E2 exactly, as pre-registered. The edge rule covers any width where C binds. The C-edge problem in Step 8 arose at *fixed* small t, not in tuned arms |
| 13 | Q6 | Large-C runtime | ACCEPTED | Fit time per fold logged; E3 compute measured against the cap |
| 14 | Q6 | n = 2 Heisenberg | ALREADY DECIDED | Gate A (EXPERIMENT_PLAN.md §2 E3): heis-proj runs at n ∈ {4, 6, 8, 10} only; the code raises for n < 3 |
Impact Check (Step 8 round 1): EXPERIMENT_PLAN.md §2 E3 (grid scaling rule). No RERUN NEEDED.

## Step 9: E3 width sweep and concentration
### Pre-step notes
(none)
Built (2026-11-27 14:22): evaluate.TopN (pre-registered top-n rule inside fit); quantum_kernels.fisher_metric, FisherRBFControl; scripts/step09_e3.py, step09_side.py, step09_analyze.py; results/e3_folds.csv, e3_scores.csv, e3_summary.csv, e3_concentration.csv, e3_runtime.csv, e3_grid1_*.csv, step09_vqc_loss_check.json; figures/e3_width.png, e3_runtime.png.
Result: tuned quantum kernels track RBF at every width; default-scale ZZ loses 0.13 to 0.18 at every width, not growing with n though concentration falls 170-fold; 1000 shots cost ≈ 0.03 AUC at n = 10 for both kernels. Fisher control matches zz-fid (+0.0006). VQC entangled underfits (loss 0.545 vs 0.486).
Concentration trend vs accuracy trend: **they do not match** at default scale (step file review question 1); stated plainly in the findings draft.
Impact Check (Step 9): E4 (shots part) can reuse the E3 shots arms at n = 10 (1000 shots done); E4 needs only the 100-shot level, and must tune under noise as E3 did. Budget overrun disclosed (EXPERIMENT_PLAN.md §1). No RERUN NEEDED for passed steps.
Open: reviewer's answers to reviews/step_09_review_questions.md.


### Round 1 (2026-11-27 14:58): outside review of Step 9 (reviews/step_09_outside_review.md, saved verbatim)
| # | Comment | Point | Decision | Evidence / action |
|---|---|---|---|---|
| 1 | Q1 | At s = 1 the ZZ kernel is periodic (pair angle up to ≈ 20 rad wraps), so it fails by aliasing, not flatness; concentration is a symptom | ACCEPTED as a hypothesis, check added | n = 2 is not concentrated (off-diagonal mean 0.30) yet loses 0.134, which fits aliasing. Check in Step 10: mean kernel value against input distance at n = 2, s = 1 (non-monotone = aliasing). H3(b) stays refuted on the flat shortfall from n = 2, not on ρ = 0.40 (5 widths cannot decide) |
| 2 | Q2 [IDEA] | Spectral truncation: exact Gram with eigencomponents λ > 2σ√N kept, SVM on it; if AUC matches the noisy-Gram AUC the shots only destroy small eigen-directions | ACCEPTED | Step 10, all 15 folds, n = 10 zz-fid. Test rows use K_test V_k V_kᵀ (the same truncated feature map). Prediction recorded first (Revision 7). Also the spectrum comparison from the Step 9 positions |
| 3 | Q2 [IDEA] | Report the O(N) vs O(N²) shot count (133×) | ACCEPTED, extended | Training Gram: 319,600 vs 2,400 circuits. Test rows add N_test × N_train = 160,000 vs 600. An equal-total-shots arm is added: fidelity at 7 shots (same total as projected at 1000). Disclosed simplification: each Pauli estimate is drawn independently, whereas one measured shot string gives all 10 qubits at once, so features within a basis are correlated on hardware |
| 4 | Q3 | Two checks for the t-vs-width reversal: linearisation error at n = 4 vs 10, and t·‖A‖ constant across n | ACCEPTED | Both from stored quantities; my within-feature-sd check added. If none holds the report says "unexplained" |
| 5 | Q4 [FIX] | Headline sentence rewritten; add the "37 shots" line | ACCEPTED, one qualification | Numbers verified against results/e3_summary.csv (−0.0343 [−0.0506, −0.0180]; −0.0353 [−0.0549, −0.0158]; shortfall −0.134 to −0.179; tuned |Δ| ≤ 0.0084). Qualification: the heis-proj control matches within 0.002 only where C is not at its edge (Step 8), so the sentence says that |
| 6 | Q5 [FIX] | TR-P1 needs tiers, not disclosure | ACCEPTED | RECOMPUTE ∈ {off, headline, all} (EXPERIMENT_PLAN.md §0). Measured in the workspace: headline tier (E1 RBF + heis-proj, 15 folds) = 3.8 min of fit time; full recompute ≈ 3.5 h. Laptop timing is Step 12. The cause is owned in the disclosure (part of the overrun is diagnostics requested in reviews, including mine). Caches carry a checksum manifest (the config key hashes the package source, so it changes with any code edit; the notebook must not rely on it) |
| 7 | Q5 | Cut E6 and the E4 trainable kernel now | DECLINED, with evidence | The cut list fires when behind schedule. The kit window for Step 10 starts Fri 18:30; this step started at 14:55. Cost: E6 ≈ 2 min, trainable kernel ≈ 10 min measured below, 5 folds. E6 was a standing request from the user. H6(a) cannot mislead: it counts only if RBF ARI > 0.1 (pre-registered). The trainable kernel is the question about the QHack 2021 winners' method that a reader will ask, and its failure is itself a result. They are the first two items cut at Gate C if time is short. E4 shots are cut to the 100-shot level as you said (the 1000-shot rows are re-run only for the clip diagnostics) |
| 8 | Q6 [FIX] | Score the rotation-seed control as refuted, as a hypothesis, since it ran at t = 0.1 | ACCEPTED, retest added | Retest of the classical control at matched t = 0.05 for rot seeds 7, 99, 2026 (seed-2026 folds), about 3 min. Prediction first |
| 9 | Q6 [FIX] | Check shot noise is applied to test-vs-train entries | ALREADY SO | QuantumKernelSearch.test_gram → _gram draws Binomial per test×train entry (fidelity) and noisy Pauli features for test rows (projected, own seed tag). A unit test now proves it (tests/test_shots_test_entries.py) |
| 10 | Q6 | Report non-PSD handling under shots | ACCEPTED | min eigenvalue, number of negative eigenvalues and clipped Frobenius mass per fold, at 100 and 1000 shots |
| 11 | Q6 | Predictions for the 100-shot level | RECORDED | Revision 7 (reviewer's three, plus mine) |
| 12 | Q6 | VQC: use the training-loss comparison with the 0.645 constant line | ACCEPTED | Report item |
| 13 | closing | Put the two confirmed classical controls side by side in one figure | ACCEPTED | figures/controls_side_by_side.png (Step 10) |
Impact Check (Step 9 round 1): EXPERIMENT_PLAN.md §0 (RECOMPUTE tiers), §2 E4 (100-shot level, equal-total arm, spectral check, clip diagnostics), §2 E3 notes; steps/step_10_E4.md v6; steps/step_12_notebook.md (tiers, checksum manifest). No RERUN NEEDED for passed steps.

Correction (2026-11-27 15:56): row 5 above says the headline numbers were "verified against results/e3_summary.csv" as −0.0343 and −0.0353. Those are the Δ against RBF (columns d_rbf), not the shot loss against each kernel's own exact version (columns d_exact: −0.0279 [−0.0437, −0.0120] and −0.0312 [−0.0490, −0.0135]). The reviewer's sentence says "lose about 0.03 AUC", which is the d_exact reading. The report uses d_exact for "loses … from shots" and d_rbf only for "against RBF". Both are in the table of the Step 10 questions file.

## Step 10: E4 (shots, trainable kernel), E6 clustering, diagnostics
### Pre-step notes
Step 9 review decided first (round 1 above); predictions Revision 7 written before any run.
Built (2026-11-27 15:56): qhorizon/trainable.py (AlignmentTrainedZZ); scripts/step10_e4_shots.py, step10_e4_trainable.py, step10_e6.py, step10_checks.py, step10_checks2.py, step10_side.py, step10_analyze.py; tests/test_shots_test_entries.py (47 tests pass, 129 s); results/e4_*.csv, e4t_*.csv, e4_shots_summary.csv, e4_trainable_summary.json, e4_accounting.json, e4_spectral_truncation*.csv, e4_width_checks.csv, e4_linearisation_vs_t.csv, e6_*.csv, step10_checks*.json/log; figures/e4_shots.png, e4_alignment.png, e4_aliasing_n2.png, e6_ari.png, controls_side_by_side.png.
Edge rule applied: zz-fid shots100 (C = 0.1 bottom in 12/15), heis-proj shots100 (C = 1 bottom in 14/15), zz-fid shots7 (C = 0.1 in 15/15): C grid one step down; AUC unchanged to 0.0001 to 0.0006 (grid-1 rows kept; shots7 still at C = 0.01 in 8/15: cap, reported as a bound). Rotation-seed control at t = 0.05: C = 1e4 in 5/5 folds, one shift up (10 to 1e5): still at the edge in 5/5, 4/5, 2/5 folds (cap, bound).
Result: 100 shots cost zz-fid −0.040 and heis-proj −0.045 against their exact versions (1000 shots: −0.028, −0.031); 100 vs 1000 not significant. At equal total shots the projected kernel is better by 0.041 [0.015, 0.066] (fidelity at 7 shots vs projected at 1000) and by 0.031 [0.013, 0.048] (fidelity at 1000 vs projected at 133,000). Spectral check confirms the small-eigen-direction mechanism, with a decomposition (forced move to coarser kernel 0.020 + residual noise 0.0075). Trained kernel: +0.0004 [−0.0155, +0.0163] vs fixed (5 folds). E6: every method ARI ≈ 0.
Impact Check (Step 10): headline sentence for E4 changes to d_exact numbers (above); H3(e) criterion (37 shots) stays reported with the spectral explanation; compute total updated (EXPERIMENT_PLAN.md §1); E1 to E3 unchanged. No RERUN NEEDED for passed steps.
Open: reviewer's answers to reviews/step_10_review_questions.md.

### Round 1 (2026-11-27 17:04): outside review of Step 10 (reviews/step_10_outside_review.md, saved verbatim)
| # | Comment | Point | Decision | Evidence / action |
|---|---|---|---|---|
| 1 | Q1 [FIX] | Shot finding worded as "noise limits how fine a kernel can be"; retreat ≈ 70% of the loss | ACCEPTED | 0.020 / 0.028 = 71% (results/e4_spectral_truncation.csv, e4_shots_summary.csv). Adopted in FINDINGS.md F4 |
| 2 | Q2 | Claim limited to quantum kernels, three qualifiers, exact RBF beats both under shots | ACCEPTED, one change | Qualifiers adopted. The randomized-measurement scaling is "from memory" in the review; FINDINGS.md says only "against compute-uncompute; other estimators untested". The literature claim is checked with a source in Step 13 before it appears in the report. "Cheapest quantum kernel is also the one closest to classical" adopted |
| 3 | Q3 | Confirm C choice, step count/lr, class rescaling | CONFIRMED, all three | (i) C: inner CV on the trained kernel (trainable.py: QuantumKernelSearch with W, scale fixed, C over the grid). (ii) 30 steps, lr 0.05 written into EXPERIMENT_PLAN.md §2 E4 at Gate A (04:44) and never changed; there was no planning run on experiment rows (the 30 s estimate was the Step 3 benchmark on dev rows). (iii) class rescaling uses the 150-row subsample's own class counts |
| 4 | Q3 [FIX] | Wording with the power limit and the "training narrowed the kernel" link | ACCEPTED | Adopted in F5. The narrowing (off-diagonal 0.82 → 0.64) is a measured fact; "a trained kernel would cost more shots" is labelled an inference (not measured) |
| 5 | Q4 | E6: one line under limitations, table in the appendix | ACCEPTED | Pre-registered, so reported |
| 6 | Q5 [IDEA] | Check RBF selections at small n first | ACCEPTED, done (no run) | RBF γ in n = 10-equivalent units: n = 4 chose its widest value (0.001, the shifted bottom edge) in 9/15 folds, so at n = 4 the data also want a wide kernel. At n = 6 and 8 RBF sits mid-grid (0.01 in 9/15 and 7/15), yet heis-proj stays at its bottom t edge (15/15, 13/15). The data explanation covers n = 4 only. Reported: "at n = 4 the data want a wide kernel (RBF agrees); at n = 6, 8 unexplained; optimum at or below the grid edge". No extended-grid run |
| 7 | Q6 | Rot-seed: refuted at 0.1, inconclusive at 0.05; limitation sentence on C-bound results | ACCEPTED | Adopted |
| 8 | Q7 [FIX] | Shot sentence with reference, mechanism, qualifiers | ACCEPTED | Adopted verbatim in F4 |
| 9 | Q8.1 [FIX] | Scoring table for every pre-registered prediction, both authors | ACCEPTED | FINDINGS.md §3 (agent, reviewer and development-set predictions, as written) |
| 10 | Q8.2 [FIX] | Every Δ names its comparator and traces to a CSV row | ACCEPTED, automated | scripts/step11_findings_numbers.py writes results/findings_numbers.csv (key, value, comparator, source file, selector); every number in FINDINGS.md §1–2 is a key there, and a test checks each value against the CSV |
| 11 | Q8.3 | Multiple comparisons | ACCEPTED | One sentence in FINDINGS.md §5 naming the two borderline intervals |
| 12 | Q8.4 | Limitations list | ACCEPTED | FINDINGS.md §5 |
| 13 | Q8.5 | Three report figures | ACCEPTED | E1 paired AUCs, controls side by side, AUC vs total shots; width panel to slides/appendix (Step 13) |
| 14 | Q8.6 | Freeze at Gate C without new experiments | ACCEPTED with one exception | The Step 11 spec requires one extra unseen outer seed on E1 to E4 (stability, not a new question). Run on the conclusion-bearing arms only (seed 2029, 5 folds, final grids, ≈ 25 min, flip criteria fixed first in PREDICTIONS.md Revision 8). Trainable kernel not repeated. Nothing else new |
Impact Check (Step 10 round 1): FINDINGS.md wording; Step 13 figure choice and a sourced statement on randomized-measurement estimators. No RERUN NEEDED.

## Step 11: stability, findings, Gate C
Built (2026-11-27 17:26): scripts/step11_stability.py, step11_findings_numbers.py, render_findings.py, make_manifest.py; report/FINDINGS.tmpl.md → FINDINGS.md; results/s11_*.csv, s11_stability.csv, findings_numbers.csv (222 keys), MANIFEST.sha256; tests/test_findings_numbers.py.
Result: 0 of 20 conclusions flip on seed 2029. Scoreboard 74 predictions.
Impact Check (Step 11): Step 12 notebook reads findings_numbers.csv and checks the manifest for RECOMPUTE = off; Step 13 report quotes FINDINGS.md only. No RERUN NEEDED.
Open: reviewer's answers to reviews/step_11_review_questions.md; tag results-frozen after PASS.

## Step 12: notebook and README
No outside review yet. Questions: `reviews/step_12_review_questions.md`; positions: `reviews/step_12_positions.md`. Workspace timings: off 5 s, headline 247 s; judging-laptop timings pending (Step 15).

## Step 13: report
No outside review yet. Questions: `reviews/step_13_review_questions.md`; positions: `reviews/step_13_positions.md`. Report 4 pages, every number traced by test.

## Step 13 round 1: outside review (verbatim in reviews/step_13_outside_review.md)
| # | Comment | Decision | Evidence |
|---|---|---|---|
| 1 | Q1.1 [FIX] controls wording | ACCEPTED WITH CHANGES | Checked qhorizon/quantum_kernels.py: heisenberg_jacobian is a finite-difference Jacobian of the circuit's features (reviewer right), but fisher_metric is also computed from the statevector by finite differences (h = 1e-4), not analytically. New wording: both control metrics are read once from the circuit; t ≤ 0.05 scope and the t = 0.1 gap (+0.0086 [+0.0003, +0.0168]) stated. |
| 2 | Q1.1 Gram parenthetical | ACCEPTED | H2(f) compared the angle Gram with RBF (Confirmed in FINDINGS §4). Now: Gram compared for angle and ZZ; heis-proj by AUC only. |
| 3 | Q1.2 [FIX] E2 heading | ACCEPTED | 'Tuned quantum kernels match classical Gaussian controls'. |
| 4 | Q1.3 [FIX] 'entanglement does not' | ACCEPTED | VQC: removing entanglement +0.081 [+0.051, +0.111]; reviewer wording used, with 'matched' in place of 'acts as'. |
| 5 | Q1.4 [FIX] cost comparator | ACCEPTED | Equal-total results −0.041 and −0.031 (e4_accounting.json) support '0.03 to 0.04'. |
| 6 | Q1.5 margin disclosure | ACCEPTED | PREDICTIONS.md l.23: margin set after Phase B. Smallest supported margin 0.0147 → 'down to ±0.015'. |
| 7 | Q2 [FIX] name the outside reviewer as an AI | ACCEPTED | True per the reviewer's own statement; TR-C4. Build agent named with models (Opus 5.5 and Sonnet 5.5). |
| 8 | Q2 'Kareem holding a veto' | DECLINED | PROJECT_BRIEF §2: the agent's decisions are final; the only joint decision is the dataset. Report says that. |
| 9 | Q2 Kareem statements | ACCEPTED WITH CHANGES | 'commissioned and approved the build protocol'; 'relayed the outside reviews'; laptop timing kept (measured Fri 27 Nov, 8.7 s / 340.7 s). Kareem must confirm before submission. |
| 10 | Q2 credit the papers | ACCEPTED | REVIEWER_NOTES Step 2: Kareem supplied 2403.07059 and 2607.01197; Yu et al. added to references. |
| 11 | Q3 rotation seed | ACCEPTED | −0.012 [−0.023, −0.001] and +0.003 [−0.011, +0.016], 5 folds, at the headline t; findings_numbers e2.d.heisproj_rot*. |
| 12 | Q3 scoreboard blind/seen split | PARTLY ACCEPTED | All four counts added (45/21/4/4). Blind split declined: PREDICTIONS.md l.50 defines blindness per hypothesis part, which does not map one-to-one onto the 74 scored rows; a split now would be a post-hoc classification. |
| 13 | Q3 stability wording | ACCEPTED | 're-partition into new folds ... not a replication on new rows'. |
| 14 | Q3 concentration sentence | ACCEPTED | Already present; now with 0.30 → 0.0018 and 0.13. |
| 15 | Q3 reference rows descriptive | ACCEPTED | In the Table 1 caption. |
| 16 | Q3 drop ROC inset / shorten VQC | DECLINED / ACCEPTED | Two-column LaTeX layout fits 4 pages with the inset; TPR at FPR 0.05 added to the text anyway. VQC passage is two sentences. |
| 17 | Format | USER | Report rebuilt as academic LaTeX (article, 11 pt, two-column, letter); user instruction overrides the earlier document style. |

## Step 11 round 2: Gate C review (repeat)
| # | Comment | Decision | Evidence |
|---|---|---|---|
| 1 | Q1 [FIX] controls sentence in §1 | ACCEPTED WITH CHANGES | t = 0.1 gap +0.0086 [+0.0003, +0.0168] confirmed (findings_numbers ctl.d.heislin_vs_heisproj_t01). Both control metrics are read from the circuit (fisher_metric and heisenberg_jacobian are finite differences), so §1 says that rather than 'no circuit'. |
| 2 | Q1 keep the 133x comparator | ACCEPTED | §1 now says 'than compute-uncompute fidelity estimation; exact RBF needs no shots and beats both'. |
| 3 | Q2 four explanations | NO CHANGE NEEDED | FINDINGS §2 already states all four (H2, H3, H4 mechanism bullets). |
| 4 | Q3 [FIX] strict scoring rule | ACCEPTED | The point-estimate rule was decided at scoring time (PREDICTIONS outcome tables), not pre-registered, so the strict rule is primary. Nine Confirmed → Inconclusive: H2(g), H2(h), H4(a), H4(h), D7(d) (+0.0041 [−0.0029, +0.0111], computed from e2t_folds.csv), D8(b), D9, Rev. H1 ZZ, Rev. H2 ring. Tally 36/21/13/4; lenient 45/21/4/4 shown beside it. PREDICTIONS Revision 9. |
| 5 | Q3 [FIX] blind/seen split | ACCEPTED (reconsidered) | New to me: PREDICTIONS.md already contains a pre-E1 classification (the 'Blind or nearly blind' line and the pilot-evidence table), so the split does not need a post-hoc judgement. Blind 19: 8/6/4/1. Seen 9: 6/2/0/1. 46 unclassified. |
| 6 | Q4 z-only direction | ACCEPTED | Wilcoxon p = 0.015 verified in results/e2_paired.json (nominal); sentence added to §1 with 'not claimed as significant'. |
| 7 | Q4 [FIX] seed 2029 = re-partition | ACCEPTED | §3 retitled; §6 lists the missing replication on new rows (17,020 unused MAGIC rows). |
| 8 | Q5 Gate C | PASS | Applied before any freeze (no results-frozen tag yet). findings_numbers.csv and the manifest are unchanged; render test passes. |

## Step 14: slides
No outside review yet. Questions: `reviews/step_14_review_questions.md`; positions: `reviews/step_14_positions.md`.

## Gate D (Step 15): independent audit, 0 BLOCKER, 12 MINOR (reviews/gate_D_findings.md)
| ID | Finding | Decision | Evidence |
|---|---|---|---|
| M1 | Encoding claim too broad | FIXED | '10-qubit encoding'; amplitude (4 qubits) −0.033 vs RBF stated in FINDINGS §1, report §4.2 and Table 1, slide 6, Q&A |
| M2 | Uncited references | FIXED | Hubregtsen cited at alignment, Durchmusterung in §1, tools in §3 |
| M3 | No 'what we learned' heading; no code-credit sentence | FIXED | Headings renamed to the rubric's words before the audit copy finished; code-credit sentence added in §3 |
| M4 | No repository URL | OPEN | Needs the GitHub link from the team member |
| M5 | Exact Python version | FIXED | README states 3.11.15 / 3.11.18 |
| M6 | Runtime claims disagree | FIXED | README and notebook say under 10 s |
| M7 | README placeholders | FIXED | Placeholders replaced with 'not recorded' |
| M8 | starter/ described as notebooks | FIXED | Repo map says placeholder |
| M9 | Misleading skip message | FIXED | Notebook message corrected and re-executed |
| M10 | all tier 4.8 h vs TR-P1 | NO CHANGE | Own requirement, disclosed in README and DECISIONS; headline tier covers reproducibility |
| M11 | 'fold by fold within a thousandth' | FIXED | 'on average within a thousandth' in script and slide notes |
| M12 | '74 predictions before seeing results' | FIXED | 'each before its result' in script and slide 4 |
