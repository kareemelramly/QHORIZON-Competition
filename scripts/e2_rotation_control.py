"""Step 10 side check (Step 9 review Q6): rotation-seed control at matched t = 0.05 (inside the linear regime).
Classical control only (A x features, then the projected-kernel step with gamma = gamma0(t) t^2); seed-2026 folds."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qhorizon import data, evaluate, quantum_kernels as Q
X, y = data.load_experiment()
CS = "--cshift" in sys.argv   # edge rule: C = 1e4 (top) in 5/5 folds on the first grid -> C grid one step up
HC = (10, 100, 1000, 10000, 100000) if CS else Q.SPECS["heis-proj"]["C_grid"]
SUF = " grid2" if CS else ""
for r in (7, 99, 2026):
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e2g", f"heis-lin matched t=0.05 rot{r}" + SUF, lambda r=r: Q.HeisLinearControl(C_grid=HC, t_match=0.05, rot_seed=r), X, y, seeds=(2026,))
    print(f"rot{r:<5d} AUC {df.roc_auc.mean():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | edges {df.edge_hits.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
