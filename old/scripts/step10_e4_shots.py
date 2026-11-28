"""Step 10, E4 shots: n = 10, tuned under noise. 100 shots per circuit (new level), 1000 shots (re-run for clip
diagnostics; must reproduce E3), equal-total arms (fidelity at 7 shots, projected at 133,000 shots).
    python scripts/step10_e4_shots.py [--recompute] [--only name;name] [--shift]   (--shift: heis-proj t grid one step up)"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from qhorizon import data, evaluate
from qhorizon import quantum_kernels as Q
recompute = "--recompute" in sys.argv
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(";")) if "--only" in sys.argv else None
SHIFT = "--shift" in sys.argv
CSHIFT = "--cshift" in sys.argv   # edge rule on C: grid one step down (0.01..100 for zz-fid, 0.1..1000 for heis-proj); arm names get " grid2"
X, y = data.load_experiment()

def extra(m, Ztr, Zte):
    r = dict(cols=json.dumps(getattr(m, "cols_", np.arange(Ztr.shape[1])).tolist()))
    for k in ("offdiag_mean_", "offdiag_var_", "min_eig_train_"):
        v = getattr(m, k, None)
        if v is not None: r[k.rstrip("_")] = float(v)
    raw = np.asarray(m.K_train_raw_); w = np.linalg.eigvalsh((raw + raw.T) / 2)
    neg = w[w < 0]
    r.update(n_neg_eig=int(len(neg)), clip_frac_fro=float(np.sqrt((neg ** 2).sum()) / np.sqrt((w ** 2).sum())), top_eig=float(w.max()))
    return r

zz = dict(Q.SPECS["zz-fid"])
hp = dict(Q.SPECS["heis-proj"])
if CSHIFT:
    zz["C_grid"] = (0.01, 0.1, 1, 10, 100); hp["C_grid"] = (0.1, 1, 10, 100, 1000)
SUF = " grid2" if CSHIFT else ""
if SHIFT: hp["scale_grid"] = tuple(round(t * 2, 6) for t in Q.T_GRID)   # (0.2 .. 4)
T = lambda est: evaluate.TopN(est, 10)
jobs = [("zz-fid shots100" + SUF, T(Q.QuantumKernelSearch(**zz, shots=100, shot_seed=9))),
        ("heis-proj shots100" + SUF + ("-tgrid2" if SHIFT else ""), T(Q.QuantumKernelSearch(**hp, shots=100, shot_seed=9))),
        ("zz-fid shots7 (equal total)" + SUF, T(Q.QuantumKernelSearch(**zz, shots=7, shot_seed=9))),
        ("heis-proj shots133000 (equal total)", T(Q.QuantumKernelSearch(**hp, shots=133000, shot_seed=9))),
        ("zz-fid shots1000", T(Q.QuantumKernelSearch(**zz, shots=1000, shot_seed=9))),
        ("heis-proj shots1000", T(Q.QuantumKernelSearch(**hp, shots=1000, shot_seed=9)))]
for name, est in jobs:
    if ONLY and name not in ONLY: continue
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e4", name, lambda est=est: evaluate._clone(est), X, y, recompute=recompute, extra=extra)
    print(f"{name:38s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | sel {df.best_params.value_counts().head(3).to_dict()} | edges {df.edge_hits.value_counts().head(2).to_dict()} | min_eig {df.min_eig_train.mean():.3f} | clip {df.clip_frac_fro.mean():.4f} | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
