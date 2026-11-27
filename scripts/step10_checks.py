"""Step 10 diagnostics from the Step 9 review (labelled post-hoc checks, never headlines):
 A. aliasing: mean ZZ kernel value vs input distance at n = 2 (s = 1 and tuned s)        [D12]
 B. spectral truncation of the exact zz-fid Gram vs the 1000-shot noisy AUC, 15 folds     [H4(f)]
 C. width bookkeeping for heis-proj: linearisation error, ||A||, effective bandwidth      [D13, D14]
    python scripts/step10_checks.py"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.svm import SVC
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from qhorizon import data, evaluate, stats, quantum_kernels as Q
X, y = data.load_experiment()
OUT = {}

def topn_cols(Z, yt, n):
    a = np.array([abs(roc_auc_score(yt, Z[:, j]) - 0.5) for j in range(Z.shape[1])])
    return np.sort(np.argsort(-a, kind="stable")[:n])

# ---------------- A. aliasing (seed 2026 fold 0 training rows)
s0, f0, tr, te = next(evaluate.outer_splits(y)); Z0, _ = evaluate.transform_fold(X, tr, te); y0 = y[tr]
c2 = topn_cols(Z0, y0, 2); Z2 = Z0[:, c2]
fm = Q.FeatureMap("zz", 2)
D = np.sqrt(((Z2[:, None] - Z2[None]) ** 2).sum(-1)); iu = np.triu_indices(len(Z2), 1); d = D[iu]
edges = np.quantile(d, np.linspace(0, 1, 13)); ali = []
for name, s in (("s=1", 1.0), ("tuned s=0.022", 0.022361)):
    S = fm.states(Z2, s); K = Q.fidelity_gram(S, S)[iu]
    b = np.clip(np.digitize(d, edges[1:-1]), 0, 11)
    m = np.array([K[b == i].mean() for i in range(12)]); dm = np.array([d[b == i].mean() for i in range(12)])
    rises = np.diff(m); ali.append(dict(setting=name, dist=dm.round(3).tolist(), mean_K=m.round(4).tolist(),
                                       n_rises=int((rises > 0.005).sum()), max_rise=float(rises.max()),
                                       spearman_K_vs_dist=float(pd.Series(K).corr(pd.Series(d), method="spearman"))))
OUT["aliasing_n2"] = ali; print("A. aliasing", json.dumps(ali, indent=1)[:1500], flush=True)
fig, ax = plt.subplots(figsize=(5.2, 3.4))
for r, c in zip(ali, ("#1A365D", "#2B6CB0")): ax.plot(r["dist"], r["mean_K"], "o-", label=r["setting"], color=c, ms=4)
ax.set_xlabel("input distance (2 features, quantile bins)"); ax.set_ylabel("mean fidelity kernel"); ax.legend(); ax.set_title("ZZ kernel vs distance, n = 2", fontsize=10)
fig.tight_layout(); fig.savefig("figures/e4_aliasing_n2.png", dpi=150); plt.close(fig)

# ---------------- B. spectral truncation, 15 folds
F4 = pd.read_csv("results/e4_folds.csv"); E2 = pd.read_csv("results/e2_folds.csv")
noisy = F4[F4.model == "zz-fid shots1000"].set_index(["seed", "fold"]); exact_ref = E2[E2.model == "zz-fid"].set_index(["seed", "fold"])
C_GRID = (0.1, 1, 10, 100, 1000)
def svm_auc(Ktr, Kte, ytr, yte, seed=5151):
    sp = list(StratifiedKFold(5, shuffle=True, random_state=seed).split(Ktr, ytr)); best = (-1, 1)
    for C in C_GRID:
        sc = np.mean([roc_auc_score(ytr[v], SVC(kernel="precomputed", C=C).fit(Ktr[np.ix_(t, t)], ytr[t]).decision_function(Ktr[np.ix_(v, t)])) for t, v in sp])
        if sc > best[0]: best = (sc, C)
    m = SVC(kernel="precomputed", C=best[1]).fit(Ktr, ytr)
    return roc_auc_score(yte, m.decision_function(Kte)), best[1]
rows = []; t0 = time.perf_counter(); shot_rng = np.random.default_rng(77)
for seed, f, tr, te in evaluate.outer_splits(y):
    Ztr, Zte = evaluate.transform_fold(X, tr, te); ytr, yte = y[tr], y[te]
    s = json.loads(noisy.loc[(seed, f), "best_params"])["scale"]
    fm = Q.FeatureMap("zz", 10); Str, Ste = fm.states(Ztr, s), fm.states(Zte, s)
    K, Kt = Q.fidelity_gram(Str, Str), Q.fidelity_gram(Ste, Str); N = len(K)
    Kn = Q.shots_fidelity(K, 1000, shot_rng); noise = Kn - K
    sig = float(np.sqrt(np.mean(K[~np.eye(N, dtype=bool)] * (1 - K[~np.eye(N, dtype=bool)]) / 1000)))
    w, V = np.linalg.eigh((K + K.T) / 2); w, V = w[::-1], V[:, ::-1]
    nrm = float(np.abs(np.linalg.eigvalsh(noise)).max()); cut_theory = 2 * sig * np.sqrt(N)
    wn = np.linalg.eigvalsh((Kn + Kn.T) / 2)
    auc_exact, C_e = svm_auc(K, Kt, ytr, yte)
    out = dict(seed=seed, fold=f, s=s, sigma=sig, noise_norm=nrm, cut_theory=cut_theory, top_eig=float(w[0]),
               k_above_noise=int((w > nrm).sum()), eig_at_k20=float(w[19]), eig_at_k50=float(w[49]), min_eig_noisy=float(wn.min()),
               auc_exact_same_s=auc_exact, auc_exact_tuned_s=float(exact_ref.loc[(seed, f), "roc_auc"]), auc_noisy_1000=float(noisy.loc[(seed, f), "roc_auc"]))
    for tag, cut in (("trunc_measured", nrm), ("trunc_theory", cut_theory)):
        keep = w > cut; Vk = V[:, keep]
        Ktr_t = (Vk * w[keep]) @ Vk.T; Kte_t = Kt @ Vk @ Vk.T
        out[f"auc_{tag}"], out[f"C_{tag}"] = svm_auc(Ktr_t, Kte_t, ytr, yte); out[f"k_{tag}"] = int(keep.sum())
    rows.append(out)
    print(f"  fold {seed}/{f}: exact@s {auc_exact:.4f} trunc {out['auc_trunc_measured']:.4f} (k={out['k_trunc_measured']}) noisy {out['auc_noisy_1000']:.4f} | ‖N‖ {nrm:.2f} 2σ√N {cut_theory:.2f} | {time.perf_counter()-t0:.0f}s", flush=True)
B = pd.DataFrame(rows); B.to_csv("results/e4_spectral_truncation.csv", index=False)
summ = {k: float(B[k].mean()) for k in ("auc_exact_same_s", "auc_exact_tuned_s", "auc_trunc_measured", "auc_trunc_theory", "auc_noisy_1000", "noise_norm", "cut_theory", "k_above_noise", "k_trunc_measured", "min_eig_noisy")}
for a, b in (("auc_trunc_measured", "auc_noisy_1000"), ("auc_trunc_measured", "auc_exact_same_s"), ("auc_exact_same_s", "auc_noisy_1000")):
    dd = (B[a] - B[b]).values; c = stats.nb_ci(dd, 800, 200); summ[f"{a}_minus_{b}"] = dict(mean=c["mean"], lo=c["ci_low"], hi=c["ci_high"])
OUT["spectral_truncation"] = summ; print("B.", json.dumps(summ, indent=1), flush=True)

# ---------------- C. width bookkeeping (seed 2026 fold 0 training rows, top-n features as in E3)
E3 = pd.read_csv("results/e3_summary.csv"); rows = []
for n in (4, 6, 8, 10):
    cols = topn_cols(Z0, y0, n); Zn = Z0[:, cols]; fmn = Q.FeatureMap("heisenberg", n)
    A = Q.heisenberg_jacobian(n); P0 = Q.pauli_features(fmn.states(np.zeros((1, n)), 1.0), n)[0]
    tsel = float(E3[(E3.n == n) & (E3.arm == "heis-proj")].scale_median.iloc[0])
    for tag, t in (("t=0.1", 0.1), ("selected t", tsel)):
        P = Q.pauli_features(fmn.states(Zn, t), n); lin = P0 + t * (Zn @ A.T)
        err = np.linalg.norm(P - lin, axis=1) / np.linalg.norm(t * (Zn @ A.T), axis=1)
        g = Q.gamma0(P); iu = np.triu_indices(len(P), 1); d2 = ((P[:, None] - P[None]) ** 2).sum(-1)[iu]
        rows.append(dict(n=n, setting=tag, t=t, lin_err_median=float(np.median(err)), lin_err_mean=float(err.mean()),
                         A_fro_per_sqrt_n=float(np.linalg.norm(A) / np.sqrt(n)), t_times_A=float(t * np.linalg.norm(A) / np.sqrt(n)),
                         within_feature_sd=float(P.std(0).mean()), pooled_var=float(P.var()), gamma0=float(g),
                         eff_bandwidth_mean_exponent=float(g * d2.mean()), eff_bandwidth_median_exponent=float(g * np.median(d2))))
W = pd.DataFrame(rows); W.to_csv("results/e4_width_checks.csv", index=False)
pd.set_option("display.width", 220); print("C.\n", W.round(4).to_string(), flush=True)
OUT["width_checks_file"] = "results/e4_width_checks.csv"
json.dump(OUT, open("results/step10_checks.json", "w"), indent=1)
print("DONE", flush=True)
