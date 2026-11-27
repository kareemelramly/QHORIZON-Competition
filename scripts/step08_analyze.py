"""Step 8 analysis (cached results only): results/e2_summary.csv, e2_paired.json, e2_tsweep.csv, figures/e2_ablation.png, e2_tsweep.png, e2_circuits.txt"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd, pennylane as qml
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from qhorizon import stats, quantum_kernels as Q

E1 = pd.read_csv("results/e1_folds.csv"); E2 = pd.read_csv("results/e2_folds.csv")
E2G = pd.read_csv("results/e2g_folds.csv"); E2T = pd.read_csv("results/e2t_folds.csv")
ALL = pd.concat([E1, E2, E2T], ignore_index=True)
def rows(m, src=ALL, seeds=None):
    d = src[src.model == m]
    if seeds: d = d[d.seed.isin(seeds)]
    return d.set_index(["seed", "fold"]).sort_index()
def paired(a, b, sa=ALL, sb=ALL, seeds=None, col="roc_auc"):
    A, B = rows(a, sa, seeds), rows(b, sb, seeds)
    assert (A.test_hash == B.test_hash.reindex(A.index)).all(), (a, b)
    d = (A[col] - B[col].reindex(A.index)).values
    c = stats.nb_ci(d, int(A.n_train.iloc[0]), int(A.n_test.iloc[0]))
    return dict(a=a, b=b, mean=c["mean"], ci_low=c["ci_low"], ci_high=c["ci_high"], p=c["p"], J=c["J"],
                wins=int((d > 0).sum()), wilcoxon_p=stats.wilcoxon(d)["p"], max_abs=float(np.abs(d).max()))

COST = {"heis-proj": ("heisenberg", "projected", {}), "heis-fid": ("heisenberg", "fidelity", {}),
        "zz-proj": ("zz", "projected", {}), "prod-proj": ("angle", "projected", {}), "zz-fid": ("zz", "fidelity", {}),
        "angle-fid": ("angle", "fidelity", {}), "zz-ring": ("zz", "fidelity", dict(entanglement="ring")),
        "z-only": ("zz", "fidelity", dict(entanglement="none")), "zz-noquad": ("zz", "fidelity", dict(pair_mode="noquad")),
        "zz-fixedpair": ("zz", "fidelity", dict(pair_mode="fixed")), "zz-fid-s1": ("zz", "fidelity", {}),
        "angle-fid-s1": ("angle", "fidelity", {}), "amplitude-fid": ("amplitude", "fidelity", {})}
def cost(m):
    enc, k, kw = COST[m]
    c = Q.FeatureMap(enc, 10, **kw).circuit_cost(k, 0.5)
    return dict(qubits=c["qubits"], depth=c["depth"], gates=c["gates"], two_qubit=c["two_qubit"], circuits_per_gram=c["circuits_per_gram"])

SUB = [("E2a kernel type", "heis-proj", ["heis-fid"]), ("E2b encoding, projected", "heis-proj", ["zz-proj", "prod-proj"]),
       ("E2c encoding, fidelity", "zz-fid", ["angle-fid", "heis-fid"]), ("E2d entanglement (ZZ)", "zz-fid", ["zz-ring", "z-only"]),
       ("E2e ZZ pair term", "zz-fid", ["zz-noquad", "zz-fixedpair"]), ("E2f input scale", "zz-fid", ["zz-fid-s1"]),
       ("E2f input scale", "angle-fid", ["angle-fid-s1"])]
out = {"sub": []}
for name, ref, arms in SUB:
    for a in arms:
        out["sub"].append(dict(sub=name, ref=ref, **paired(a, ref)))
summ = []
for m in ["rbf", "heis-proj"] + list(COST)[1:]:
    d = rows(m); r = dict(model=m, auc=d.roc_auc.mean(), auc_sd=d.roc_auc.std(), pauc=d.pauc_fpr01.mean(), train_s=d.train_seconds.mean(),
                          selected=json.dumps(d.best_params.value_counts().head(2).to_dict()), edge=json.dumps(d.edge_hits.value_counts().head(2).to_dict()))
    for c in ["g_gen", "g_at_1e5", "g_at_1e4", "g_at_1e3", "bowles_d_rbf", "corr_rbf", "offdiag_mean", "corr_rbf_matched"]:
        r[c] = d[c].median() if c in d and d[c].notna().any() else np.nan
    if m != "rbf":
        r.update(cost(m)); pr = paired(m, "rbf"); r.update(d_vs_rbf=pr["mean"], d_vs_rbf_lo=pr["ci_low"], d_vs_rbf_hi=pr["ci_high"])
    summ.append(r)
S = pd.DataFrame(summ); S.to_csv("results/e2_summary.csv", index=False)
pd.set_option("display.width", 250)
print(S[["model", "auc", "auc_sd", "d_vs_rbf", "d_vs_rbf_lo", "d_vs_rbf_hi", "g_gen", "bowles_d_rbf", "corr_rbf", "offdiag_mean", "two_qubit", "depth", "train_s"]].round(4).to_string())
print(pd.DataFrame(out["sub"])[["sub", "a", "ref", "mean", "ci_low", "ci_high", "p", "wins", "wilcoxon_p"]].round(4).to_string())
out["amplitude_vs_twin"] = paired("amplitude-fid", "amplitude-twin (poly-2)")
print("amplitude vs twin", out["amplitude_vs_twin"])
# E2g (seed 2026 folds)
G = pd.concat([E1, E2G], ignore_index=True)
out["e2g"] = [paired(a, "heis-proj", G, G, seeds=[2026]) for a in ["heis-proj rot7", "heis-proj rot99", "heis-proj perm11"]]
out["vqc_none_vs_linear"] = paired("vqc-none", "vqc", G, G, seeds=[2026])
print("E2g", pd.DataFrame(out["e2g"])[["a", "mean", "ci_low", "ci_high", "wins"]].round(4).to_string()); print("VQC none - linear", {k: round(v, 4) if isinstance(v, float) else v for k, v in out["vqc_none_vs_linear"].items()})
# t sweep
T = []
for m in sorted(E2T.model.unique()):
    d = rows(m); T.append(dict(model=m, auc=d.roc_auc.mean(), auc_sd=d.roc_auc.std(), selected=json.dumps(d.best_params.value_counts().head(2).to_dict()),
                               g_gen=d.g_gen.median() if "g_gen" in d else np.nan, g_at_1e4=d.g_at_1e4.median() if "g_at_1e4" in d else np.nan,
                               bowles_d_rbf=d.bowles_d_rbf.median() if "bowles_d_rbf" in d else np.nan, corr_rbf=d.corr_rbf.median() if "corr_rbf" in d else np.nan))
TT = pd.DataFrame(T); TT.to_csv("results/e2_tsweep.csv", index=False); print(TT.round(4).to_string())
out["tsweep_pairs"] = []
for t in (0.1, 0.05, 0.03, 0.01):
    for a, b in [(f"heis-lin matched t={t}", f"heis-proj t={t}"), (f"heis-lin matched t={t} Cx", f"heis-proj t={t} Cx"), (f"heis-proj t={t}", "rbf"), (f"heis-proj t={t} Cx", "rbf"), (f"heis-fid t={t}", "rbf")]:
        if (ALL.model == a).any() and (ALL.model == b).any():
            out["tsweep_pairs"].append(paired(a, b))
if (ALL.model == "heis-fid t=0.05").any(): pass
print(pd.DataFrame(out["tsweep_pairs"])[["a", "b", "mean", "ci_low", "ci_high", "wins", "max_abs"]].round(4).to_string())
json.dump(out, open("results/e2_paired.json", "w"), indent=1, default=float)

# ---- figures
INK, GRID, BLUE, ORANGE, GREY = "#2D3748", "#E2E8F0", "#2B6CB0", "#C05621", "#718096"
P = pd.DataFrame(out["sub"]); P["label"] = P.a + "  vs " + P.ref
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11, 5), gridspec_kw=dict(width_ratios=[1.6, 1]), sharey=True)
yy = np.arange(len(P))[::-1]
ax.axvspan(-0.02, 0.02, color=GRID, alpha=0.6, zorder=0); ax.axvline(0, color=GREY, lw=0.8)
ax.errorbar(P["mean"], yy, xerr=[P["mean"] - P.ci_low, P.ci_high - P["mean"]], fmt="o", color=BLUE, ecolor=BLUE, capsize=3, ms=5)
ax.set_yticks(yy, [f"{s.split(' ',1)[0]}  {l}" for s, l in zip(P["sub"], P.label)], fontsize=8.5)
ax.set_xlabel("ΔAUC vs reference arm (90% CI, Nadeau–Bengio; shaded ±0.02)")
ax.set_title("E2: one factor at a time, 15 paired folds", loc="left", fontsize=10, color=INK)
tq = [S.set_index("model").loc[a, "two_qubit"] for a in P.a]; tr = [S.set_index("model").loc[r, "two_qubit"] for r in P.ref]
ax2.barh(yy + 0.18, tq, height=0.34, color=BLUE, label="tested arm"); ax2.barh(yy - 0.18, tr, height=0.34, color=GREY, label="reference arm")
ax2.set_xlabel("two-qubit gates per kernel circuit (fidelity: U(x)·U†(x′); projected: U(x))\nlogical, untranspiled = lower bounds"); ax2.legend(frameon=False, fontsize=8, loc="lower right")
ax2.set_title("Circuit cost", loc="left", fontsize=10, color=INK)
for a_ in (ax, ax2): a_.spines[["top", "right"]].set_visible(False); a_.grid(axis="x", color=GRID, lw=0.6); a_.set_axisbelow(True)
plt.tight_layout(); plt.savefig("figures/e2_ablation.png", dpi=160); plt.close()

ts = [0.01, 0.03, 0.05, 0.1]
def series(fmt):
    v = [rows(fmt.format(t)).roc_auc.mean() if (ALL.model == fmt.format(t)).any() else np.nan for t in ts]
    return np.array(v)
fig, ax = plt.subplots(figsize=(6.4, 4))
rbf = rows("rbf").roc_auc.mean(); ax.axhline(rbf, color=ORANGE, lw=1.5, ls="--"); ax.text(0.0105, rbf + 0.0012, "tuned RBF SVM (E1)", color=INK, fontsize=8)
for fmt, col, lab, mk in [("heis-proj t={} Cx", BLUE, "heis-proj, t fixed (C ≤ 10⁶)", "o"), ("heis-lin matched t={} Cx", INK, "classical: RBF on A·x, bandwidth γ₀(t)·t² (C ≤ 10⁶)", "s"),
                          ("heis-proj t={}", BLUE, "heis-proj, t fixed (E1 C grid, ≤ 10⁴)", "o"), ("heis-fid t={}", GREY, "heis-fid, t fixed", "^")]:
    v = series(fmt)
    if fmt == "heis-proj t={} Cx": v[-1] = rows("heis-proj t=0.1").roc_auc.mean() if np.isnan(v[-1]) else v[-1]
    if fmt == "heis-fid t={}": v[-1] = rows("heis-fid").roc_auc.mean()
    ls = ":" if fmt == "heis-proj t={}" else "-"
    ax.plot(ts, v, ls, marker=mk, color=col, lw=1.6, ms=5, label=lab, mfc="white" if ls == ":" else col)
ax.set_xscale("log"); ax.set_xticks(ts, [str(t) for t in ts]); ax.set_xlabel("Heisenberg evolution time t (log scale)"); ax.set_ylabel("ROC-AUC, mean of 15 folds")
ax.set_title("Small-t limit of the Heisenberg kernel", loc="left", fontsize=10, color=INK)
ax.legend(frameon=False, fontsize=7.5, loc="lower right"); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color=GRID, lw=0.6)
plt.tight_layout(); plt.savefig("figures/e2_tsweep.png", dpi=160); plt.close()

# ---- paired circuit printouts (n = 4 for readability; the experiments use n = 10)
x = np.array([0.1, 0.2, 0.3, 0.4])
def draw(enc, **kw):
    fm = Q.FeatureMap(enc, 4, **kw)
    @qml.qnode(fm.dev)
    def c(a):
        fm.apply(a, 0.5); return qml.state()
    return qml.draw(c, decimals=2, max_length=200)(x)
with open("figures/e2_circuits.txt", "w") as f:
    f.write("Paired state-preparation circuits at n = 4 (experiments use n = 10), x = (0.1, 0.2, 0.3, 0.4), scale 0.5.\n"
            "Each sub-experiment changes one factor; compare the reference block with the tested block.\n"
            "Projected vs fidelity kernels share the state circuit; they differ only in what is measured (1-RDM Paulis vs overlap).\n\n")
    for title, enc, kw in [("zz-fid / zz-proj (reference, linear pairs)", "zz", {}), ("zz-ring (E2d: ring pairs)", "zz", dict(entanglement="ring")),
                           ("z-only (E2d: no pair gates)", "zz", dict(entanglement="none")), ("zz-noquad (E2e: no x_i x_j term)", "zz", dict(pair_mode="noquad")),
                           ("zz-fixedpair (E2e: constant pair angle)", "zz", dict(pair_mode="fixed")), ("angle-fid / prod-proj (E2b, E2c)", "angle", {}),
                           ("heis-proj / heis-fid (Heisenberg ring, L = 3)", "heisenberg", {})]:
        f.write(f"== {title}\n{draw(enc, **kw)}\n\n")
print("figures written")
