# Q//Horizon 2026: quantum kernel and VQC classifiers vs classical models

Status: Step 6 (working baseline). Full README written in Step 12.

## Setup
Python 3.11 (see `.python-version`; the same pins also pass on 3.13). Windows + conda, one command from an Anaconda Prompt: `scripts\setup_env.bat` (creates env `qhorizon`, installs, tests, registers the Jupyter kernel `qhorizon`, runs the compatibility check). Or `conda env create -f environment.yml`. Manual route:

```
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -c "import qhorizon"
python -m pytest -q
python scripts/compat_check.py     # Step 0 compatibility check; writes results/compat_check_<host>.json
```

## Run (exact commands, from the repo folder, environment `qhorizon` active)
```
python -m pytest -q                                   # 45 tests, about 2.5 min
python scripts/step04_classical.py                    # classical baselines (cached in results/e1_*.csv; add --recompute to rerun)
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=qhorizon notebooks/00_smoke_run.ipynb   # about 1.5 min
```
Or open `notebooks/00_smoke_run.ipynb` in Jupyter, select the kernel "Python 3.11 (qhorizon)", and run Restart & Run All.
Measured in the agent workspace (Intel Xeon 2.30 GHz, 2 cores): smoke notebook 83 s. Run simulator jobs one at a time (two at once on 2 cores slowed a VQC epoch 30-fold).

## Preprocessing note
The pipeline is median impute → quantile transform → rescale to [0, π], fitted on training rows only. MAGIC has no missing values, so the median imputer never changes anything; it is kept so the pipeline is safe for other data.

## Repo map
- `PROJECT_BRIEF.md`: competition rules, authority, protocols, schedule, cut list, toolchain.
- `steps/`: one file per build step; `DECISIONS.md`, `REVIEWER_NOTES.md`, `PLAN_CHANGELOG.md`: state logs.
- `qhorizon/`: package. `tests/`, `notebooks/`, `results/`, `figures/`, `report/`, `slides/`.
- `starter/`: course notebooks, reference only. `inputs/`: competition PDF, technical requirements, agent kit, prior-session decisions report.

## AI use
Built by an AI agent (Claude, Anthropic) following `inputs/QHORIZON_AGENT_KIT_v3.md`; the team reviews every step. Details in the report.
