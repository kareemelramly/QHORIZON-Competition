"""Step 1 Phase B: tuned, paired feasibility probe at native width (protocol fixed in
DATASET_SELECTION.md, 2026-11-27 03:30, before this script ran).

    python scripts/select_dataset_probe.py
Outputs: results/step01_phaseB_folds.csv, results/step01_phaseB_summary.csv,
results/step01_phaseB_selected.csv, results/step01_phaseB_subsample_<name>.csv,
results/step01_phaseB_vqc_timing.json, results/step01_phaseB_env.json

Tuning note: inner folds reuse the outer-train preprocessing (fit on outer-train rows
only). This touches no test data; it applies equally to every model.
Nadeau & Bengio (2003), "Inference for the generalization error", Machine Learning 52:239-281.
"""
import json, os, platform, sys, time
from importlib.metadata import version

import numpy as np
import pandas as pd
import pennylane as qml
from pennylane import numpy as pnp
from scipy import stats
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from select_screen_common import load  # same SHA-checked loader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
SEEDS = [777, 778, 779]
N_CAP = 1000
DATASETS = ["magic", "saheart", "phoneme"]
S_GRID = [0.01, 0.03, 0.1, 0.3, 1.0]
C_GRID = [0.1, 1, 10, 100, 1000]
G_GRID = [0.01, 0.03, 0.1, 0.3, 1.0]
LR_GRID = list(np.logspace(-3, 3, 25))
K_GRID = list(range(1, 50, 2))
INNER_SEED = 4242


def pre():
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("std", StandardScaler()),
                     ("mm", MinMaxScaler(feature_range=(0, np.pi)))])


def make_maps(n):
    wires = list(range(n))

    def angle(x, s):
        for w in wires:
            qml.RY(s * x[..., w], wires=w)

    def zz(x, s):  # Havlicek et al. 2019; pair term (pi - s x_i)(pi - s x_j), linear, reps=2
        for _ in range(2):
            for w in wires:
                qml.Hadamard(w)
                qml.PhaseShift(2 * s * x[..., w], wires=w)
            for i in range(n - 1):
                qml.CNOT([i, i + 1])
                qml.PhaseShift(2 * (np.pi - s * x[..., i]) * (np.pi - s * x[..., i + 1]), wires=i + 1)
                qml.CNOT([i, i + 1])
    return {"angle": angle, "zz": zz}, wires


def states(fmap, X, s, dev):
    @qml.qnode(dev)
    def c(x):
        fmap(x, s)
        return qml.state()
    return np.asarray(c(X))


def route_check(fmap, X, s, dev, wires):
    @qml.qnode(dev)
    def cu(a, b):
        fmap(a, s)
        qml.adjoint(fmap)(b, s)
        return qml.probs(wires=wires)
    S = states(fmap, X[:6], s, dev)
    K = np.abs(S.conj() @ S.T) ** 2
    return max(abs(K[i, i + 1] - float(cu(X[i], X[i + 1])[0])) for i in range(5))


def offdiag_mean(K):
    return float(K[~np.eye(len(K), dtype=bool)].mean())


def nb_test(d, n_tr, n_te):
    """Nadeau-Bengio corrected paired t over J paired fold differences d."""
    J = len(d)
    var = np.var(d, ddof=1) * (1 / J + n_te / n_tr)
    t = d.mean() / np.sqrt(var)
    return float(t), float(2 * stats.t.sf(abs(t), J - 1))


