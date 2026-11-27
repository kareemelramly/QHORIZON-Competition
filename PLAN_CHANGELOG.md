# Plan Changelog

| Timestamp | Triggered by step | Decision ref | File | Old → New (short) |
|---|---|---|---|---|
| 2026-11-26 22:35 | 0 | DECISIONS Step 0 row 2 | PROJECT_BRIEF.md §10 | added Step 0 workspace rerun numbers; laptop rerun marked PENDING |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 row 1 | requirements.txt, .python-version, compat_check.py, setup_env.bat | py3.13, numpy 2.5.3, scipy 1.18.1 → py3.11, numpy 2.4.6, scipy 1.17.1; + ipykernel |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 rows 1, 7 | PROJECT_BRIEF.md §10 | 3.11 verification evidence; precise PennyLane reason |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 row 4 | steps/step_01_dataset.md v1→v2 | + mandatory gap criterion, reviewer shortlist, probe quantum score |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 row 5 | steps/step_02_question.md v1→v2 | + primary comparison, TOST margin, results-seen section |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 row 3 | steps/step_05_quantum.md v1→v2 | ⟨Z0⟩ readout → Σ wᵢ⟨Zᵢ⟩ + b; + no-ignored-feature test |
| 2026-11-26 22:55 | 0 (round 2) | Outside reviewer Q4 | steps/step_08_E2.md v1→v2 | + specs depth is a logical lower bound |
| 2026-11-26 22:55 | 0 (round 2) | DECISIONS 22:55 row 2 | steps/step_12_notebook.md v1→v2 | + laptop timing, environment.yml, named kernel |
| 2026-11-26 22:55 | 0 (round 2) | Outside reviewer Q1 | steps/step_13_report.md v1→v2 | who-did-what separates reviewer and agent |
| 2026-11-26 22:55 | 0 (round 2) | Outside reviewer Q1 | steps/step_14_slides.md v1→v2 | + derivation checklist |
| 2026-11-26 23:00 | 0 (round 2) | DECISIONS 2026-11-26 23:00 | steps/step_10_E4.md v1→v2 | part 3 depolarizing CUT; + part 4 E6 clustering |
| 2026-11-26 23:00 | 0 (round 2) | DECISIONS 2026-11-26 23:00 | steps/step_02_question.md v2→v3 | + optional E6 hypothesis |
| 2026-11-26 23:00 | 0 (round 2) | DECISIONS 2026-11-26 23:00 | steps/step_03_plan.md v1→v2 | + E6 in plan |
| 2026-11-26 23:00 | 0 (round 2) | DECISIONS 2026-11-26 23:00 | PROJECT_BRIEF.md §7, §8, §10.5 | Step 10 window label; cut item 2 marked CUT, E6 cut position; notebook 10 idea adopted for E6 |
| 2026-11-26 23:30 | 1 | Reviewer request 'full questions separately then answers' | PROJECT_BRIEF.md §4 E1 | + per-step questions file and positions file |
| 2026-11-27 03:34 | 1 | DECISIONS 03:34 rows 2, 4 | steps/step_03_plan.md v2→v3 | + MAGIC constraints from Phase B |
| 2026-11-27 03:34 | 1 | Phase B VQC timing | steps/step_05_quantum.md v2→v3 | + 10-qubit loss-decrease test |
| 2026-11-27 03:34 | 1 | DECISIONS 03:34 row 2 | steps/step_09_E3.md v1→v2 | sweep reaches native 10 |
| 2026-11-27 03:40 | 2 | DECISIONS 03:40 row 2 | steps/step_07_E1.md v1→v2 | quantum vs best classical Wilcoxon → pre-registered ZZ vs RBF TOST primary; Wilcoxon secondary |
| 2026-11-27 03:40 | 2 | DECISIONS 03:40 row 3; audit | steps/step_03_plan.md v3→v4 | + pool definition, skew transform decision, feature order |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 rows 1-2 | steps/step_05_quantum.md v3→v4 | + Heisenberg encoding, projected kernel, tests |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 rows 2-3, 6 | steps/step_07_E1.md v2→v3 | ZZ vs RBF → heis-proj vs RBF; CI primary; LogReg/KNN out |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 row 2 | steps/step_08_E2.md v2→v3 | factors encoding × kernel type; diagnostics |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 rows 2, 7 | steps/step_09_E3.md v2→v3 | models and feature order |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 row 2 | steps/step_10_E4.md v2→v3 | shots for projected kernel |
| 2026-11-27 04:17 | 2 | DECISIONS 04:17 rows 2, 4 | steps/step_14_slides.md v3→v4 | + two must-have answers |
| 2026-11-27 04:22 | 2 | Outside review r2 | steps/step_05_quantum.md v4→v5 | 11-qubit guard covers heisenberg |
| 2026-11-27 04:22 | 2 | DECISIONS 04:22 rows 4-5 | steps/step_07_E1.md v3→v4 | + VQC fixed-settings row, pooled TPR, pAUC, reference rows |
| 2026-11-27 04:22 | 2 | Outside review r2 | steps/step_08_E2.md v3→v4 | + product-projected twin; pool repeat of zz-fixedpair |
| 2026-11-27 04:22 | 2 | Outside review r2 | steps/step_09_E3.md v3→v4 | + shot-matched concentration comparison |
| 2026-11-27 04:22 | 2 | Outside review r2 | steps/step_14_slides.md v4→v5 | + SWAP plain-language line |
| 2026-11-27 04:36 | 3 | DECISIONS 04:36 | steps/step_04_harness.md v1→v2 | generic k-feature harness → MAGIC pool, quantile pipeline, sorted-file tests, no ceiling |
| 2026-11-27 04:36 | 3 | DECISIONS 04:36 | steps/step_05_quantum.md v5→v6 | + E2-E4 encodings; VQC fixed settings |
| 2026-11-27 04:36 | 3 | DECISIONS 04:36 | steps/step_06_smoke.md v1→v2 | ZZ 4q + VQC 4q → RBF, heis-proj 10q, VQC 10q |
| 2026-11-27 04:36 | 3 | DECISIONS 04:36 | steps/step_10_E4.md v3→v4 | trainable kernel: 5 folds, random subsample |
| 2026-11-27 04:36 | 3 | DECISIONS 04:36 row 6 | PROJECT_BRIEF.md §8 | item 3 'VQC tuning' → 'VQC reference row' |
| 2026-11-27 04:44 | 3 (Gate A) | Gate A review | EXPERIMENT_PLAN.md | E2 reference arms, amplitude → test, E3 factorial and n ≥ 4 for heis, E4 framing and budgets, gamma positive, cut order |
| 2026-11-27 04:44 | 3 (Gate A) | Gate A review | PROJECT_BRIEF.md §8 | cut list reordered; VQC shrink-only |
| 2026-11-27 04:44 | 3 (Gate A) | Gate A review | steps/step_04 v2→v3, step_07 v4→v5, step_08 v4→v5, step_09 v4→v5, step_10 v4→v5 | as in DECISIONS |
| 2026-11-27 04:54 | 4 | DECISIONS 2026-11-27 04:54 row 2 | EXPERIMENT_PLAN.md §0 | RBF γ grid {0.03 … 3} → {0.003 … 0.3}; + edge rule for all models |
| 2026-11-27 05:14 | 4 | DECISIONS 2026-11-27 05:14 rows 1, 4 | EXPERIMENT_PLAN.md §0 | edge rule: all parameters, one shift cap, logged; threshold metrics labelled / matched FPR |
| 2026-11-27 05:27 | 5 | DECISIONS rows 2-3 | EXPERIMENT_PLAN.md §2 | + E2g; + geometric difference |
| 2026-11-27 05:27 | 5 | DECISIONS rows 2-3 | steps/step_07_E1.md, steps/step_08_E2.md | + geometric difference; + E2g |
| 2026-11-27 05:52 | 6 | Gate B + outside review | EXPERIMENT_PLAN.md §0 | gamma rate wording; VQC trains on all 800 rows + budget disclosure + settings check; scope of 'training rows only'; KNN note; shot seeds; cache key |
| 2026-11-27 11:04 | 7 | DECISIONS 2026-11-27 11:04 rows 1-4 | EXPERIMENT_PLAN.md §0, steps/step_07_E1.md, qhorizon/quantum_kernels.py | heis t grid and heis-proj C grid shifted by the edge rule; scale of the shared t grid for heis-fid |
| 2026-11-27 11:18 | 8 | REVIEWER_NOTES Step 7 round 1 | EXPERIMENT_PLAN.md §0, §2 E2 | configurations explored disclosed; t-sweep + linear control diagnostic |
| 2026-11-27 13:08 | 8 | DECISIONS 2026-11-27 13:08 rows 1-2 | EXPERIMENT_PLAN.md §0, qhorizon/quantum_kernels.py | angle-fid/prod-proj s grid {0.15…1.5}; zz-ring C grid {1…10⁴}; heis-fid fixed-t sweep; D8 follow-up |
| 2026-11-27 13:19 | 9 | REVIEWER_NOTES Step 8 round 1 | EXPERIMENT_PLAN.md §2 E3 | width-scaled grids; shots arms |
| 2026-11-27 14:22 | 9 | DECISIONS 2026-11-27 14:22 row 1 | scripts/step09_e3.py (grid shifts), EXPERIMENT_PLAN.md §1 budget | E3 edge-rule shifts; compute total disclosed |
| 2026-11-27 14:58 | 10 | REVIEWER_NOTES Step 9 round 1 rows 2-4, 6, 8-10 | EXPERIMENT_PLAN.md §0, §2 E4 | RECOMPUTE tiers; E4 shots cut to the 100-shot level + equal-total arm + spectral check + clip diagnostics; rot-seed retest at t = 0.05 |
| 2026-11-27 14:58 | 10 | REVIEWER_NOTES Step 9 round 1 | steps/step_10_E4.md v5→v6, steps/step_12_notebook.md | tiers and checksum manifest for the notebook; E4 scope as above |
| 2026-11-27 15:56 | 10 | Step 10 results | EXPERIMENT_PLAN.md §1 budget | Step 10 compute ≈ 55 min (E4 shots 24, trainable kernel 21 (finite-difference gradients, plan said 2.5), E6 1, diagnostics and rot-seed retest 9); cumulative ≈ 4.4 h |
| 2026-11-27 17:26 | 11 | DECISIONS 2026-11-27 17:26 rows 1-2 | FINDINGS.md (now rendered), report/FINDINGS.tmpl.md, results/MANIFEST.sha256, scripts/step11_*.py, render_findings.py, make_manifest.py | Gate C artefacts; Step 11 compute 23 min (cumulative ≈ 4.8 h) |
| 2026-11-27 17:52 | 12 | DECISIONS 2026-11-27 17:52 rows 1-2 | notebooks/main.ipynb, scripts/build_main_notebook.py, README.md, tests/test_main_notebook.py | Notebook, tiers, README. Measured in the workspace: off 5 s, headline 247 s (max AUC diff 1.1e-16). Judging-laptop timing not yet measured |
| 2026-11-27 23:19 | 13 | DECISIONS 2026-11-27 23:19 | report/report.pdf, scripts/build_report.py, scripts/check_report_numbers.py, tests/test_report.py, figures/controls_side_by_side.png (titles wrapped; data unchanged, manifest OK) | Report, 4 pages |
| 2026-11-27 23:30 | 13 | REVIEWER_NOTES Step 13 round 1 | report/report.tex, report/report.pdf, scripts/build_report.py, tests/test_report.py | LaTeX report, review applied |
| 2026-11-27 23:45 | 14 | DECISIONS 2026-11-27 23:45 | slides/SCRIPT_AND_QA.md, deck artifact | Slides and script |
| 2026-11-28 00:08 | 15 | REVIEWER_NOTES Gate D | README.md, report, FINDINGS.md, notebook, slides, SCRIPT_AND_QA.md | Gate D minor fixes |
