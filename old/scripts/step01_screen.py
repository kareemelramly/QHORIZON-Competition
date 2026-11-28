"""Step 1 dataset screen (Phase A table + gap screen + route check).

    python scripts/step01_screen.py            # all candidates
Writes results/step01_screen_folds.csv, results/step01_screen_summary.csv,
results/step01_screen_env.json.

Probe protocol (screening only, NOT the experiment protocol):
- Probe seed 777 (E1 seeds must differ). Stratified subsample to N <= 1000 if larger.
- One stratified 5-fold split per dataset, shared by every model.
- Pipeline fit on training rows only: median impute, one-hot categoricals,
  standardise, PCA to 4 components (if more than 4 inputs), MinMax to [0, pi], clip.
- Same 4 features for all models. Default hyperparameters everywhere (C=1,
  gamma='scale', k=5): equal (zero) search budget.
- Quantum kernels (4 qubits, fidelity, statevector route, Brief 10.2):
    angle: RY(x_i) per qubit (product state), K = prod cos^2((x_i - x'_i)/2)
    zz:    reps=2 of [H, P(2 x_i)] then linear ZZ terms CNOT-P(2(pi-x_i)(pi-x_j))-CNOT
           (Havlicek et al. 2019, arXiv:1804.11326; phi convention as in Qiskit's
           ZZFeatureMap docs https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.circuit.library.zz_feature_map)
- Gap = AUC(best quantum) - AUC(best classical), best by mean over folds.
  Criterion (reviewer, Step 0): |gap| > std of the best classical model's fold AUCs.
"""
import hashlib, json, os, platform, sys, time
from importlib.metadata import version

import numpy as np
import pandas as pd
import pennylane as qml
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, MinMaxScaler, OneHotEncoder, StandardScaler
from sklearn.svm import SVC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROBE_SEED, N_CAP, K_FEAT = 777, 1000, 4
PMLB = "https://media.githubusercontent.com/media/EpistasisLab/pmlb/7c1f4bdc00136dc2e55c87fa6b8ba6e8af6d1a68/datasets/{0}/{0}.tsv.gz"

CANDIDATES = {
    "heart_disease_cleveland": dict(domain="health", file="heart_disease_cleveland.tsv.gz",
        sha="f901a05ccbd6bd1701b83ea8baa1c454be72cb8c41b00e2cec1bb09d6154e691",
        cat=["chest_pain_type", "resting_ecg_results", "exercise_st_slope", "thallium_stress_test"]),
    "saheart": dict(domain="health", file="saheart.tsv.gz",
        sha="bd0e747cb0a16d9f68843ccd6fa0b0d382bb21f2c83ccbc222712426ee42274b", cat=[]),
    "ionosphere": dict(domain="physics (radar)", file="ionosphere.tsv.gz",
        sha="adb6fc877404f2b55f6d59fc7322265c733f5cf0ae6d7c2e52c3468733630023", cat=[]),
    "magic": dict(domain="physics (gamma telescope)", file="magic.tsv.gz",
        sha="c823ea26d676538f9194d41f290798ff2f3fe59255c340418fd9439d8fc9c07f", cat=[]),
    "credit_approval_germany": dict(domain="finance", file="credit_approval_germany.tsv.gz",
        sha="93e819f4b2d26df1cd5eb9805bd2fe15767941c6c8d66c58eba86d9249cb8ce1",
        cat=["purpose", "credit_guarantee", "credit_history", "other_credits", "personal_status",
             "housing_status", "checking_account_status", "savings_account_status", "assets"]),
    "phoneme": dict(domain="speech", file="phoneme.tsv.gz",
        sha="2e1c31a2c560f3539be5bda1084939765c80ddd814bd6919fd8a3465f9b8aee6", cat=[]),
    "pima (reference)": dict(domain="health", file="pima.csv",
        sha="6bfe5d0f379d17a0e0819b996407e3c09bf80febd4287f2ed212190dfff154af", cat=[]),
}
PIMA_COLS = ["pregnancies", "glucose", "blood_pressure", "skin_thickness", "insulin", "bmi",
             "pedigree", "age", "target"]
PIMA_ZERO_MISSING = ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi"]


def load(name):
    c = CANDIDATES[name]
    path = os.path.join(RAW, c["file"])
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != c["sha"]:
        raise ValueError(f"{name}: SHA-256 mismatch {h}")
    if c["file"] == "pima.csv":
        d = pd.read_csv(path, header=None, names=PIMA_COLS)
        d[PIMA_ZERO_MISSING] = d[PIMA_ZERO_MISSING].replace(0, np.nan)
    else:
        d = pd.read_csv(path, sep="\t")
    y = d.pop("target").to_numpy().astype(int)
    return d, y


