"""Step 8: E2 ablations + the t-sweep / linear-control diagnostic (Step 7 review) on the E1 folds.
    python scripts/e2_run.py [--recompute] [--only name1,name2] [--first-grids]
One job at a time. Writes results/e2_*, e2g_*, e2t_* (folds/scores/env)."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.metrics.pairwise import rbf_kernel
from qhorizon import classical, data, evaluate, stats, vqc
from qhorizon import quantum_kernels as Q

recompute = "--recompute" in sys.argv
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
X, y = data.load_experiment()
rbf_g = pd.read_csv("results/e1_folds.csv").query("model == 'rbf'").set_index(["seed", "fold"]).best_params
_eig = {}

def make_extra(seeds):
    splits = list(evaluate.outer_splits(y, seeds)); st = {"i": 0}
    def extra(m, Ztr, Zte):
        seed, f = splits[st["i"]][:2]; st["i"] += 1
        gam = json.loads(rbf_g.loc[(seed, f)])["gamma"]
        KC = rbf_kernel(Ztr, gamma=gam)
        if (seed, f) not in _eig:
            KCn = KC * len(KC) / np.trace(KC); w, V = np.linalg.eigh(KCn); _eig[(seed, f)] = (w, V)
        K = getattr(m, "K_train_", None)
        if K is None:
            return {}
        g = stats.geometric_difference_fast(K, KC, eig_C=_eig[(seed, f)])
        off = ~np.eye(len(K), dtype=bool)
        r = dict(g_gen=g["g_gen"], g_tra=g["g_tra"], g_lambda=g["lam"], sqrt_N=g["sqrt_N"],
                 g_at_1e5=g["g_at_1e-05"], g_at_1e4=g["g_at_0.0001"], g_at_1e3=g["g_at_0.001"],
                 bowles_d_rbf=stats.bowles_d(K, KC), corr_rbf=float(np.corrcoef(K[off], KC[off])[0, 1]),
                 offdiag_mean=float(K[off].mean()), offdiag_var=float(K[off].var()),
                 min_eig_train=float(getattr(m, "min_eig_train_", np.nan)))
        if getattr(m, "encoding", None) == "angle" and getattr(m, "kernel", None) == "fidelity":
            s = m.scale_; Km = rbf_kernel(Ztr, gamma=s * s / 4)     # cos^2(s d/2) ~ exp(-s^2 d^2 / 4)
            r["corr_rbf_matched"] = float(np.corrcoef(K[off], Km[off])[0, 1])
        return r
    return extra

def run(exp, name, fac, seeds=evaluate.OUTER_SEEDS, XX=None):
    if ONLY and name not in ONLY: return
    t0 = time.perf_counter()
    df = evaluate.run_experiment(exp, name, fac, X if XX is None else XX, y, recompute=recompute, seeds=seeds, extra=make_extra(seeds))
    print(f"{exp}/{name:22s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)

if "--first-grids" in sys.argv:   # the first grids that fired the edge rule at Step 8 (archive files e2_<arm>_grid1_*)
    from first_grid_archive import archive
    for arm, over in (("angle-fid", dict(scale_grid=Q.S_ANGLE)), ("prod-proj", dict(scale_grid=Q.S_ANGLE)), ("zz-ring", dict(C_grid=Q.C_GRID))):
        run(f"e2_{arm}_grid1", f"{arm} (grid 1)", Q.factory(arm, **over)); archive(f"e2_{arm}_grid1", "e2")
    sys.exit(0)
# --- diagnostic first (Step 7 review): fixed t, C tuned on heis-proj's grid; and the linear control
HC = Q.SPECS["heis-proj"]["C_grid"]
for t in (0.1, 0.05, 0.03, 0.01):
    run("e2t", f"heis-proj t={t}", Q.factory("heis-proj", scale_grid=(t,)))
run("e2t", "heis-lin (A x, classical)", lambda: Q.HeisLinearControl(C_grid=HC))
# --- E2a-f arms, 15 folds
for name in ["heis-fid", "zz-proj", "prod-proj", "zz-fid", "angle-fid", "zz-ring", "z-only", "zz-noquad",
             "zz-fixedpair", "zz-fid-s1", "angle-fid-s1", "amplitude-fid"]:
    run("e2", name, Q.factory(name))
run("e2", "amplitude-twin (poly-2)", classical.classical_twin_amplitude)
# --- E2g: seed 2026 folds only
S26 = (2026,)
run("e2g", "heis-proj rot7", Q.factory("heis-proj", rot_seed=7), seeds=S26)
run("e2g", "heis-proj rot99", Q.factory("heis-proj", rot_seed=99), seeds=S26)
perm = np.random.default_rng(11).permutation(X.shape[1])
print("E2g column permutation (seed 11):", perm.tolist(), flush=True)
run("e2g", "heis-proj perm11", Q.factory("heis-proj"), seeds=S26, XX=X[:, perm])
# --- VQC entanglement none (H2(e)), seed 2026 only (cut-list: VQC at one seed)
if not ONLY or "vqc-none" in ONLY:
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e2g", "vqc-none", lambda: vqc.VQC(layers=2, entanglement="none", lr=0.01, epochs=5, batch=32, seed=2026),
                                 X, y, recompute=recompute, seeds=S26,
                                 extra=lambda m, a, b: dict(loss_epochs=json.dumps(m.loss_epochs_), grad_norm_mean=float(np.mean(m.grad_norms_))))
    print(f"e2g/vqc-none AUC {df.roc_auc.mean():.4f} | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
