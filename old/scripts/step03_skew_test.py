"""Step 3: skew-transform decision on the DEVELOPMENT set (rule in DECISIONS.md, 04:25, fixed before running).
Compares preprocessing 'none' vs 'quantile' (QuantileTransformer to uniform, fit on training rows) before
MinMax to [0, pi], for RBF and heis-proj, 25 configurations each, 15 folds (seeds 777-779).

    python scripts/step03_skew_test.py
Output: results/step03_skew_test.csv, results/step03_skew_decision.json
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import pairwise, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, QuantileTransformer, StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import step01_phaseB as B
import step02_devselect as D


def pipe(kind):
    first = QuantileTransformer(output_distribution="uniform", n_quantiles=500, random_state=0) if kind == "quantile" else StandardScaler()
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("t", first), ("mm", MinMaxScaler(feature_range=(0, np.pi)))])


def main():
    X, y = B.load("magic"); X = X.to_numpy(float)
    idx = pd.read_csv(os.path.join(B.RES, "step01_phaseB_subsample_magic.csv")).row_index.to_numpy()
    X, y = X[idx], y[idx]
    inner = StratifiedKFold(5, shuffle=True, random_state=B.INNER_SEED)
    rows = []
    for kind in ["none", "quantile"]:
        for seed in B.SEEDS:
            for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y)):
                p = pipe(kind).fit(X[tr])
                Ztr, Zte = np.clip(p.transform(X[tr]), 0, np.pi), np.clip(p.transform(X[te]), 0, np.pi)
                g = GridSearchCV(SVC(kernel="rbf"), {"gamma": B.G_GRID, "C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ztr, y[tr])
                rows.append(dict(pre=kind, seed=seed, fold=f, model="rbf", roc_auc=roc_auc_score(y[te], g.best_estimator_.decision_function(Zte))))
                best = None
                for t in D.T_GRID:
                    Str = D.states(D.heis, Ztr, t)
                    Ktr, _ = D.grams("proj", Str, Str[:1])
                    gs = GridSearchCV(SVC(kernel="precomputed"), {"C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ktr, y[tr])
                    if best is None or gs.best_score_ > best[0]:
                        best = (gs.best_score_, t, gs.best_params_["C"], Str)
                _, t, C, Str = best
                Ktr, Kte = D.grams("proj", Str, D.states(D.heis, Zte, t))
                m = SVC(kernel="precomputed", C=C).fit(Ktr, y[tr])
                rows.append(dict(pre=kind, seed=seed, fold=f, model="heis-proj", roc_auc=roc_auc_score(y[te], m.decision_function(Kte))))
            print(kind, seed, "done", flush=True)
    df = pd.DataFrame(rows); df.to_csv(os.path.join(B.RES, "step03_skew_test.csv"), index=False)
    m = df.groupby(["pre", "model"]).roc_auc.mean().unstack()
    gain = float(m.loc["quantile"].mean() - m.loc["none"].mean())
    dec = dict(table=m.round(4).to_dict(), mean_gain=round(gain, 4), rule="adopt quantile if mean gain > 0.003",
               decision="quantile" if gain > 0.003 else "none")
    json.dump(dec, open(os.path.join(B.RES, "step03_skew_decision.json"), "w"), indent=2)
    print(m.round(4)); print(dec)


if __name__ == "__main__":
    main()
