# Do quantum kernels beat a tuned classical kernel? (Q//Horizon 2026)

Kareem Abdellatif, The American University in Cairo. This project compares quantum kernels and a variational quantum classifier on 10 simulated qubits against tuned classical models, using the MAGIC gamma-telescope data.

**Result:** the best quantum model (a Heisenberg-encoded projected kernel) ties a tuned RBF SVM: ΔROC-AUC = −0.0041, 90% CI [−0.0147, +0.0064], over 15 paired folds. The report explains why.

All commands run from this folder, in an Anaconda Prompt (Windows) or a terminal. **Python 3.11 is required.**

## 1. Set up (once, about 5 minutes)
```
conda create -y -n qhorizon python=3.11
conda activate qhorizon
pip install -r requirements.txt
python -m ipykernel install --user --name qhorizon --display-name "Python 3.11 (qhorizon)"
```
On Windows, `scripts\setup_env.bat` does the same in one step. If conda times out, use a plain Python 3.11 instead:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m ipykernel install --user --name qhorizon --display-name "Python 3.11 (qhorizon)"
```

## 2. See all results (under 10 seconds)
```
jupyter lab notebooks/main.ipynb
```
Choose the kernel "Python 3.11 (qhorizon)", then Kernel › Restart & Run All. The notebook walks through the question, the data, the design and every experiment. It reads the saved results in `results/` and first checks them against their SHA-256 checksums.

## 3. Check the code (about 2 minutes)
```
python -m pytest -q
```
The tests check the pinned library versions, that no circuit uses more than 10 qubits, and that preprocessing never sees test rows.

## 4. Re-run the headline comparison (4 to 6 minutes)
PowerShell:
```
$env:QH_RECOMPUTE = "headline"
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.kernel_name=qhorizon --output headline_check.ipynb notebooks/main.ipynb
```
(cmd: `set QH_RECOMPUTE=headline` instead of the first line.) This refits the tuned RBF SVM and the 10-qubit quantum kernel on all 15 folds. Section 10 of `notebooks/headline_check.ipynb` then compares every fold with the saved result. Expected: a maximum difference of about 1e-16, and heis-proj minus RBF = −0.0041 [−0.0147, +0.0064].

## 5. Every step, one command each
Run on their own, the fitting scripts (`*_run.py` and `stability_seed2029.py`) refit their models from scratch, about 5 hours for all of them on 2 CPU cores. To rebuild everything from the saved fits in about 20 minutes, use `run_all.py` (section 6).
```
# Choices made on separate development rows, before the experiments
python scripts/select_dataset_probe.py
python scripts/select_headline_model.py

# E1: quantum vs classical, 15 paired folds
python scripts/e1_run.py
python scripts/e1_analyze.py

# E2: ablations (entanglement, encoding, kernel type) and classical controls
python scripts/e2_run.py
python scripts/e2_controls_extra.py
python scripts/e2_rotation_control.py
python scripts/e2_rotation_control.py --cshift
python scripts/e2_analyze.py

# E3: width sweep from 2 to 10 qubits
python scripts/e3_run.py
python scripts/e3_side_checks.py
python scripts/e3_analyze.py

# E4: finite measurement shots and a trained kernel
python scripts/e4_shots_run.py
python scripts/e4_shots_run.py --cshift
python scripts/e4_trainable_run.py
python scripts/e4_checks.py
python scripts/e4_checks_exact_scale.py
python scripts/e4_analyze.py

# E6: clustering with kernel matrices
python scripts/e6_clustering.py

# Re-split check with a new seed, then every reported number in one table
python scripts/stability_seed2029.py
python scripts/collect_numbers.py

# After a rerun, record the new checksums (the notebook checks them)
python scripts/make_manifest.py
```

## 6. Run everything at once
```
python run_all.py
```
This runs every command in section 5 in order, times each step and finishes with the checksum check. It reuses the saved model fits, rebuilds every table, figure and reported number from them, and reruns the diagnostic steps. This takes about 20 minutes on 2 CPU cores, most of it in the two development-row selection steps and the E4 and E6 diagnostics. At the end it compares every result file with the version shipped in `results/`. Expected: every result is reproduced; the only differences are run-time columns and timing logs. It then rewrites the checksums so the notebook check still passes.
```
python run_all.py --recompute
```
This refits every model from scratch, which takes about 5 hours on 2 CPU cores. Tuning grids that were replaced under the grid-edge rule are kept as saved records (files with `grid1` in the name) and are not refitted.

## What is where
- `qhorizon/`: the code (data, preprocessing, quantum kernels, VQC, classical models, evaluation, statistics).
- `notebooks/main.ipynb`: the walkthrough.
- `scripts/`: one script per step (section 5). `run_all.py` runs them all.
- `tests/`: the code checks (section 3).
- `data/raw/`: MAGIC and the two other shortlisted datasets.
- `results/`, `figures/`: saved outputs.

## Data, credits and AI use
- **Data:** MAGIC Gamma Telescope (UCI 159; Bock et al. 2004), obtained through PMLB (Romano et al. 2021) at commit `7c1f4bdc`, SHA-256 checked on load.
- **Code:** all code was written for this project; no third-party code was copied.
- **Methods:** Havlíček et al. 2019 (ZZ map, as defined in the Qiskit documentation), Bowles, Ahmed and Schuld 2024 (Heisenberg encoding), Huang et al. 2021 (projected kernel), Hubregtsen et al. 2021 (trained kernel) and Nadeau and Bengio 2003 (corrected intervals).
- **Libraries:** listed in `requirements.txt` (PennyLane 0.45.1, scikit-learn 1.9.1).
- **AI use:** an AI agent (Claude, Anthropic) wrote the code, ran the experiments and drafted the documents under a written protocol. A second AI agent reviewed every step. Kareem Abdellatif directed and approved the work. Details are in the report.