def run_dataset(name):
    X, y = load(name)
    X = X.to_numpy(dtype=float)
    idx = np.arange(len(y))
    if len(y) > N_CAP:
        rng = np.random.default_rng(SEEDS[0])
        idx = np.sort(np.concatenate([rng.choice(np.flatnonzero(y == k), round(N_CAP * np.mean(y == k)), replace=False)
                                      for k in np.unique(y)]))
    pd.DataFrame({"row_index": idx}).to_csv(os.path.join(RES, f"step01_phaseB_subsample_{name}.csv"), index=False)
    X, y = X[idx], y[idx]
    n = X.shape[1]
    assert n <= 10
    maps, wires = make_maps(n)
    dev = qml.device("default.qubit", wires=n)
    inner = StratifiedKFold(5, shuffle=True, random_state=INNER_SEED)
    rows, sel, extra = [], [], {}
    for seed in SEEDS:
        for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y)):
            p = pre().fit(X[tr])
            Ztr, Zte = np.clip(p.transform(X[tr]), 0, np.pi), np.clip(p.transform(X[te]), 0, np.pi)
            ytr, yte = y[tr], y[te]
            # quantum: loop s, GridSearch over C on precomputed Gram
            for mk, fmap in maps.items():
                t0 = time.perf_counter(); best = None
                for s in S_GRID:
                    Str = states(fmap, Ztr, s, dev)
                    Ktr = np.abs(Str.conj() @ Str.T) ** 2
                    g = GridSearchCV(SVC(kernel="precomputed"), {"C": C_GRID}, scoring="roc_auc", cv=inner).fit(Ktr, ytr)
                    if best is None or g.best_score_ > best[0]:
                        best = (g.best_score_, s, g.best_params_["C"], Str, Ktr)
                    if s == 1.0 and seed == SEEDS[0] and f == 0:
                        extra[f"offdiag_{mk}_s1"] = offdiag_mean(Ktr)
                _, s, C, Str, Ktr = best
                Kte = np.abs(states(fmap, Zte, s, dev).conj() @ Str.T) ** 2
                m = SVC(kernel="precomputed", C=C).fit(Ktr, ytr)
                sc, pr = m.decision_function(Kte), m.predict(Kte)
                rows.append(dict(dataset=name, seed=seed, fold=f, model=mk, roc_auc=roc_auc_score(yte, sc),
                                 bal_acc=balanced_accuracy_score(yte, pr), seconds=time.perf_counter() - t0,
                                 n_train=len(tr), n_test=len(te)))
                sel.append(dict(dataset=name, seed=seed, fold=f, model=mk, s=s, C=C, offdiag_selected=offdiag_mean(Ktr)))
                if seed == SEEDS[0] and f == 0:
                    extra[f"route_{mk}"] = route_check(fmap, Ztr, s, dev, wires)
                    t1 = time.perf_counter(); states(fmap, np.vstack([Ztr, Zte]), s, dev)
                    extra[f"state_time_{mk}_N{len(y)}_s"] = time.perf_counter() - t1
            for mk, est, grid in [("rbf", SVC(kernel="rbf"), {"gamma": G_GRID, "C": C_GRID}),
                                  ("logreg", LogisticRegression(max_iter=5000), {"C": LR_GRID}),
                                  ("knn", KNeighborsClassifier(), {"n_neighbors": K_GRID})]:
                t0 = time.perf_counter()
                g = GridSearchCV(est, grid, scoring="roc_auc", cv=inner).fit(Ztr, ytr)
                b = g.best_estimator_
                sc = b.predict_proba(Zte)[:, 1] if mk == "knn" else b.decision_function(Zte)
                rows.append(dict(dataset=name, seed=seed, fold=f, model=mk, roc_auc=roc_auc_score(yte, sc),
                                 bal_acc=balanced_accuracy_score(yte, b.predict(Zte)),
                                 seconds=time.perf_counter() - t0, n_train=len(tr), n_test=len(te)))
                sel.append(dict(dataset=name, seed=seed, fold=f, model=mk, **{k: v for k, v in g.best_params_.items()}))
        print(f"  {name} seed {seed} done", flush=True)
    return rows, sel, extra


def summarize(df, name, extra, sel):
    d = df[df.dataset == name]
    m = d.groupby("model")[["roc_auc", "bal_acc"]].agg(["mean", "std"])
    bc = m.loc[["logreg", "rbf", "knn"], ("roc_auc", "mean")].idxmax()
    bq = m.loc[["angle", "zz"], ("roc_auc", "mean")].idxmax()
    key = ["seed", "fold"]
    A = d[d.model == bq].sort_values(key).roc_auc.to_numpy()
    B = d[d.model == bc].sort_values(key).roc_auc.to_numpy()
    n_tr, n_te = d.n_train.iloc[0], d.n_test.iloc[0]
    t, p = nb_test(A - B, n_tr, n_te)
    out = dict(dataset=name, n_qubits=None, n_probe=int(n_tr + n_te), best_classical=bc, best_quantum=bq,
               gap_auc=round(float((A - B).mean()), 4), t_corrected=round(t, 2), p_corrected=round(p, 4),
               passes_gap_rule=bool(abs(t) > 2))
    for mk in ["logreg", "rbf", "knn", "angle", "zz"]:
        out[f"auc_{mk}"] = round(m.loc[mk, ("roc_auc", "mean")], 3)
        out[f"auc_sd_{mk}"] = round(m.loc[mk, ("roc_auc", "std")], 3)
        out[f"bacc_{mk}"] = round(m.loc[mk, ("bal_acc", "mean")], 3)
    for mk in ["angle", "zz"]:
        Q = d[d.model == mk].sort_values(key).roc_auc.to_numpy()
        tq, pq = nb_test(Q - B, n_tr, n_te)
        out[f"{mk}_minus_best_c"] = round(float((Q - B).mean()), 4)
        out[f"{mk}_t_corrected"] = round(tq, 2)
        sq = sel[(sel.dataset == name) & (sel.model == mk)]
        out[f"{mk}_s_counts"] = json.dumps(sq.s.value_counts().sort_index().to_dict())
        out[f"{mk}_offdiag_selected"] = round(sq.offdiag_selected.mean(), 3)
    R = d[d.model == "rbf"].sort_values(key).roc_auc.to_numpy()
    An = d[d.model == "angle"].sort_values(key).roc_auc.to_numpy()
    out["angle_minus_rbf"] = round(float((An - R).mean()), 4)
    out.update({k: (round(v, 4) if isinstance(v, float) else v) for k, v in extra.items()})
    out["quantum_seconds_per_outer_fold"] = round(d[d.model.isin(["angle", "zz"])].seconds.sum() / len(A), 1)
    return out


