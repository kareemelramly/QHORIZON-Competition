"""Step 2 round 1: choose the headline 10-qubit quantum model on the DEVELOPMENT set
(the 1000 screened MAGIC rows; never used in E1 to E6). Protocol and predictions fixed in
PREDICTIONS.md, Revision 2 (2026-11-27 04:00), before this script ran.

    python scripts/select_headline_model.py
Outputs: results/step02_dev_folds.csv, results/step02_dev_summary.csv, results/step02_dev_diagnostics.json

Encodings/kernels:
- angle, ZZ (Havlicek et al. 2019) fidelity kernels: as in select_dataset_probe.py
- Heisenberg (Bowles, Ahmed & Schuld 2024, arXiv:2403.07059, App. C10; Huang et al. 2021):
  fixed random single-qubit rotations, then L layers of exp(-i (t/L) x_j (XX+YY+ZZ)) on ring pairs.
  Ring on 10 qubits instead of the paper's d+1 = 11 qubits (competition limit 10).
- Projected (density) kernel: exp(-gamma * sum_k sum_P (tr[P rho_k(x)] - tr[P rho_k(x')])^2),
  gamma = 1/(Var(phi) * dim(phi)) from training rows (Huang et al. 2021 default, as in Bowles C24).
"""
import json, os, sys, time
import numpy as np
import pandas as pd
import pennylane as qml
from sklearn.metrics import pairwise, roc_auc_score, roc_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.svm import SVC

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import select_dataset_probe as B

N = 10
WIRES = list(range(N))
DEV = qml.device("default.qubit", wires=N)
S_GRID = B.S_GRID                      # angle / ZZ scale
T_GRID = [0.03, 0.1, 0.3, 1.0, 3.0]    # Heisenberg evolution time
L_TROT = 3
ROT = np.random.default_rng(2026).uniform(0, 2 * np.pi, (N, 3))
RES = B.RES


def angle(x, s):
    for w in WIRES:
        qml.RY(s * x[..., w], wires=w)


def zz_generic(pair):
    def f(x, s):
        for _ in range(2):
            for w in WIRES:
                qml.Hadamard(w)
                qml.PhaseShift(2 * s * x[..., w], wires=w)
            for i in range(N - 1):
                qml.CNOT([i, i + 1])
                qml.PhaseShift(pair(x[..., i], x[..., i + 1], s), wires=i + 1)
                qml.CNOT([i, i + 1])
    return f


zz = zz_generic(lambda a, b, s: 2 * (np.pi - s * a) * (np.pi - s * b))
zz_noquad = zz_generic(lambda a, b, s: 2 * (np.pi ** 2 - np.pi * s * (a + b)))
zz_fixed = zz_generic(lambda a, b, s: 2 * np.pi ** 2 + 0 * a)


def heis(x, t):
    for w in WIRES:
        qml.Rot(*ROT[w], wires=w)
    for _ in range(L_TROT):
        for j in WIRES:
            k = (j + 1) % N
            th = 2 * (t / L_TROT) * x[..., j]   # IsingXX(phi) = exp(-i phi/2 XX)
            qml.IsingXX(th, wires=[j, k]); qml.IsingYY(th, wires=[j, k]); qml.IsingZZ(th, wires=[j, k])


def states(fmap, X, s):
    @qml.qnode(DEV)
    def c(x):
        fmap(x, s)
        return qml.state()
    return np.asarray(c(X))


def pauli_features(S):
    """1-RDM Pauli expectations <X_k>, <Y_k>, <Z_k> for every qubit from statevectors (N, 2^n)."""
    psi = S.reshape((len(S),) + (2,) * N)
    out = []
    for k in range(N):
        a = np.moveaxis(psi, k + 1, 1).reshape(len(S), 2, -1)
        rho = np.einsum("nam,nbm->nab", a, a.conj())
        out += [2 * rho[:, 0, 1].real, -2 * rho[:, 0, 1].imag, (rho[:, 0, 0] - rho[:, 1, 1]).real]
    return np.stack(out, axis=1)


def fid(Sa, Sb):
    return np.abs(Sa.conj() @ Sb.T) ** 2


CANDS = {  # name: (fmap, grid, kernel type)
    "angle-fid": (angle, S_GRID, "fid"), "zz-fid": (zz, S_GRID, "fid"), "heis-fid": (heis, T_GRID, "fid"),
    "heis-proj": (heis, T_GRID, "proj"), "zz-proj": (zz, S_GRID, "proj"),
    "zz-noquad": (zz_noquad, S_GRID, "fid"), "zz-fixedpair": (zz_fixed, S_GRID, "fid"),
}


def grams(kind, Str, Ste):
    if kind == "fid":
        return fid(Str, Str), fid(Ste, Str)
    Ptr, Pte = pauli_features(Str), pauli_features(Ste)
    g = 1.0 / (Ptr.var() * Ptr.shape[1])
    return np.exp(-g * pairwise.euclidean_distances(Ptr, squared=True)), \
        np.exp(-g * pairwise.euclidean_distances(Pte, Ptr, squared=True))


def tpr_at(y, sc, f):
    fpr, tpr, _ = roc_curve(y, sc)
    return float(np.interp(f, fpr, tpr))


