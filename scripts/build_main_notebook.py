"""Write notebooks/main.ipynb (the judges' notebook). Edit this file, then rerun it; do not hand-edit the notebook.
    python scripts/build_main_notebook.py
"""
import os
import nbformat as nbf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# Do quantum kernels beat a tuned classical kernel? A controlled study on MAGIC

**Question.** On a real 10-feature binary problem (MAGIC gamma telescope: gamma vs hadron showers), does a quantum kernel or a variational quantum classifier (VQC) on 10 simulated qubits learn anything that a tuned classical model does not?

**Answer (from the frozen results below).** No. A tuned Heisenberg projected kernel is statistically equivalent to a tuned RBF SVM (within ±0.02 ROC-AUC). Two classical controls with no circuit reproduce the quantum kernels. Quantum kernels lose in two places: at their default scale, and under finite measurement shots. Their one design gain is cost: the projected kernel needs about 133 times fewer circuits.

**How to read this notebook (about 10 minutes).** Sections 1 to 3 explain the design. Sections 4 to 8 are the experiments E1 to E4 and E6. Section 9 lists the findings and what is still open. Every number is read from `results/` (a checked cache). Nothing here retrains a model unless you switch `RECOMPUTE` below.

**Run time.** `RECOMPUTE = "off"` (default): under 10 seconds. `"headline"`: reruns the E1 headline pair on 15 folds (about 5 minutes on 2 cores). `"all"`: reruns every experiment (about 4.8 hours; do not do this during judging).
""")

code(r"""
import os, sys, json, time, hashlib, subprocess
ROOT = os.path.abspath("..") if os.path.basename(os.getcwd()) == "notebooks" else os.path.abspath(".")
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, display, Markdown
pd.set_option("display.width", 160, "display.max_columns", 30, "display.float_format", "{:.4f}".format)

# "off" (default): read cached results. "headline": rerun E1, heis-proj vs RBF, 15 folds. "all": rerun everything (about 4.8 h).
RECOMPUTE = os.environ.get("QH_RECOMPUTE", "off")
assert RECOMPUTE in ("off", "headline", "all"), RECOMPUTE
print("python", sys.version.split()[0], "| RECOMPUTE =", RECOMPUTE)
assert sys.version_info[:2] == (3, 11), "Run this notebook with the registered 'qhorizon' kernel (Python 3.11); see README"

RES = os.path.join(ROOT, "results"); FIG = os.path.join(ROOT, "figures")
def R(name): return pd.read_csv(os.path.join(RES, name))
def show(name, width=760): display(Image(os.path.join(FIG, name), width=width))
FN = R("findings_numbers.csv").set_index("key")
def N(key, ci=True, d=4):
    r = FN.loc[key]; s = f"{r.value:+.{d}f}" if "d." in key or ".d" in key else f"{r.value:.{d}f}"
    return s + (f" [{r.lo:+.{d}f}, {r.hi:+.{d}f}]" if ci and pd.notna(r.lo) else "")
""")

md(r"""
### Integrity check: are the cached results the ones that were frozen?

`results/MANIFEST.sha256` holds a SHA-256 for every cached file. The check below fails loudly if any file was edited or truncated. (The code-hash cache key used by the experiment scripts is deliberately not used here: it changes with any edit to any module, including a comment.)
""")

code(r"""
def manifest_check():
    bad, n = [], 0
    for ln in open(os.path.join(RES, "MANIFEST.sha256")).read().splitlines():
        h, f = ln.split("  "); n += 1
        p = os.path.join(RES, f)
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read().replace(b"\r\n", b"\n")).hexdigest() != h: bad.append(f)
    return n, bad
if RECOMPUTE == "off":
    n, bad = manifest_check()
    assert not bad, f"cached results differ from the frozen manifest: {bad}"
    print(f"manifest OK: {n} result files match their frozen SHA-256")
else:
    print("RECOMPUTE != off: manifest check skipped; headline writes only scratch files results/nb_headline_*, all rewrites every result (section 10)")
""")

md(r"""
## 1. Data

