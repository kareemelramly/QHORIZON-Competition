# Q//Horizon 2026: do quantum kernels and VQC classifiers beat a tuned classical model on MAGIC?

**Result in one paragraph.** On the MAGIC gamma-telescope data (1000-row sample, 10 features, 10 simulated qubits), no quantum model beat a tuned classical RBF SVM. The headline quantum kernel (Heisenberg encoding, projected kernel) is equivalent to RBF within ±0.02 ROC-AUC (difference −0.0041, 90% corrected CI [−0.0147, +0.0064], 15 paired folds). Two classical controls with no circuit reproduce the quantum kernels. Quantum kernels lose at default scale and under finite shots (about 0.03 AUC at 1000 shots). Their one design gain is cost: the projected kernel needs about 133 times fewer training circuits than a fidelity kernel. A 10-qubit VQC is 0.12 AUC behind. Full write-up: `FINDINGS.md`; every number in it traces to `results/findings_numbers.csv`.

## What to open first
`notebooks/main.ipynb`: a tutorial that runs in about a minute on cached results and walks through question, data, design, E1 to E4 and E6, findings. Kernel: "Python 3.11 (qhorizon)".

## Setup
Python **3.11** is required (pinned in `.python-version` and `environment.yml`; the notebook asserts it). Windows with conda, from an Anaconda Prompt in the repo folder:
```
scripts\setup_env.bat
```
This creates env `qhorizon`, installs `requirements.txt` (pins verified in Step 0), runs the tests, registers the Jupyter kernel `qhorizon`, and runs the compatibility check. Equivalent by hand:
```
conda env create -f environment.yml      # then: conda activate qhorizon
python -m ipykernel install --user --name qhorizon --display-name "Python 3.11 (qhorizon)"
python -m pytest -q
```
No Qiskit, no GPU, no internet at run time (the MAGIC file is in `data/raw/` and SHA-256 checked on load).

## Run
```
jupyter lab notebooks/main.ipynb                        # Kernel > Restart & Run All (about 1 min)
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.kernel_name=qhorizon --inplace notebooks/main.ipynb
python -m pytest -q                                      # 54 tests, about 2 min
python scripts/make_manifest.py --check                  # cached results still match the frozen checksums
```
**RECOMPUTE tiers** (environment variable `QH_RECOMPUTE`, set before starting Jupyter; Windows: `set QH_RECOMPUTE=headline`):

| tier | what runs | time (agent workspace, 2 cores) |
|---|---|---|
| `off` (default) | reads `results/`, checks `results/MANIFEST.sha256` | about 5 s |
| `headline` | refits tuned RBF and heis-proj on all 15 outer folds into scratch files `results/nb_headline_*`, compares to the frozen folds fold by fold | 247 s; reproduces frozen AUCs to 1e-16 |
| `all` | reruns every experiment script into the frozen files | about 4.8 h; not for judging |

The smoke notebook (`notebooks/00_smoke_run.ipynb`, every model at default settings on 5 folds, about 83 s) is a separate optional check and writes `results/smoke_rerun_*`.

**Measured on:** agent workspace, Intel Xeon 2.30 GHz, 2 cores, CPU only. Timing on the judging laptop: *to be filled in at Step 15 (not yet measured)*.

## Data
MAGIC Gamma Telescope, UCI dataset 159 (Bock et al. 2004), obtained through PMLB (Romano et al. 2021), pinned to commit `7c1f4bdc00136dc2e55c87fa6b8ba6e8af6d1a68`, file `datasets/magic/magic.tsv.gz`, SHA-256 `c823ea26d676538f9194d41f290798ff2f3fe59255c340418fd9439d8fc9c07f`. Label gamma (signal) = 1. Selection rationale: `DATASET_SELECTION.md`.

