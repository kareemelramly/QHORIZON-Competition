"""Step 9 analysis: E3 tables, concentration (seed 2026 fold 0, exact and 1000 shots), runtime, figures."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
from qhorizon import data, evaluate, stats, quantum_kernels as Q

E1 = pd.read_csv("results/e1_folds.csv"); E2 = pd.read_csv("results/e2_folds.csv"); E3 = pd.read_csv("results/e3_folds.csv")
# n = 10 rows reused from E1/E2 under E3 names
alias = {"rbf n=10": ("rbf", E1), "zz-fid s=1 n=10": ("zz-fid-s1", E2), "zz-fid n=10": ("zz-fid", E2), "heis-proj n=10": ("heis-proj", E1)}
ALL = pd.concat([E3] + [src[src.model == m].assign(model=a) for a, (m, src) in alias.items()], ignore_index=True)
def R(m): return ALL[ALL.model == m].set_index(["seed", "fold"]).sort_index()
def paired(a, b):
    A, B = R(a), R(b); assert (A.test_hash == B.test_hash.reindex(A.index)).all()
    d = (A.roc_auc - B.roc_auc.reindex(A.index)).values; c = stats.nb_ci(d, 800, 200)
    return dict(mean=c["mean"], lo=c["ci_low"], hi=c["ci_high"], wins=int((d > 0).sum()))
NS = [2, 4, 6, 8, 10]; rows = []
for n in NS:
    for arm in ["rbf", "zz-fid s=1", "zz-fid", "heis-proj", "zz-fid shots1000", "heis-proj shots1000"]:
        m = f"{arm} n={n}"
        if not (ALL.model == m).any(): continue
        d = R(m); r = dict(n=n, arm=arm, auc=d.roc_auc.mean(), sd=d.roc_auc.std(), train_s=d.train_seconds.mean(),
                           selected=json.dumps(d.best_params.value_counts().head(2).to_dict()),
                           edge_folds=int((d.edge_hits != "[]").sum()), edges=json.dumps(d.edge_hits.value_counts().to_dict()))
        if arm != "rbf":
            p = paired(m, f"rbf n={n}"); r.update(d_rbf=p["mean"], d_rbf_lo=p["lo"], d_rbf_hi=p["hi"])
        if "shots" in arm:
            p = paired(m, f"{arm.split(' shots')[0]} n={n}"); r.update(d_exact=p["mean"], d_exact_lo=p["lo"], d_exact_hi=p["hi"])
        sel = [json.loads(b).get("scale") for b in d.best_params]
        r["scale_median"] = float(np.median(sel)) if sel and sel[0] is not None else np.nan
        rows.append(r)
T = pd.DataFrame(rows); T.to_csv("results/e3_summary.csv", index=False)
pd.set_option("display.width", 250); print(T.drop(columns=["edges"]).round(4).to_string())

# ---- concentration on seed 2026 fold 0 training rows
X, y = data.load_experiment(); s0, f0, tr, te = next(evaluate.outer_splits(y)); Z, _ = evaluate.transform_fold(X, tr, te); yt = y[tr]
aucs = np.array([abs(roc_auc_score(yt, Z[:, j]) - 0.5) for j in range(10)])
rng = np.random.default_rng(2026); off = ~np.eye(len(Z), dtype=bool); conc = []
def stat(K): k = K[off]; return float(k.mean()), float(k.var())
for n in NS:
    cols = np.sort(np.argsort(-aucs, kind="stable")[:n]); Zn = Z[:, cols]
    zsel = T[(T.n == n) & (T.arm == "zz-fid")].scale_median.iloc[0]
    cfg = [("zz-fid s=1", "zz", "fidelity", 1.0), ("zz-fid selected s", "zz", "fidelity", zsel)]
    if n >= 4:
        hsel = T[(T.n == n) & (T.arm == "heis-proj")].scale_median.iloc[0]
        cfg += [("heis-fid t=1", "heisenberg", "fidelity", 1.0), ("heis-proj t=1", "heisenberg", "projected", 1.0), ("heis-proj selected t", "heisenberg", "projected", hsel)]
    for name, enc, ker, s in cfg:
        fm = Q.FeatureMap(enc, n); S = fm.states(Zn, s)
        if ker == "fidelity":
            K = Q.fidelity_gram(S, S); Ks = Q.shots_fidelity(K, 1000, rng)
            sig = np.nan
        else:
            P = Q.pauli_features(S, n); K = Q.projected_gram(P, P, Q.gamma0(P)); Pn = Q.shots_pauli(P, 1000, rng); Ks = Q.projected_gram(Pn, Pn, Q.gamma0(Pn))
            sig = float(P.std(0).mean())
        m, v = stat(K); ms, vs = stat(Ks)
        conc.append(dict(n=n, kernel=name, scale=s, offdiag_mean=m, offdiag_var=v, offdiag_mean_1000shots=ms, offdiag_var_1000shots=vs,
                         shots_for_10pct=(1 - m) / (0.01 * m) if ker == "fidelity" else np.nan,
                         pauli_feature_sd=sig, corr_exact_vs_shots=float(np.corrcoef(K[off], Ks[off])[0, 1])))
C = pd.DataFrame(conc); C.to_csv("results/e3_concentration.csv", index=False); print(C.round(5).to_string())

# ---- runtime: Gram time vs N (n = 10) and vs n (N = 800), heis-proj and zz-fid, exact statevectors
rt = []
for N in (100, 200, 400, 800):
    for name, enc, ker in [("heis-proj", "heisenberg", "projected"), ("zz-fid", "zz", "fidelity")]:
        fm = Q.FeatureMap(enc, 10); t0 = time.perf_counter(); S = fm.states(Z[:N], 0.1)
        K = Q.projected_gram(*(2 * [Q.pauli_features(S, 10)]), 0.1) if ker == "projected" else Q.fidelity_gram(S, S)
        rt.append(dict(sweep="N", N=N, n=10, model=name, seconds=time.perf_counter() - t0))
for n in NS:
    for name, enc, ker in [("heis-proj", "heisenberg", "projected"), ("zz-fid", "zz", "fidelity")]:
        if enc == "heisenberg" and n < 4: continue
        fm = Q.FeatureMap(enc, n); t0 = time.perf_counter(); S = fm.states(Z[:800, :n], 0.1)
        K = Q.projected_gram(*(2 * [Q.pauli_features(S, n)]), 0.1) if ker == "projected" else Q.fidelity_gram(S, S)
        rt.append(dict(sweep="n", N=800, n=n, model=name, seconds=time.perf_counter() - t0))
RT = pd.DataFrame(rt); RT.to_csv("results/e3_runtime.csv", index=False); print(RT.round(3).to_string())

# ---- figures
INK, GRID, BLUE, ORANGE, GREY, DARK = "#2D3748", "#E2E8F0", "#2B6CB0", "#C05621", "#718096", "#1A365D"
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
for arm, col, mk, ls in [("zz-fid s=1", ORANGE, "s", "-"), ("zz-fid", BLUE, "o", "-"), ("heis-proj", DARK, "D", "-"),
                         ("zz-fid shots1000", BLUE, "o", ":"), ("heis-proj shots1000", DARK, "D", ":")]:
    d = T[T.arm == arm]
    ax[0].errorbar(d.n + (0.12 if "shots" in arm else 0), d.d_rbf, yerr=[d.d_rbf - d.d_rbf_lo, d.d_rbf_hi - d.d_rbf], color=col, marker=mk, ls=ls, capsize=2, ms=4,
                   mfc="white" if "shots" in arm else col, label=arm.replace("shots1000", "1000 shots"))
ax[0].axhspan(-0.02, 0.02, color=GRID, alpha=0.6, zorder=0); ax[0].axhline(0, color=GREY, lw=0.8)
ax[0].set_xlabel("qubits = features n"); ax[0].set_ylabel("ΔAUC vs RBF on the same n features (90% CI)"); ax[0].set_title("AUC gap vs width", loc="left", fontsize=10, color=INK)
ax[0].legend(frameon=False, fontsize=7.5)
for k, col, mk in [("zz-fid s=1", ORANGE, "s"), ("zz-fid selected s", BLUE, "o"), ("heis-fid t=1", GREY, "^"), ("heis-proj t=1", DARK, "D")]:
    d = C[C.kernel == k]
    ax[1].plot(d.n, d.offdiag_mean, color=col, marker=mk, label=k + " (exact)")
    ax[1].plot(d.n, d.offdiag_mean_1000shots, color=col, marker=mk, ls=":", mfc="white")
ax[1].set_yscale("log"); ax[1].set_xlabel("qubits n"); ax[1].set_ylabel("mean off-diagonal kernel value (log)")
ax[1].set_title("Concentration (dotted: 1000 shots)", loc="left", fontsize=10, color=INK); ax[1].legend(frameon=False, fontsize=7.5)
for arm, col, mk in [("zz-fid", BLUE, "o"), ("heis-proj", DARK, "D")]:
    d = T[T.arm == arm]; ax[2].plot(d.n, d.scale_median / d[d.n == 10].scale_median.iloc[0], color=col, marker=mk, label=f"{arm}: selected scale / its n = 10 value")
nn = np.linspace(2, 10, 50); ax[2].plot(nn, np.sqrt(10 / nn), color=GREY, ls="--", label="√(10/n) (grid rule)")
ax[2].set_xlabel("qubits n"); ax[2].set_ylabel("relative selected scale (median over folds)"); ax[2].set_title("Selected scale vs width", loc="left", fontsize=10, color=INK)
ax[2].legend(frameon=False, fontsize=7.5)
for a in ax: a.spines[["top", "right"]].set_visible(False); a.grid(axis="y", color=GRID, lw=0.6); a.set_axisbelow(True)
plt.tight_layout(); plt.savefig("figures/e3_width.png", dpi=160); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
for mname, col in [("heis-proj", DARK), ("zz-fid", BLUE)]:
    d = RT[(RT.sweep == "N") & (RT.model == mname)]; ax[0].plot(d.N, d.seconds, marker="o", color=col, label=mname)
    d = RT[(RT.sweep == "n") & (RT.model == mname)]; ax[1].plot(d.n, d.seconds, marker="o", color=col, label=mname)
ax[0].set_xscale("log"); ax[0].set_yscale("log"); ax[0].set_xlabel("training rows N (n = 10)"); ax[0].set_ylabel("seconds: states + Gram")
ax[1].set_yscale("log"); ax[1].set_xlabel("qubits n (N = 800)")
ax[0].set_title("Kernel time vs N", loc="left", fontsize=10, color=INK); ax[1].set_title("Kernel time vs qubits", loc="left", fontsize=10, color=INK)
for a in ax: a.legend(frameon=False, fontsize=8); a.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig("figures/e3_runtime.png", dpi=160); plt.close(); print("figures written")
