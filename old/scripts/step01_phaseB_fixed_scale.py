"""Step 1 Phase B add-on: quantum kernels at FIXED default scale s=1 (C tuned only),
against the tuned best classical model from step01_phaseB.py, on the same 15 folds.
Purpose: test whether a configuration-level quantum-vs-classical difference exists (the
reviewer's gap rule, reframed). Not a fair headline comparison (budget 5 vs 25 configs)."""
import os, sys, json
import numpy as np, pandas as pd, pennylane as qml
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.svm import SVC
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import step01_phaseB as B

out = []
folds = pd.read_csv(os.path.join(B.RES, "step01_phaseB_folds.csv"))
for name in B.DATASETS:
    X, y = B.load(name); X = X.to_numpy(float)
    idx = pd.read_csv(os.path.join(B.RES, f"step01_phaseB_subsample_{name}.csv")).row_index.to_numpy()
    X, y = X[idx], y[idx]; n = X.shape[1]
    maps, wires = B.make_maps(n); dev = qml.device("default.qubit", wires=n)
    inner = StratifiedKFold(5, shuffle=True, random_state=B.INNER_SEED)
    for seed in B.SEEDS:
        for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y)):
            p = B.pre().fit(X[tr]); Ztr, Zte = np.clip(p.transform(X[tr]), 0, np.pi), np.clip(p.transform(X[te]), 0, np.pi)
            for mk, fmap in maps.items():
                Str = B.states(fmap, Ztr, 1.0, dev); Ktr = np.abs(Str.conj() @ Str.T) ** 2
                g = GridSearchCV(SVC(kernel="precomputed"), {"C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ktr, y[tr])
                Kte = np.abs(B.states(fmap, Zte, 1.0, dev).conj() @ Str.T) ** 2
                out.append(dict(dataset=name, seed=seed, fold=f, model=f"{mk}_s1", roc_auc=roc_auc_score(y[te], g.best_estimator_.decision_function(Kte)),
                                n_train=len(tr), n_test=len(te)))
df = pd.DataFrame(out); df.to_csv(os.path.join(B.RES, "step01_phaseB_fixed_scale_folds.csv"), index=False)
summ = []
for name in B.DATASETS:
    f0 = folds[folds.dataset == name]
    m = f0.groupby("model").roc_auc.mean(); bc = m[["logreg", "rbf", "knn"]].idxmax()
    Bc = f0[f0.model == bc].sort_values(["seed", "fold"]).roc_auc.to_numpy()
    for mk in ["angle_s1", "zz_s1"]:
        Q = df[(df.dataset == name) & (df.model == mk)].sort_values(["seed", "fold"]).roc_auc.to_numpy()
        t, pv = B.nb_test(Q - Bc, f0.n_train.iloc[0], f0.n_test.iloc[0])
        summ.append(dict(dataset=name, model=mk, auc=round(Q.mean(), 3), best_classical=bc, auc_best_classical=round(Bc.mean(), 3),
                         gap=round((Q - Bc).mean(), 3), t_corrected=round(t, 2), p_corrected=round(pv, 4), passes=bool(abs(t) > 2)))
S = pd.DataFrame(summ); S.to_csv(os.path.join(B.RES, "step01_phaseB_fixed_scale_summary.csv"), index=False); print(S.to_string())