## Protocol in brief
Fixed 1000-row sample (seed 2026) disjoint from the rows used for early design choices. Preprocessing (median impute, quantile transform, rescale to [0, π]) is fitted on training rows only. 5-fold stratified CV × seeds 2026 to 2028 = 15 paired outer folds; inner 5-fold CV tunes hyperparameters; ROC-AUC primary. Differences are paired and reported with Nadeau-Bengio corrected 90% CIs; equivalence margin ±0.02. One extra unseen seed (2029) was run before freezing and flipped none of 20 checks. The MAGIC median imputer never changes anything (no missing values); it is kept for safety.

## Repo map
- `notebooks/main.ipynb`: the judges' notebook (built by `scripts/build_main_notebook.py`). `00_smoke_run.ipynb`: smoke check.
- `qhorizon/`: package (`data`, `preprocess`, `classical`, `quantum_kernels`, `trainable`, `vqc`, `evaluate`, `stats`).
- `scripts/`: one script per experiment step (`step07_e1.py` to `step11_*`), analysis, `make_manifest.py`, `render_findings.py`.
- `results/`: frozen CSV/JSON outputs, `MANIFEST.sha256`, `findings_numbers.csv`. `figures/`: all plots.
- `FINDINGS.md` (rendered from `report/FINDINGS.tmpl.md`; edit the template), `PREDICTIONS.md` (hypotheses and scoreboard, written before results), `DECISIONS.md`, `REVIEWER_NOTES.md`, `PLAN_CHANGELOG.md`, `EXPERIMENT_PLAN.md`, `PROJECT_BRIEF.md`.
- `steps/`, `reviews/`: build protocol and the outside-reviewer exchange (verbatim). `tests/`: 54 tests. `starter/`, `inputs/`: course notebooks and competition documents (reference only).

## Starter material and framework
The starter notebooks (QML course series) target Qiskit 0.x, Qiskit Aqua and D-Wave Ocean on Python 3.7. Their imports (`execute`, `Aer`, `qiskit.aqua`, `cu1`/`cu3`) fail on current Qiskit, and porting them would add nothing to a kernel and VQC study. We therefore use **PennyLane** (`default.qubit` for kernels, `lightning.qubit` with adjoint differentiation for the VQC). This is a reason not to port old notebooks, not an objection to modern Qiskit. Starter techniques used: notebook 11 (kernel-method framing; the amplitude-encoded interference kernel as an E2 control with a polynomial classical twin), 02 (Born-rule shot model and the K(1−K)/shots variance), 03 (depolarising-noise algebra, checked numerically), 05 (depth and two-qubit gate counts), 07 (hybrid training loop behind the VQC), 10 (similarity-graph clustering, used in E6 as spectral clustering on the Gram matrix). Not used: starter preprocessing (notebook 09 fits its scaler on test data) and annealing, thermal sampling, QPE and HHL (out of scope at 10 qubits).

## Code credits
Own code except where a method is cited in the source: Heisenberg-ring encoding and the projected kernel with γ = 1/(Var(φ)·dim φ) follow Huang et al. 2021 (Nat. Commun. 12:2631) and Bowles, Ahmed and Schuld 2024 (arXiv:2403.07059), adapted to 10 qubits; geometric difference after Huang et al. 2021; ZZ feature map after Havlíček et al. 2019 (Nature 567:209); trainable embedding after Hubregtsen et al. 2021 (arXiv:2105.02276); corrected resampled t after Nadeau and Bengio 2003. Libraries: PennyLane, scikit-learn, NumPy, SciPy, pandas, matplotlib, Jupyter (versions in `requirements.txt`).

## AI use
Built by an AI agent (Claude, Anthropic) following `inputs/QHORIZON_AGENT_KIT_v3.md`, one step at a time. The agent wrote the code, ran the experiments and drafted the documents; the team member reviewed each step and an outside reviewer commented on each step, with every comment and decision recorded in `reviews/` and `REVIEWER_NOTES.md`. Wrong predictions are kept and scored in `PREDICTIONS.md`. Who did what is stated in the report.
