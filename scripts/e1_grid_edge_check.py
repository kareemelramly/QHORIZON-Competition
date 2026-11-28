"""Post-hoc check (added after the results were frozen, at an outside review's request): does the headline tie
survive when heis-proj may choose a smaller scale t and a larger C?

In E1, heis-proj picked t = 0.1, the bottom edge of its grid, in all 15 folds (after the one allowed shift).
Here the same model is tuned, by the same inner 5-fold CV on training rows only, over a grid that extends
two steps further down in t and one step further up in C (larger C made the SVM too slow to fit). Same 15 outer folds; compared with the saved E1 RBF rows.
Writes results/e1_edgecheck_folds.csv, _scores.csv and e1_edgecheck_summary.csv.
    python scripts/e1_grid_edge_check.py [--recompute]
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from qhorizon import data, evaluate, stats
from qhorizon import quantum_kernels as Q

T_EXT = (0.01, 0.02, 0.03, 0.05, 0.1, 0.2)
C_EXT = (1, 10, 100, 1000, 10000, 100000)
NAME = "heis-proj (post-hoc grid: t 0.01-0.2, C 1-1e5)"

X, y = data.load_experiment()
t0 = time.perf_counter()
df = evaluate.run_experiment("e1_edgecheck", NAME, Q.factory("heis-proj", scale_grid=T_EXT, C_grid=C_EXT), X, y,
                             recompute="--recompute" in sys.argv)
rbf = pd.read_csv("results/e1_folds.csv").query("model == 'rbf'").set_index(["seed", "fold"]).roc_auc
q = df.set_index(["seed", "fold"]).roc_auc.sort_index()
d = (q - rbf.loc[q.index]).to_numpy()
ntr, nte = int(df.n_train.iloc[0]), int(df.n_test.iloc[0])
c = stats.nb_ci(d, ntr, nte); e = stats.tost(d, ntr, nte, 0.02)
sel = df.best_params.value_counts().to_dict()
edges = int((df.edge_hits.astype(str) != "[]").sum())
out = pd.DataFrame([dict(model=NAME, auc=df.roc_auc.mean(), auc_sd=df.roc_auc.std(), d_vs_rbf=c["mean"], lo=c["ci_low"], hi=c["ci_high"],
                         p=c["p"], equivalent_002=e["equivalent"], smallest_margin=e["smallest_margin"],
                         wilcoxon_p=stats.wilcoxon(d)["p"], edge_folds=edges, selected=json.dumps(sel))])
out.to_csv("results/e1_edgecheck_summary.csv", index=False)
print(out.T.to_string()); print(f"{time.perf_counter()-t0:.0f}s")