def preprocessor(X, cat, reduce_to):
    num = [c for c in X.columns if c not in cat]
    ct = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), cat),
    ])
    steps = [("ct", ct), ("std", StandardScaler())]
    if reduce_to is not None:
        steps.append(("pca", PCA(n_components=reduce_to, random_state=PROBE_SEED)))
    steps += [("mm", MinMaxScaler(feature_range=(0, np.pi))),
              ("clip", FunctionTransformer(lambda Z: np.clip(Z, 0, np.pi)))]
    return Pipeline(steps)


WIRES = list(range(K_FEAT))
DEV = qml.device("default.qubit", wires=K_FEAT)


def angle_map(x):
    for w in WIRES:
        qml.RY(x[..., w], wires=w)


def zz_map(x):
    for _ in range(2):
        for w in WIRES:
            qml.Hadamard(w)
            qml.PhaseShift(2 * x[..., w], wires=w)
        for i in range(K_FEAT - 1):
            qml.CNOT([i, i + 1])
            qml.PhaseShift(2 * (np.pi - x[..., i]) * (np.pi - x[..., i + 1]), wires=i + 1)
            qml.CNOT([i, i + 1])


FMAPS = {"angle": angle_map, "zz": zz_map}


def states(fmap, X):
    @qml.qnode(DEV)
    def circ(x):
        FMAPS[fmap](x)
        return qml.state()
    return np.asarray(circ(X))  # parameter broadcasting: one batched simulation


def gram(Sa, Sb):
    return np.abs(Sa.conj() @ Sb.T) ** 2


def route_check(fmap, X):
    """Compare 5 statevector entries with the compute-uncompute circuit P(0...0)."""
    @qml.qnode(DEV)
    def cu(x1, x2):
        FMAPS[fmap](x1)
        qml.adjoint(FMAPS[fmap])(x2)
        return qml.probs(wires=WIRES)
    S = states(fmap, X[:6])
    K = gram(S, S)
    pairs = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    return max(abs(K[i, j] - float(cu(X[i], X[j])[0])) for i, j in pairs)


def scores(model_kind, Ztr, ytr, Zte, yte, cache):
    t0 = time.perf_counter()
    if model_kind in FMAPS:
        Str, Ste = states(model_kind, Ztr), states(model_kind, Zte)
        Ktr, Kte = gram(Str, Str), gram(Ste, Str)
        cache[model_kind] = Ktr
        m = SVC(kernel="precomputed", C=1.0).fit(Ktr, ytr)
        s, p = m.decision_function(Kte), m.predict(Kte)
    else:
        m = {"logreg": LogisticRegression(C=1.0, max_iter=5000),
             "rbf": SVC(kernel="rbf", C=1.0, gamma="scale"),
             "knn": KNeighborsClassifier(n_neighbors=5)}[model_kind].fit(Ztr, ytr)
        s = m.predict_proba(Zte)[:, 1] if model_kind == "knn" else m.decision_function(Zte)
        p = m.predict(Zte)
    return roc_auc_score(yte, s), balanced_accuracy_score(yte, p), time.perf_counter() - t0