MAGIC Gamma Telescope (UCI 159, Bock et al. 2004), obtained through PMLB (Romano et al. 2021, pinned commit, SHA-256 verified on every load). 19,020 simulated shower images, 10 numeric image features, label gamma (signal, 1) vs hadron (0). The raw file is sorted by class, so rows are never sliced from the top. All experiments use one fixed random sample of 1000 rows (seed 2026), disjoint from the 1000 rows used for design choices in the early steps. Simulating 10 qubits for thousands of Gram-matrix entries per fold is what limits us to 1000 rows.
""")

code(r"""
from qhorizon import data
X, y = data.load_experiment()
print(f"experiment sample: {X.shape[0]} rows x {X.shape[1]} features; gamma rate {y.mean():.3f}")
display(pd.DataFrame(X, columns=data.FEATURES).describe().T[["mean", "std", "min", "max"]])
""")

md(r"""
## 2. Design choices (fixed before the experiments; the reasons matter more than the settings)

- **Preprocessing:** median imputation, quantile transform, rescale to [0, π], all fitted on training rows only. (The starter material fits its scaler on test data; we do not.)
- **Evaluation:** 5-fold stratified cross-validation repeated with 3 seeds gives 15 paired outer folds. Every model sees identical folds. Hyperparameters are tuned only on the training rows (inner 5-fold, ROC-AUC).
- **Statistics:** differences are paired by fold. The primary interval is the Nadeau-Bengio corrected 90% CI, which accounts for overlapping training sets. "Equivalent" means the whole interval lies within ±0.02 AUC. Wilcoxon p-values are nominal.
- **Models:** tuned RBF SVM, logistic regression, k-NN (classical); a fidelity kernel and a projected kernel on a ZZ feature map, a 10-qubit Heisenberg-ring encoding and an angle encoding (quantum, exact statevector simulation in PennyLane); a 10-qubit, 2-layer VQC.
- **The bandwidth is the main knob.** Quantum kernels have a scale `s` that multiplies the data before encoding. A kernel with the wrong scale is nearly constant (concentrated) or nearly the identity. Every quantum arm gets a scale grid, so a loss cannot be blamed on a bad default unless we show it separately.
""")

code(r"""
show("circuit_heisenberg_10q.png", 900)
""")
md("*Heisenberg-ring encoding, 10 qubits: the headline quantum kernel.*")

md(r"""
## 3. How a quantum kernel is evaluated

A **fidelity kernel** is `K(x, x') = |⟨ψ(x)|ψ(x')⟩|²`, estimated on hardware by running a circuit, then its inverse, and counting how often the all-zero string appears. A **projected kernel** measures 30 single-qubit Pauli expectations of `ψ(x)` and uses `exp(-γ ‖φ(x) − φ(x')‖²)` on those 30 numbers. The second needs one set of circuits per data point; the first needs one per pair of data points. That difference drives the cost result in section 8.
""")

md(r"""
## 4. E1: headline comparison (15 paired folds)
""")

code(r"""
s = R("e1_summary.csv")
tbl = s[["model", "roc_auc_mean", "roc_auc_sd", "pauc_fpr01_mean", "bal_acc_mean", "train_s_mean", "n_params"]].rename(columns={
    "roc_auc_mean": "ROC-AUC", "roc_auc_sd": "sd (folds)", "pauc_fpr01_mean": "pAUC FPR<=0.1", "bal_acc_mean": "bal. acc.", "train_s_mean": "fit s / fold", "n_params": "params"})
display(tbl.sort_values("ROC-AUC", ascending=False).reset_index(drop=True))
print("heis-proj minus RBF (ROC-AUC, 90% NB CI):", N("e1.d.heisproj_vs_rbf"))
print("RBF minus logistic regression:           ", N("e1.d.rbf_vs_logreg"))
print("VQC minus heis-proj:                     ", N("e1.d.vqc_vs_heisproj"))
""")
code(r"""
show("e1_auc_paired.png", 760)
""")
md(r"""
The first row pair is the result: tuned heis-proj and tuned RBF are statistically equivalent. The VQC (10 qubits, 2 layers, 5 epochs at fixed settings) is far behind; its loss curves are below.
""")
code(r"""
show("e1_vqc_loss.png", 600)
""")

md(r"""
## 5. E2: does structure matter? (ablations at tuned scale)

