"""Step 8 follow-up (post-hoc, PREDICTIONS.md Revision 5b): gamma-matched linear control and extended C grid."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
sys.argv += [] ; import importlib
from qhorizon import data, evaluate, quantum_kernels as Q
X, y = data.load_experiment()
CX = (1e2, 1e3, 1e4, 1e5, 1e6); HC = Q.SPECS["heis-proj"]["C_grid"]
jobs = []
for t in (0.1, 0.05, 0.03, 0.01):
    jobs.append((f"heis-lin matched t={t}", lambda t=t: Q.HeisLinearControl(C_grid=HC, t_match=t)))
for t in (0.05, 0.03, 0.01):
    jobs.append((f"heis-proj t={t} Cx", lambda t=t: Q.QuantumKernelSearch(**{**Q.SPECS["heis-proj"], "scale_grid": (t,), "C_grid": CX})))
    jobs.append((f"heis-lin matched t={t} Cx", lambda t=t: Q.HeisLinearControl(C_grid=CX, t_match=t)))
for t in (0.05, 0.03):   # heis-fid also at its t edge (0.1) in 15/15: same fixed-t sweep as heis-proj (E2a stays on the shared grid)
    jobs.append((f"heis-fid t={t}", lambda t=t: Q.QuantumKernelSearch(**{**Q.SPECS["heis-fid"], "scale_grid": (t,)})))
for name, fac in jobs:
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e2t", name, fac, X, y)
    print(f"{name:28s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