def main():
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    rows, summ = [], []
    for name, c in CANDIDATES.items():
        X, y = load(name)
        n_full, d_raw = X.shape
        cat = c["cat"]
        n_missing_rows = int(X.isna().any(axis=1).sum())
        # Phase A difficulty signal: 5-fold LogReg balanced accuracy, all features standardised
        diff = cross_val_score(Pipeline([("pre", preprocessor(X, cat, None)), ("lr", LogisticRegression(max_iter=5000))]),
                               X, y, cv=StratifiedKFold(5, shuffle=True, random_state=PROBE_SEED),
                               scoring="balanced_accuracy")
        d_enc = preprocessor(X, cat, None).fit_transform(X).shape[1]
        # Probe subsample
        rng = np.random.default_rng(PROBE_SEED)
        idx = np.arange(n_full)
        if n_full > N_CAP:
            idx = np.concatenate([rng.choice(np.flatnonzero(y == k), round(N_CAP * np.mean(y == k)), replace=False)
                                  for k in np.unique(y)])
            idx.sort()
        Xs, ys = X.iloc[idx].reset_index(drop=True), y[idx]
        red = K_FEAT if d_enc > K_FEAT else None
        skf = StratifiedKFold(5, shuffle=True, random_state=PROBE_SEED)
        conc = []
        for f, (tr, te) in enumerate(skf.split(Xs, ys)):
            pre = preprocessor(Xs, cat, red).fit(Xs.iloc[tr])
            Ztr, Zte = pre.transform(Xs.iloc[tr]), pre.transform(Xs.iloc[te])
            cache = {}
            for mk in ["logreg", "rbf", "knn", "angle", "zz"]:
                auc, bacc, t = scores(mk, Ztr, ys[tr], Zte, ys[te], cache)
                rows.append(dict(dataset=name, fold=f, model=mk, roc_auc=auc, bal_acc=bacc, seconds=t,
                                 n_train=len(tr)))
            for mk, K in cache.items():
                off = K[~np.eye(len(K), dtype=bool)]
                conc.append((mk, off.mean()))
            if f == 0:
                rc = max(route_check("angle", Ztr), route_check("zz", Ztr))
        df = pd.DataFrame([r for r in rows if r["dataset"] == name])
        m = df.groupby("model")[["roc_auc", "bal_acc"]].agg(["mean", "std"])
        best_c = m.loc[["logreg", "rbf", "knn"], ("roc_auc", "mean")].idxmax()
        best_q = m.loc[["angle", "zz"], ("roc_auc", "mean")].idxmax()
        a = df[df.model == best_q].sort_values("fold").roc_auc.to_numpy()
        b = df[df.model == best_c].sort_values("fold").roc_auc.to_numpy()
        gap, gap_sd = (a - b).mean(), (a - b).std(ddof=1)
        sd_c = m.loc[best_c, ("roc_auc", "std")]
        cm = pd.DataFrame(conc, columns=["k", "v"]).groupby("k").v.mean()
        summ.append(dict(
            dataset=name, domain=c["domain"], n=n_full, n_probe=len(idx), d_raw=d_raw, n_categorical=len(cat),
            d_encoded=d_enc, reduction=f"PCA {d_enc}->{K_FEAT}" if red else "none",
            pos_rate=round(float(np.mean(y)), 3), rows_with_missing=n_missing_rows,
            logreg_bal_acc_all_feats=round(diff.mean(), 3),
            **{f"auc_{k}": round(m.loc[k, ("roc_auc", "mean")], 3) for k in ["logreg", "rbf", "knn", "angle", "zz"]},
            **{f"bacc_{k}": round(m.loc[k, ("bal_acc", "mean")], 3) for k in ["logreg", "rbf", "knn", "angle", "zz"]},
            best_classical=best_c, best_quantum=best_q, gap_auc=round(gap, 3), gap_fold_sd=round(gap_sd, 3),
            best_classical_fold_sd=round(sd_c, 3), passes_gap=bool(abs(gap) > sd_c),
            zz_minus_best_classical=round(m.loc["zz", ("roc_auc", "mean")] - m.loc[best_c, ("roc_auc", "mean")], 3),
            angle_minus_best_classical=round(m.loc["angle", ("roc_auc", "mean")] - m.loc[best_c, ("roc_auc", "mean")], 3),
            mean_offdiag_K_angle=round(cm.get("angle", np.nan), 3), mean_offdiag_K_zz=round(cm.get("zz", np.nan), 3),
            route_check_max_abs_diff=float(rc),
            quantum_seconds_per_fold=round(df[df.model.isin(["angle", "zz"])].seconds.sum() / 5, 2),
        ))
        print(f"{name}: gap {gap:+.3f} (classical fold sd {sd_c:.3f}) pass={abs(gap) > sd_c}", flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "results", "step01_screen_folds.csv"), index=False)
    S = pd.DataFrame(summ)
    S.to_csv(os.path.join(ROOT, "results", "step01_screen_summary.csv"), index=False)
    env = dict(python=sys.version.split()[0], platform=platform.platform(), probe_seed=PROBE_SEED,
               versions={p: version(p) for p in ["pennylane", "numpy", "scipy", "scikit-learn", "pandas"]},
               data_sha256={k: v["sha"] for k, v in CANDIDATES.items()}, pmlb_commit="7c1f4bdc00136dc2e55c87fa6b8ba6e8af6d1a68")
    json.dump(env, open(os.path.join(ROOT, "results", "step01_screen_env.json"), "w"), indent=2)
    with pd.option_context("display.width", 250, "display.max_columns", 50):
        print(S.T)


if __name__ == "__main__":
    main()
