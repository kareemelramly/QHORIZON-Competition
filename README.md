# Q//Horizon 2026: quantum kernel and VQC classifiers vs classical models

Status: Step 0 (scaffold). Full README written in Step 12.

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

## Preprocessing note
The pipeline is median impute → quantile transform → rescale to [0, π], fitted on training rows only. MAGIC has no missing values, so the median imputer never changes anything; it is kept so the pipeline is safe for other data.

## Repo map
- `PROJECT_BRIEF.md`: competition rules, authority, protocols, schedule, cut list, toolchain.
- `steps/`: one file per build step; `DECISIONS.md`, `REVIEWER_NOTES.md`, `PLAN_CHANGELOG.md`: state logs.
- `qhorizon/`: package. `tests/`, `notebooks/`, `results/`, `figures/`, `report/`, `slides/`.
- `starter/`: course notebooks, reference only. `inputs/`: competition PDF, technical requirements, agent kit, prior-session decisions report.

## AI use
Built by an AI agent (Claude, Anthropic) following `inputs/QHORIZON_AGENT_KIT_v3.md`; the team reviews every step. Details in the report.