def vqc_epoch_timing():
    """One epoch, 10 qubits, MAGIC: RY encoding, 2 layers Rot + linear CNOT, readout sum w_i<Z_i> + b."""
    X, y = load("magic")
    idx = pd.read_csv(os.path.join(RES, "step01_phaseB_subsample_magic.csv")).row_index.to_numpy()
    X, y = X.to_numpy(float)[idx], y[idx]
    tr = np.arange(800)
    Z = np.clip(pre().fit(X[tr]).transform(X[tr]), 0, np.pi)
    n, L = 10, 2
    dev = qml.device("lightning.qubit", wires=n)

    @qml.qnode(dev, diff_method="adjoint")
    def circ(x, W):
        for w in range(n):
            qml.RY(x[w], wires=w)
        for l in range(L):
            for w in range(n):
                qml.Rot(*W[l, w], wires=w)
            for w in range(n - 1):
                qml.CNOT([w, w + 1])
        return [qml.expval(qml.PauliZ(w)) for w in range(n)]

    rng = np.random.default_rng(2026)
    W = pnp.array(rng.uniform(0, 2 * np.pi, (L, n, 3)), requires_grad=True)
    v = pnp.array(rng.normal(0, 0.1, n), requires_grad=True)
    b = pnp.array(0.0, requires_grad=True)
    opt = qml.AdamOptimizer(0.05)
    yy = y[tr].astype(float)

    def loss(W, v, b, xb, yb):
        tot = 0.0
        for x, t in zip(xb, yb):
            z = pnp.dot(v, pnp.stack(circ(x, W))) + b
            pz = 1 / (1 + pnp.exp(-z))
            tot = tot - (t * pnp.log(pz + 1e-9) + (1 - t) * pnp.log(1 - pz + 1e-9))
        return tot / len(xb)

    t0 = time.perf_counter(); losses = []
    for s in range(0, 800, 32):
        (W, v, b, _, _), l = opt.step_and_cost(loss, W, v, b, Z[s:s + 32], yy[s:s + 32])
        losses.append(float(l))
    return dict(n_qubits=n, layers=L, n_train=800, batch=32, steps=len(losses),
                epoch_seconds=round(time.perf_counter() - t0, 1), first_loss=round(losses[0], 4),
                last_loss=round(losses[-1], 4))


def main():
    os.makedirs(RES, exist_ok=True)
    allrows, allsel, summ = [], [], []
    for name in DATASETS:
        t0 = time.perf_counter()
        rows, sel, extra = run_dataset(name)
        allrows += rows; allsel += sel
        df, sd = pd.DataFrame(allrows), pd.DataFrame(allsel)
        o = summarize(df, name, extra, sd)
        o["n_qubits"] = int(load(name)[0].shape[1])
        o["wall_seconds"] = round(time.perf_counter() - t0, 1)
        summ.append(o)
        print(json.dumps(o, indent=1), flush=True)
    pd.DataFrame(allrows).to_csv(os.path.join(RES, "step01_phaseB_folds.csv"), index=False)
    pd.DataFrame(allsel).to_csv(os.path.join(RES, "step01_phaseB_selected.csv"), index=False)
    pd.DataFrame(summ).to_csv(os.path.join(RES, "step01_phaseB_summary.csv"), index=False)
    vt = vqc_epoch_timing()
    print(vt)
    json.dump(vt, open(os.path.join(RES, "step01_phaseB_vqc_timing.json"), "w"), indent=2)
    json.dump(dict(python=sys.version.split()[0], platform=platform.platform(), seeds=SEEDS, inner_seed=INNER_SEED,
                   grids=dict(s=S_GRID, C=C_GRID, gamma=G_GRID, lr_C="logspace(-3,3,25)", knn_k="1..49 odd"),
                   versions={p: version(p) for p in ["pennylane", "pennylane_lightning", "numpy", "scipy", "scikit-learn"]}),
              open(os.path.join(RES, "step01_phaseB_env.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
