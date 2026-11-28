"""Step 9 side checks from the Step 8 review (PREDICTIONS.md Revision 6: D9, D10, D11)."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from qhorizon import data, evaluate, quantum_kernels as Q
X, y = data.load_experiment()
HC = Q.SPECS["heis-proj"]["C_grid"]
jobs = [("e2t", "zz-fisher-rbf (classical)", lambda: Q.FisherRBFControl(), evaluate.OUTER_SEEDS)]
for r in (7, 99, 2026):
    jobs.append(("e2g", f"heis-lin matched t=0.1 rot{r}", lambda r=r: Q.HeisLinearControl(C_grid=HC, t_match=0.1, rot_seed=r), (2026,)))
for exp, name, fac, seeds in jobs:
    t0 = time.perf_counter()
    df = evaluate.run_experiment(exp, name, fac, X, y, seeds=seeds)
    print(f"{name:32s} AUC {df.roc_auc.mean():.4f} | sel {df.best_params.value_counts().head(2).to_dict()} | {time.perf_counter()-t0:.0f}s", flush=True)
# D11: VQC final training loss, seed 2026 folds
E1 = pd.read_csv("results/e1_folds.csv"); G = pd.read_csv("results/e2g_folds.csv")
lin = [json.loads(s)[-1] for s in E1[(E1.model == "vqc") & (E1.seed == 2026)].sort_values("fold").loss_epochs]
non = [json.loads(s)[-1] for s in G[G.model == "vqc-none"].sort_values("fold").loss_epochs]
gl = E1[(E1.model == "vqc") & (E1.seed == 2026)].grad_norm_mean.mean(); gn = G[G.model == "vqc-none"].grad_norm_mean.mean()
out = dict(final_loss_linear=lin, final_loss_none=non, mean_linear=float(np.mean(lin)), mean_none=float(np.mean(non)),
           grad_norm_linear=float(gl), grad_norm_none=float(gn), constant_model_loss=0.6451)
json.dump(out, open("results/step09_vqc_loss_check.json", "w"), indent=1); print(out)
print("DONE", flush=True)
