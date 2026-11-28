"""Step 9: E3 width sweep (n = 2..8; n = 10 reused from E1/E2) and 1000-shot arms (n = 2..10).
    python scripts/e3_run.py [--recompute] [--only substr] [--first-grids]"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sklearn.svm import SVC
from sklearn.model_selection import GridSearchCV
from qhorizon import classical, data, evaluate
from qhorizon import quantum_kernels as Q
recompute = "--recompute" in sys.argv
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(";")) if "--only" in sys.argv else None   # exact names, ";"-separated
X, y = data.load_experiment()

def extra(m, Ztr, Zte):
    r = dict(cols=json.dumps(getattr(m, "cols_", np.arange(Ztr.shape[1])).tolist()))
    for k in ("offdiag_mean_", "offdiag_var_", "min_eig_train_"):
        v = getattr(m, k, None)
        if v is not None: r[k.rstrip("_")] = float(v)
    return r

# Edge-rule shifts fired on the first E3 grids (Step 9; one shift per parameter per width-specific arm; grid-1 rows in results/e3_grid1_*.csv)
SHIFT_T = {4, 6, 8}            # heis-proj (exact and 1000 shots): t bottom edge -> add 0.05*k, drop top
SHIFT_ZZ_C = {2, 4}            # zz-fid exact: C = 1000 top edge -> C grid 1 .. 1e4
SHIFT_HC = {6, 8}              # heis-proj exact: after the t shift, C = 1e4 top edge in 15/15 (n=6) and 12/15 (n=8) -> C 10 .. 1e5
SHIFT_RBF = {4}                # rbf: gamma bottom edge and C top edge -> gamma adds 0.001*kg, drops top; C 1 .. 1e4
TGRID = lambda n, k: tuple(round(t * k, 6) for t in ((0.05, 0.1, 0.2, 0.5, 1) if n in SHIFT_T else Q.T_GRID))

def arms(n):
    k, kg = np.sqrt(10 / n), 10 / n
    A = [(f"rbf n={n}", evaluate.TopN(GridSearchCV(SVC(kernel="rbf"), ({"gamma": [g * kg for g in [0.001, 0.003, 0.01, 0.03, 0.1]], "C": [1, 10, 100, 1000, 10000]} if n in SHIFT_RBF else {"gamma": [g * kg for g in classical.GAMMA_GRID], "C": list(classical.C_GRID)}),
                                                    scoring="roc_auc", cv=classical.inner_cv()), n))]
    A.append((f"zz-fid s=1 n={n}", evaluate.TopN(Q.QuantumKernelSearch(**{**Q.SPECS["zz-fid-s1"]}), n)))
    zz = {**Q.SPECS["zz-fid"], "scale_grid": tuple(round(s * k, 6) for s in Q.S_ZZ)}
    zzx = {**zz, "C_grid": (1, 10, 100, 1000, 10000)} if n in SHIFT_ZZ_C else zz
    A.append((f"zz-fid n={n}", evaluate.TopN(Q.QuantumKernelSearch(**zzx), n)))
    if n >= 4:
        hp = {**Q.SPECS["heis-proj"], "scale_grid": TGRID(n, k)}
        hpx = {**hp, "C_grid": (10, 100, 1000, 10000, 100000)} if n in SHIFT_HC else hp
        A.append((f"heis-proj n={n}", evaluate.TopN(Q.QuantumKernelSearch(**hpx), n)))
    return A, zz, (hp if n >= 4 else None)

def first_grid_jobs():
    """The E3 grids that fired the edge rule (archive file e3_grid1_*): grid 1 = unshifted; grid 2 = t shifted, C not yet."""
    J = []
    for n in (2, 4, 6, 8):
        k, kg = np.sqrt(10 / n), 10 / n
        zz = {**Q.SPECS["zz-fid"], "scale_grid": tuple(round(s * k, 6) for s in Q.S_ZZ)}
        hp1 = {**Q.SPECS["heis-proj"], "scale_grid": tuple(round(t * k, 6) for t in Q.T_GRID)}
        hp2 = {**Q.SPECS["heis-proj"], "scale_grid": TGRID(n, k)}
        if n in SHIFT_ZZ_C: J.append((f"zz-fid n={n} (grid 1)", evaluate.TopN(Q.QuantumKernelSearch(**zz), n)))
        if n in SHIFT_RBF: J.append((f"rbf n={n} (grid 1)", evaluate.TopN(GridSearchCV(SVC(kernel="rbf"), {"gamma": [g * kg for g in classical.GAMMA_GRID], "C": list(classical.C_GRID)}, scoring="roc_auc", cv=classical.inner_cv()), n)))
        if n in SHIFT_T: J.append((f"heis-proj n={n} (grid 1)", evaluate.TopN(Q.QuantumKernelSearch(**hp1), n)))
        if n in SHIFT_T: J.append((f"heis-proj shots1000 n={n} (grid 1)", evaluate.TopN(Q.QuantumKernelSearch(**hp1, shots=1000, shot_seed=9), n)))
        if n in SHIFT_HC: J.append((f"heis-proj n={n} (grid 2)", evaluate.TopN(Q.QuantumKernelSearch(**hp2), n)))
    return J

FIRST = "--first-grids" in sys.argv
jobs = []
for n in (2, 4, 6, 8):
    A, zz, hp = arms(n); jobs += A
for n in (2, 4, 6, 8, 10):
    A, zz, hp = arms(n)
    jobs.append((f"zz-fid shots1000 n={n}", evaluate.TopN(Q.QuantumKernelSearch(**zz, shots=1000, shot_seed=9), n)))
    if hp: jobs.append((f"heis-proj shots1000 n={n}", evaluate.TopN(Q.QuantumKernelSearch(**hp, shots=1000, shot_seed=9), n)))
EXP = "e3_grid1" if FIRST else "e3"
if FIRST: jobs = first_grid_jobs()
for name, est in jobs:
    if ONLY and name not in ONLY: continue
    t0 = time.perf_counter()
    df = evaluate.run_experiment(EXP, name, lambda est=est: evaluate._clone(est), X, y, recompute=recompute, extra=extra)
    print(f"{name:26s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | edges {df.edge_hits.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)
if FIRST:
    from first_grid_archive import archive
    archive("e3_grid1", "e3")
print("DONE", flush=True)