def bowles_d(G, H):
    r = lambda M: (M - M.min()) / (M.max() - M.min())
    return float(np.mean((r(G) - r(H)) ** 2))


def main():
    X, y = B.load("magic"); X = X.to_numpy(float)
    idx = pd.read_csv(os.path.join(RES, "step01_phaseB_subsample_magic.csv")).row_index.to_numpy()
    X, y = X[idx], y[idx]
    inner = StratifiedKFold(5, shuffle=True, random_state=B.INNER_SEED)
    rows, diag = [], {"offdiag_heis_fid_tmax": None, "d_vs_rbf": {}, "selected": {}}
    for seed in B.SEEDS:
        for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y)):
            p = B.pre().fit(X[tr])
            Ztr, Zte = np.clip(p.transform(X[tr]), 0, np.pi), np.clip(p.transform(X[te]), 0, np.pi)
            ytr, yte = y[tr], y[te]
            t0 = time.perf_counter()
            g = GridSearchCV(SVC(kernel="rbf"), {"gamma": B.G_GRID, "C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ztr, ytr)
            sc = g.best_estimator_.decision_function(Zte)
            rows.append(dict(seed=seed, fold=f, model="rbf", roc_auc=roc_auc_score(yte, sc), tpr05=tpr_at(yte, sc, .05),
                             tpr10=tpr_at(yte, sc, .10), param=g.best_params_["gamma"], C=g.best_params_["C"],
                             seconds=time.perf_counter() - t0, n_train=len(tr), n_test=len(te)))
            Krbf = pairwise.rbf_kernel(Ztr, gamma=g.best_params_["gamma"])
            for name, (fmap, grid, kind) in CANDS.items():
                t0 = time.perf_counter(); best = None
                for s in grid:
                    Str = states(fmap, Ztr, s)
                    Ktr, _ = grams(kind, Str, Str[:1])
                    gs = GridSearchCV(SVC(kernel="precomputed"), {"C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ktr, ytr)
                    if best is None or gs.best_score_ > best[0]:
                        best = (gs.best_score_, s, gs.best_params_["C"], Str)
                    if name == "heis-fid" and s == max(grid) and seed == B.SEEDS[0] and f == 0:
                        diag["offdiag_heis_fid_tmax"] = float(Ktr[~np.eye(len(Ktr), dtype=bool)].mean())
                _, s, C, Str = best
                Ktr, Kte = grams(kind, Str, states(fmap, Zte, s))
                m = SVC(kernel="precomputed", C=C).fit(Ktr, ytr)
                sc = m.decision_function(Kte)
                rows.append(dict(seed=seed, fold=f, model=name, roc_auc=roc_auc_score(yte, sc), tpr05=tpr_at(yte, sc, .05),
                                 tpr10=tpr_at(yte, sc, .10), param=s, C=C, seconds=time.perf_counter() - t0,
                                 n_train=len(tr), n_test=len(te),
                                 offdiag=float(Ktr[~np.eye(len(Ktr), dtype=bool)].mean())))
                if seed == B.SEEDS[0] and f == 0:
                    diag["d_vs_rbf"][name] = bowles_d(Ktr, Krbf)
                    if name == "zz-fid":
                        Kzz = Ktr
                    if name in ("zz-noquad", "zz-fixedpair"):
                        diag[f"frob_corr_{name}_vs_zz_at_own_best"] = float(np.corrcoef(Ktr.ravel(), Kzz.ravel())[0, 1])
        print(f"seed {seed} done", flush=True)
    df = pd.DataFrame(rows); df.to_csv(os.path.join(RES, "step02_dev_folds.csv"), index=False)
    key = ["seed", "fold"]
    R = df[df.model == "rbf"].sort_values(key)
    summ = []
    for name in ["rbf"] + list(CANDS):
        Q = df[df.model == name].sort_values(key)
        d = Q.roc_auc.to_numpy() - R.roc_auc.to_numpy()
        t, pv = B.nb_test(d, R.n_train.iloc[0], R.n_test.iloc[0]) if name != "rbf" else (np.nan, np.nan)
        summ.append(dict(model=name, auc=round(Q.roc_auc.mean(), 4), auc_sd=round(Q.roc_auc.std(), 4),
                         minus_rbf=round(d.mean(), 4), t_corrected=round(t, 2), p=round(pv, 4),
                         tpr_at_fpr05=round(Q.tpr05.mean(), 3), tpr_at_fpr10=round(Q.tpr10.mean(), 3),
                         param_counts=json.dumps(Q.param.value_counts().sort_index().to_dict()),
                         offdiag_selected=round(Q.offdiag.mean(), 3) if "offdiag" in Q and Q.offdiag.notna().any() else None,
                         seconds_per_fold=round(Q.seconds.mean(), 1)))
    S = pd.DataFrame(summ); S.to_csv(os.path.join(RES, "step02_dev_summary.csv"), index=False)
    json.dump(diag, open(os.path.join(RES, "step02_dev_diagnostics.json"), "w"), indent=2)
    print(S.to_string()); print(json.dumps(diag, indent=1))


if __name__ == "__main__":
    main()
