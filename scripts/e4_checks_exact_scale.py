"""Step 10 follow-up to the spectral check (labelled post-hoc diagnostic): the same truncation at the EXACT-tuned scale s,
where the noisy fit would have to live if shots did not move the operating point. 15 folds, zz-fid, n = 10, 1000 shots.
Also the linearisation error of the Pauli features at t = 0.05 and 0.03 for n = 4, 10.
    python scripts/e4_checks_exact_scale.py"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.svm import SVC
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from qhorizon import data, evaluate, stats, quantum_kernels as Q
X, y = data.load_experiment()
E2 = pd.read_csv("results/e2_folds.csv").query("model == 'zz-fid'").set_index(["seed", "fold"])
C_GRID = (0.1, 1, 10, 100, 1000)
def fit_auc(Ktr, Kte, ytr, yte, seed=5151, clip=False):
    sp = list(StratifiedKFold(5, shuffle=True, random_state=seed).split(Ktr, ytr)); best = (-1, 1)
    prep = Q.clip_psd if clip else (lambda K: K)
    for C in C_GRID:
        sc = np.mean([roc_auc_score(ytr[v], SVC(kernel="precomputed", C=C).fit(prep(Ktr[np.ix_(t, t)]), ytr[t]).decision_function(Ktr[np.ix_(v, t)])) for t, v in sp])
        if sc > best[0]: best = (sc, C)
    m = SVC(kernel="precomputed", C=best[1]).fit(prep(Ktr), ytr)
    return roc_auc_score(yte, m.decision_function(Kte)), best[1]
rng = np.random.default_rng(78); rows = []; t0 = time.perf_counter()
for seed, f, tr, te in evaluate.outer_splits(y):
    Ztr, Zte = evaluate.transform_fold(X, tr, te); ytr, yte = y[tr], y[te]
    s = json.loads(E2.loc[(seed, f), "best_params"])["scale"]
    fm = Q.FeatureMap("zz", 10); Str, Ste = fm.states(Ztr, s), fm.states(Zte, s)
    K, Kt = Q.fidelity_gram(Str, Str), Q.fidelity_gram(Ste, Str); N = len(K)
    Kn = Q.shots_fidelity(K, 1000, rng); Ktn = Q.shots_fidelity(Kt, 1000, rng, symmetric=False)
    nrm = float(np.abs(np.linalg.eigvalsh(Kn - K)).max())
    w, V = np.linalg.eigh((K + K.T) / 2); w, V = w[::-1], V[:, ::-1]; keep = w > nrm; Vk = V[:, keep]
    a_exact, C_e = fit_auc(K, Kt, ytr, yte); a_noisy, C_n = fit_auc(Kn, Ktn, ytr, yte, clip=True)
    a_tr, C_t = fit_auc((Vk * w[keep]) @ Vk.T, Kt @ Vk @ Vk.T, ytr, yte)
    rows.append(dict(seed=seed, fold=f, s=s, noise_norm=nrm, top_eig=float(w[0]), k_kept=int(keep.sum()), eig_k185=float(w[184]),
                     auc_exact=a_exact, auc_trunc=a_tr, auc_noisy_fixed_s=a_noisy, C_exact=C_e, C_trunc=C_t, C_noisy=C_n))
    print(f"fold {seed}/{f} s={s} k={keep.sum()} exact {a_exact:.4f} trunc {a_tr:.4f} noisy@s {a_noisy:.4f} (C {C_n}) | {time.perf_counter()-t0:.0f}s", flush=True)
B = pd.DataFrame(rows); B.to_csv("results/e4_spectral_truncation_exact_s.csv", index=False)
out = {k: float(B[k].mean()) for k in ("auc_exact", "auc_trunc", "auc_noisy_fixed_s", "noise_norm", "k_kept")}
for a, b in (("auc_trunc", "auc_noisy_fixed_s"), ("auc_trunc", "auc_exact"), ("auc_exact", "auc_noisy_fixed_s")):
    c = stats.nb_ci((B[a] - B[b]).values, 800, 200); out[f"{a}_minus_{b}"] = dict(mean=c["mean"], lo=c["ci_low"], hi=c["ci_high"])
print(json.dumps(out, indent=1), flush=True)
# linearisation error at smaller t
s0, f0, tr, te = next(evaluate.outer_splits(y)); Z0, _ = evaluate.transform_fold(X, tr, te); y0 = y[tr]
a = np.array([abs(roc_auc_score(y0, Z0[:, j]) - 0.5) for j in range(10)]); lin = []
for n in (4, 10):
    cols = np.sort(np.argsort(-a, kind="stable")[:n]); Zn = Z0[:, cols]; fmn = Q.FeatureMap("heisenberg", n)
    A = Q.heisenberg_jacobian(n); P0 = Q.pauli_features(fmn.states(np.zeros((1, n)), 1.0), n)[0]
    for t in (0.1, 0.05, 0.03, 0.01):
        P = Q.pauli_features(fmn.states(Zn, t), n); err = np.linalg.norm(P - (P0 + t * (Zn @ A.T)), axis=1) / np.linalg.norm(t * (Zn @ A.T), axis=1)
        lin.append(dict(n=n, t=t, lin_err_median=float(np.median(err))))
L = pd.DataFrame(lin); L.to_csv("results/e4_linearisation_vs_t.csv", index=False); print(L.round(4).to_string())
json.dump(out, open("results/step10_checks2.json", "w"), indent=1); print("DONE", flush=True)