Entanglement, pair selection, encoding and kernel type are varied one at a time, each with its own scale grid. Once the scale is tuned, no variant moved AUC by more than 0.01 (point estimates). Two classical controls, with no circuit, reproduce the quantum kernels:

- Fisher-metric RBF vs the ZZ fidelity kernel;
- RBF on a fixed linear projection `A·x` vs the Heisenberg projected kernel at t = 0.05.
""")
code(r"""
e2 = R("e2_summary.csv")
cols = [c for c in ["model", "auc", "auc_sd", "d_vs_rbf", "d_vs_rbf_lo", "d_vs_rbf_hi", "offdiag_mean", "qubits", "depth", "two_qubit"] if c in e2.columns]
display(e2[cols].rename(columns={"auc": "ROC-AUC", "auc_sd": "sd", "d_vs_rbf": "Δ vs RBF", "d_vs_rbf_lo": "lo", "d_vs_rbf_hi": "hi"}))
""")
code(r"""
show("controls_side_by_side.png", 900)
show("e2_ablation.png", 760)
""")

md(r"""
## 6. E3: concentration grows with width

At the default scale (s = 1) a ZZ fidelity kernel loses 0.13 to 0.18 AUC against a tuned RBF at every width from 2 to 10 qubits. Tuning the scale recovers it. The mean off-diagonal kernel value shows why: the default kernel is nearly the identity matrix and the tuned one is nearly constant but informative.
""")
code(r"""
e3 = R("e3_summary.csv")
piv = e3[e3.arm.isin(["rbf", "zz-fid s=1", "zz-fid", "heis-proj"])].pivot_table(index="n", columns="arm", values="auc")
display(piv)
show("e3_width.png", 760)
""")

md(r"""
## 7. E4: can the quantum kernel be rescued? (trained embedding, finite shots)

Two ideas that could close a gap if the gap were caused by the embedding or by idealised simulation:

1. **Train the embedding** by maximising kernel-target alignment over the 60 rotation parameters of the ZZ map.
2. **Count shots.** Entries are binomial with a finite number of shots, as on hardware.
""")
code(r"""
tr = json.load(open(os.path.join(RES, "e4_trainable_summary.json")))
print(f"trained ZZ vs fixed ZZ (5 folds): {tr['d_fixed']['d']:+.4f} [{tr['d_fixed']['lo']:+.4f}, {tr['d_fixed']['hi']:+.4f}];"
      f" alignment {tr['align_before']:.4f} -> {tr['align_after']:.4f}")
