# Submission checklist (Step 15, Gate D)

Deadline: Sat 28 Nov 2026, 23:59 Cairo (internal target 20:00). Submission link: not yet published in the problem statement ("[to be added]").

| # | Item | Where | Status |
|---|---|---|---|
| 1 | Code: runnable repository with README | this repository (push to GitHub or zip it) | ready; Gate D: 0 BLOCKER, 11 of 12 MINOR fixed (`reviews/gate_D_findings.md`) |
| 2 | Report PDF, max 4 pages | `report/report.pdf` | ready (4 pages) |
| 3 | Slides for the 5-minute talk | Claude Slides deck (export: Share › Export › PowerPoint or PDF) and `slides/SCRIPT_AND_QA.md` | ready; export the deck to `slides/` before submitting |
| 4 | Notebook Run All ≤ 15 min on the judging laptop | `notebooks/main.ipynb` | measured 8.7 s (off), 341 s (headline) |
| 5 | Python version pinned | README, `.python-version`, `environment.yml` | 3.11 |
| 6 | Dataset source cited | README, report §2 | done |
| 7 | Code credits and AI use | README, report §6 | done |
| 9 | Repository URL in the report title block | `scripts/build_report.py` | send the GitHub link and I add it (Gate D M4) |
| 8 | Who did what | report §6 | Kareem to confirm the four statements before submitting |

## Your commands (repo folder)
```
git add -A
git commit -m "Step 15: Gate D fixes, submission"
git tag results-frozen        # if not done yet
git tag submission-v1
git push --tags origin HEAD    # if the repository is on GitHub
```
Before submitting: open `report/report.pdf` and read it once (you approve the final wording); export the slide deck; rehearse the script with a timer.
