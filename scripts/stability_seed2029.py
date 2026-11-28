"""Step 11 (Gate C) stability check: one extra unseen outer seed (2029, 5 folds) on the arms that carry a conclusion
in E1 to E4. Same 1000 rows, new partitions, final (post-edge-rule) grids, no tuning changes. Results go to
results/s11_*.csv under the original model names. Flip criteria are fixed in PREDICTIONS.md Revision 8 before this runs.
The E4 trainable kernel (21 min) is not repeated: it was already a 5-fold note.
    python scripts/stability_seed2029.py"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sklearn.svm import SVC
from sklearn.model_selection import GridSearchCV
from qhorizon import classical, data, evaluate, vqc
from qhorizon import quantum_kernels as Q
X, y = data.load_experiment(); SEEDS = (2029,)
CX = (1e2, 1e3, 1e4, 1e5, 1e6); HC = Q.SPECS["heis-proj"]["C_grid"]
T = evaluate.TopN
def e3(n):
    k, kg = np.sqrt(10 / n), 10 / n
    g = {"gamma": [v * kg for v in ([0.001, 0.003, 0.01, 0.03, 0.1] if n == 4 else classical.GAMMA_GRID)],
         "C": [1, 10, 100, 1000, 10000] if n == 4 else list(classical.C_GRID)}
    zz = {**Q.SPECS["zz-fid"], "scale_grid": tuple(round(s * k, 6) for s in Q.S_ZZ)}
    if n in (2, 4): zz["C_grid"] = (1, 10, 100, 1000, 10000)
    return [(f"rbf n={n}", lambda: T(GridSearchCV(SVC(kernel="rbf"), g, scoring="roc_auc", cv=classical.inner_cv()), n)),
            (f"zz-fid s=1 n={n}", lambda: T(Q.QuantumKernelSearch(**Q.SPECS["zz-fid-s1"]), n)),
            (f"zz-fid n={n}", lambda: T(Q.QuantumKernelSearch(**zz), n))]
jobs = [(m, f) for m, f in classical.MODELS.items()]
jobs += [("heis-proj", Q.factory("heis-proj"))]
jobs += [(m, Q.factory(m)) for m in ("zz-fid", "z-only", "zz-fid-s1", "angle-fid", "prod-proj", "heis-fid", "amplitude-fid")]
jobs += [("amplitude-twin (poly-2)", classical.classical_twin_amplitude),
         ("zz-fisher-rbf (classical)", lambda: Q.FisherRBFControl()),
         ("heis-proj t=0.05 Cx", lambda: Q.QuantumKernelSearch(**{**Q.SPECS["heis-proj"], "scale_grid": (0.05,), "C_grid": CX})),
         ("heis-lin matched t=0.05 Cx", lambda: Q.HeisLinearControl(C_grid=CX, t_match=0.05))]
jobs += e3(2) + e3(6)
jobs += [("zz-fid shots1000", lambda: T(Q.QuantumKernelSearch(**Q.SPECS["zz-fid"], shots=1000, shot_seed=9), 10)),
         ("heis-proj shots1000", lambda: T(Q.QuantumKernelSearch(**Q.SPECS["heis-proj"], shots=1000, shot_seed=9), 10)),
         ("zz-fid shots100 grid2", lambda: T(Q.QuantumKernelSearch(**{**Q.SPECS["zz-fid"], "C_grid": (0.01, 0.1, 1, 10, 100)}, shots=100, shot_seed=9), 10)),
         ("heis-proj shots100 grid2", lambda: T(Q.QuantumKernelSearch(**{**Q.SPECS["heis-proj"], "C_grid": (0.1, 1, 10, 100, 1000)}, shots=100, shot_seed=9), 10))]
jobs += [("vqc", lambda: vqc.VQC(layers=2, lr=0.01, epochs=5, batch=32, seed=2026))]
for name, fac in jobs:
    t0 = time.perf_counter()
    df = evaluate.run_experiment("s11", name, fac, X, y, seeds=SEEDS)
    print(f"{name:30s} AUC {df.roc_auc.mean():.4f} | edges {(df.edge_hits != '[]').sum()}/5 | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