sh = R("e4_shots_summary.csv")
display(sh[["kernel", "level", "shots", "auc", "d_exact", "d_exact_lo", "d_exact_hi"]].rename(columns={"d_exact": "Δ vs own exact", "d_exact_lo": "lo", "d_exact_hi": "hi"}))
show("e4_shots.png", 760)
""")
md(r"""
Training the embedding raises alignment fivefold and changes AUC by zero within noise. Shots cost about 0.03 AUC at 1000 shots (vs the same kernel's exact version), and 100 shots is not significantly worse than 1000. About 70% of the loss is tuning retreating to a coarser kernel, the rest is residual noise (spectral check in `results/e4_spectral_truncation.csv`).

**Cost.** Training a fidelity kernel on 800 points needs 319,600 circuits per shot budget; the projected kernel needs 2,400, a factor of 133. At equal total shots the projected kernel is better by about +0.04 AUC. Caveats: the 30 Pauli estimates are assumed to have independent noise, the fidelity count assumes compute-uncompute, and exact RBF needs no shots at all and beats both noisy kernels. This is a claim about quantum-vs-quantum cost, not about advantage over classical.
""")

md(r"""
## 8. E6: unsupervised use (clustering)

Spectral clustering on the Gram matrix. All adjusted Rand indices are about zero, for the RBF and for the quantum kernels. On this data hypothesis H6(a) is therefore *uninformative*, not confirmed or refuted.
""")
code(r"""
display(R("e6_summary.csv")[["method", "ari", "ari_sd", "nmi", "offdiag_mean"]])
""")

md(r"""
## 9. Findings, stability and what is still open

The rendered findings (with the prediction scoreboard) are in `FINDINGS.md`; each number there is a row of `results/findings_numbers.csv` with its source file and selector. A final unseen outer seed (2029, 5 folds) was run before freezing: 0 of 20 checks changed their verdict.
""")
code(r"""
st = R("s11_stability.csv")
display(st[["check", "kind", "d15", "lo15", "hi15", "d2029", "lo2029", "hi2029", "flip"]])
print("verdicts that flipped on the unseen seed:", int(st["flip"].sum()), "of", len(st))
""")
md(r"""
**Open (stated in `FINDINGS.md` §6, not resolved):** why heis-proj prefers a smaller scale at 6 and 8 qubits, and a sensitivity to the Heisenberg rotation seed that the retest could not settle (the grid edge bound it). **Limits:** one dataset, 1000 rows, simulated qubits, one VQC setting; results do not speak for larger data, real hardware noise or other circuit families.
""")

md(r"""
## 10. Optional: recompute (RECOMPUTE tiers)

`off` does nothing here. `headline` reruns the headline pair (tuned RBF vs heis-proj, 15 folds) into scratch files `results/nb_headline_*` (git-ignored; the frozen files are untouched) and compares fold by fold. `all` runs every experiment script in order into the frozen files (about 4.8 h). Set the tier before launching Jupyter: `set QH_RECOMPUTE=headline` (Windows) or edit `RECOMPUTE` in the first code cell.
""")
code(r"""
if RECOMPUTE == "headline":
    from qhorizon import classical, evaluate, stats
    from qhorizon import quantum_kernels as Q
    t0 = time.perf_counter()
    new = pd.concat([evaluate.run_experiment("nb_headline", nm, fac, X, y, recompute=True)
                     for nm, fac in (("rbf", classical.MODELS["rbf"]), ("heis-proj", Q.factory("heis-proj")))], ignore_index=True)
    old = R("e1_folds.csv"); k = ["model", "seed", "fold"]
    m = new.merge(old[k + ["roc_auc"]], on=k, suffixes=("_new", "_frozen"))
    print(f"recomputed {len(new)} fits in {time.perf_counter()-t0:.0f} s; max |AUC new - frozen| = {np.abs(m.roc_auc_new - m.roc_auc_frozen).max():.2e}")
    a = new.pivot(index=["seed", "fold"], columns="model", values="roc_auc")
    print("heis-proj minus RBF:", {k_: round(v, 4) for k_, v in stats.nb_ci(a["heis-proj"] - a["rbf"], 800, 200).items() if k_ in ("mean", "ci_low", "ci_high")})
elif RECOMPUTE == "all":
    plan = [["scripts/step04_classical.py", "--recompute"], ["scripts/step07_e1.py", "--recompute"], ["scripts/step08_e2.py", "--recompute"],
            ["scripts/step09_e3.py", "--recompute"], ["scripts/step10_e4_shots.py", "--recompute"], ["scripts/step10_e4_trainable.py", "--recompute"],
            ["scripts/step10_e6.py", "--recompute"], ["scripts/step11_findings_numbers.py"], ["scripts/make_manifest.py"]]
    for cmd in plan:
        t0 = time.perf_counter(); subprocess.run([sys.executable] + cmd, check=True); print(cmd[0], f"{time.perf_counter()-t0:.0f} s")
else:
    print("RECOMPUTE = off: nothing to recompute")
""")

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {"kernelspec": {"display_name": "Python 3.11 (qhorizon)", "language": "python", "name": "qhorizon"},
               "language_info": {"name": "python", "version": "3.11"}}
out = os.path.join(ROOT, "notebooks", "main.ipynb")
nbf.write(nb, out); print("wrote", out, len(cells), "cells")
