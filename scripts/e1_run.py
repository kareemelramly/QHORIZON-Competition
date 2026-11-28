"""Step 7: E1 headline comparison on the experiment sample (15 paired outer folds).
    python scripts/e1_run.py [--recompute] [--first-grids]
Runs one job at a time (2 cores; concurrent jobs distort timing). Order: classical rows, heis-proj, VQC.
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.metrics.pairwise import rbf_kernel
from qhorizon import classical, data, evaluate, stats, vqc
from qhorizon import quantum_kernels as Q

recompute = "--recompute" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None   # e.g. --only heis-proj (rerun after an edge-rule shift)
FIRST = "--first-grids" in sys.argv   # refit the heis-proj grids that fired the edge rule (archive files *_grid1, *_grid2)
if FIRST: ONLY = "first-grids"
X, y = data.load_experiment()
print(f"experiment sample N={len(y)}, gamma rate {y.mean():.3f}", flush=True)

# 1. classical rows (cache-keyed)
for name, fac in classical.MODELS.items():
    if ONLY and ONLY != name: continue
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e1", name, fac, X, y, recompute=recompute)
    print(f"{name:7s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | {time.perf_counter()-t0:.0f}s", flush=True)

# 2. heis-proj, with Huang g_gen against the tuned RBF Gram of the same fold
rbf_rows = pd.read_csv("results/e1_folds.csv").query("model == 'rbf'").set_index(["seed", "fold"]).best_params
state = {"i": 0}
splits = list(evaluate.outer_splits(y, evaluate.OUTER_SEEDS))
def extra(m, Ztr, Zte):
    seed, f = splits[state["i"]][0], splits[state["i"]][1]; state["i"] += 1
    gamma = json.loads(rbf_rows.loc[(seed, f)])["gamma"]
    # lambda grid extended down to 1e-14: at large RBF gamma the smallest eigenvalues fall below 1e-8
    g = stats.geometric_difference(m.K_train_, rbf_kernel(Ztr, gamma=gamma), lambdas=np.logspace(-14, 1, 76))
    if g is None:
        return dict(g_gen=np.nan, g_tra=np.nan, g_lambda=np.nan, sqrt_N=float(np.sqrt(len(Ztr))),
                    min_eig_train=float(m.min_eig_train_))
    return dict(g_gen=g["g_gen"], g_tra=g["g_tra"], g_lambda=g["lam"], sqrt_N=g["sqrt_N"],
                min_eig_train=float(m.min_eig_train_))
if FIRST:
    from first_grid_archive import archive
    for tag, name, over in (("e1_heis_proj_grid1", "heis-proj (grid 1: t 0.2-4)", dict(scale_grid=(0.2, 0.5, 1, 2, 4), C_grid=Q.C_GRID)),
                            ("e1_heis_proj_grid2", "heis-proj (grid 2: t 0.1-2, C 0.1-1000)", dict(C_grid=Q.C_GRID))):
        state["i"] = 0; t0 = time.perf_counter()
        df = evaluate.run_experiment(tag, name, Q.factory("heis-proj", **over), X, y, recompute=recompute, extra=extra)
        archive(tag, "e1")
        print(f"{name} AUC {df.roc_auc.mean():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)
    sys.exit(0)
t0 = time.perf_counter()
if ONLY in (None, "heis-proj"):
  df = evaluate.run_experiment("e1", "heis-proj", Q.factory("heis-proj"), X, y, recompute=recompute, extra=extra)
  print(f"heis-proj AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | g_gen median {df.g_gen.median():.2f} | {time.perf_counter()-t0:.0f}s", flush=True)

# 3. VQC at fixed settings
if ONLY not in (None, "vqc"): sys.exit(0)
def vextra(m, Ztr, Zte):
    return dict(loss_steps=json.dumps(m.loss_steps_), loss_epochs=json.dumps(m.loss_epochs_),
                grad_norm_mean=float(np.mean(m.grad_norms_)), grad_norm_min=float(np.min(m.grad_norms_)))
t0 = time.perf_counter()
df = evaluate.run_experiment("e1", "vqc", lambda: vqc.VQC(layers=2, lr=0.01, epochs=5, batch=32, seed=2026),
                             X, y, recompute=recompute, extra=vextra)
print(f"vqc AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | {time.perf_counter()-t0:.0f}s", flush=True)
