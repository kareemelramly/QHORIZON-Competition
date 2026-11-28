"""Step 10 analysis: E4 shots table, shot accounting, trainable-kernel table, figures (e4_shots, e4_alignment, controls_side_by_side)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from qhorizon import stats
E1 = pd.read_csv("results/e1_folds.csv"); E2 = pd.read_csv("results/e2_folds.csv"); E4 = pd.read_csv("results/e4_folds.csv")
E2T = pd.read_csv("results/e2t_folds.csv"); E4T = pd.read_csv("results/e4t_folds.csv")
def rows(df, m): return df[df.model == m].set_index(["seed", "fold"]).sort_index()
def paired(a, b):
    assert (a.test_hash == b.test_hash.reindex(a.index)).all(); d = (a.roc_auc - b.roc_auc.reindex(a.index)).values; c = stats.nb_ci(d, 800, 200)
    return dict(d=c["mean"], lo=c["ci_low"], hi=c["ci_high"], wins=int((d > 0).sum()), n=len(d))
RBF, ZZ, HP = rows(E1, "rbf"), rows(E2, "zz-fid"), rows(E1, "heis-proj")
N, NT = 800, 200
arms = [("zz-fid", "exact", None, ZZ, ZZ), ("heis-proj", "exact", None, HP, HP),
        ("zz-fid", "7 shots (equal total vs projected@1000)", 7, rows(E4, "zz-fid shots7 (equal total) grid2"), ZZ),
        ("zz-fid", "100 shots", 100, rows(E4, "zz-fid shots100 grid2"), ZZ),
        ("heis-proj", "100 shots", 100, rows(E4, "heis-proj shots100 grid2"), HP),
        ("zz-fid", "1000 shots", 1000, rows(E4, "zz-fid shots1000"), ZZ),
        ("heis-proj", "1000 shots", 1000, rows(E4, "heis-proj shots1000"), HP),
        ("heis-proj", "133000 shots (equal total vs fidelity@1000)", 133000, rows(E4, "heis-proj shots133000 (equal total)"), HP)]
T = []
for kern, lab, sh, d, ex in arms:
    r = dict(kernel=kern, level=lab, shots=sh, auc=d.roc_auc.mean(), sd=d.roc_auc.std())
    p = paired(d, ex); r.update(d_exact=p["d"], d_exact_lo=p["lo"], d_exact_hi=p["hi"])
    p = paired(d, RBF); r.update(d_rbf=p["d"], d_rbf_lo=p["lo"], d_rbf_hi=p["hi"])
    bp = d.best_params.map(json.loads); r["scale_median"] = float(np.median([b["scale"] for b in bp])); r["scale_mode_folds"] = int(pd.Series([b["scale"] for b in bp]).value_counts().iloc[0])
    r["C_median"] = float(np.median([b["C"] for b in bp])); r["edge_folds"] = int((d.edge_hits != "[]").sum())
    for k in ("min_eig_train", "n_neg_eig", "clip_frac_fro", "top_eig", "offdiag_mean"):
        r[k] = float(d[k].mean()) if k in d else np.nan
    T.append(r)
T = pd.DataFrame(T)
# 100 vs 1000 shots, same kernel
for kern, a, b in (("zz-fid", rows(E4, "zz-fid shots100 grid2"), rows(E4, "zz-fid shots1000")), ("heis-proj", rows(E4, "heis-proj shots100 grid2"), rows(E4, "heis-proj shots1000"))):
    p = paired(a, b); T.loc[(T.kernel == kern) & (T.shots == 100), ["d_1000", "d_1000_lo", "d_1000_hi"]] = [p["d"], p["lo"], p["hi"]]
# fidelity@7 vs projected@1000 at equal total shots (paired)
p = paired(rows(E4, "zz-fid shots7 (equal total) grid2"), rows(E4, "heis-proj shots1000")); eq_total = dict(fid7_minus_proj1000=p)
p = paired(rows(E4, "zz-fid shots1000"), rows(E4, "heis-proj shots133000 (equal total)")); eq_total["fid1000_minus_proj133000"] = p
T.to_csv("results/e4_shots_summary.csv", index=False); pd.set_option("display.width", 250); print(T.round(4).drop(columns=["offdiag_mean"]).to_string()); print(json.dumps(eq_total, indent=1))
# reproducibility vs E3
E3 = pd.read_csv("results/e3_folds.csv"); repro = {}
for m in ("zz-fid shots1000", "heis-proj shots1000"):
    a = rows(E4, m).roc_auc; b = E3[E3.model == m.replace("shots1000", "shots1000 n=10")].set_index(["seed", "fold"]).sort_index().roc_auc
    repro[m] = float(np.abs(a.values - b.values).max())
print("max |AUC e4 - AUC e3| per fold:", repro)
# shot accounting (training Gram N = 800, test 200 rows against 800 training rows)
acc = dict(N=N, N_test=NT, fid_train_circuits=N * (N - 1) // 2, fid_test_circuits=NT * N, proj_train_circuits=3 * N, proj_test_circuits=3 * NT)
acc["ratio_train"] = acc["fid_train_circuits"] / acc["proj_train_circuits"]
acc["ratio_total"] = (acc["fid_train_circuits"] + acc["fid_test_circuits"]) / (acc["proj_train_circuits"] + acc["proj_test_circuits"])
acc["fid_total_shots_at_1000_train"] = acc["fid_train_circuits"] * 1000; acc["proj_total_shots_at_1000_train"] = acc["proj_train_circuits"] * 1000
acc["shots_per_circuit_fid_equal_to_proj1000"] = acc["proj_total_shots_at_1000_train"] / acc["fid_train_circuits"]
acc["shots_per_circuit_proj_equal_to_fid1000"] = acc["fid_total_shots_at_1000_train"] / acc["proj_train_circuits"]
print(json.dumps(acc, indent=1))
# figure: AUC vs shots (left) and vs total training shots (right)
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.6)); col = {"zz-fid": "#1A365D", "heis-proj": "#2B6CB0"}; mk = {"zz-fid": "o", "heis-proj": "s"}
for kern in col:
    d = T[(T.kernel == kern) & T.shots.notna()].sort_values("shots"); ex = T[(T.kernel == kern) & T.shots.isna()].auc.iloc[0]
    for a_i, tot in ((0, False), (1, True)):
        cnt = (N * (N - 1) // 2 if kern == "zz-fid" else 3 * N); x = d.shots * cnt if tot else d.shots
        ax[a_i].errorbar(x, d.auc, yerr=d.sd / np.sqrt(15), marker=mk[kern], color=col[kern], label=kern, capsize=2, ms=5)
        ax[a_i].axhline(ex, color=col[kern], ls=":", lw=1)
for a_i in (0, 1):
    ax[a_i].axhline(RBF.roc_auc.mean(), color="#718096", ls="--", lw=1, label="RBF"); ax[a_i].set_xscale("log"); ax[a_i].set_ylabel("ROC-AUC (15 folds)")
ax[0].set_xlabel("shots per circuit"); ax[1].set_xlabel("total shots for the training Gram"); ax[0].legend(fontsize=8)
ax[0].set_title("AUC vs shots per circuit", fontsize=9); ax[1].set_title("AUC vs total training shots (N = 800)", fontsize=9)
fig.text(0.5, -0.02, "dotted: exact (infinite-shot) AUC of each kernel; error bars ±1 s.e. over folds (not independent)", ha="center", fontsize=7)
fig.tight_layout(); fig.savefig("figures/e4_shots.png", dpi=150, bbox_inches="tight"); plt.close(fig)
# trainable kernel
tr = rows(E4T, "zz-trained (alignment)"); fx = ZZ.loc[tr.index]; ref = rows(E1, "rbf").loc[tr.index]
p = paired(tr, fx); q = paired(tr, ref)
tt = dict(auc_trained=tr.roc_auc.mean(), auc_fixed=fx.roc_auc.mean(), d_fixed=p, d_rbf=q, align_before=tr.align_before.mean(), align_after=tr.align_after.mean(),
          kta_full_before=tr.kta_full_before.mean(), kta_full_after=tr.kta_full_after.mean(), cta_full_before=tr.cta_full_before.mean(), cta_full_after=tr.cta_full_after.mean(),
          offdiag_before=tr.offdiag_before.mean(), offdiag_after=tr.offdiag_after.mean(), W_abs_mean=tr.W_abs_mean.mean(), train_seconds=tr.train_seconds.mean(),
          selected=tr.best_params.value_counts().to_dict(), per_fold_d=(tr.roc_auc - fx.roc_auc).round(4).tolist())
print(json.dumps(tt, indent=1, default=float)); json.dump(tt, open("results/e4_trainable_summary.json", "w"), indent=1, default=float)
fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.4))
for i, (idx, r) in enumerate(tr.iterrows()): ax[0].plot(json.loads(r.align_trace), color="#2B6CB0", alpha=.8, label="fold" if i == 0 else None)
ax[0].set_xlabel("Adam step"); ax[0].set_ylabel("target alignment (150-row subsample)"); ax[0].set_title("alignment during training (5 folds)", fontsize=9)
ax[1].scatter(fx.roc_auc, tr.roc_auc, color="#1A365D"); lo, hi = min(fx.roc_auc.min(), tr.roc_auc.min()) - .01, max(fx.roc_auc.max(), tr.roc_auc.max()) + .01
ax[1].plot([lo, hi], [lo, hi], "k:", lw=1); ax[1].set_xlabel("fixed zz-fid AUC"); ax[1].set_ylabel("alignment-trained AUC"); ax[1].set_title(f"test AUC, same folds: Δ = {p['d']:+.4f} [{p['lo']:+.4f}, {p['hi']:+.4f}]", fontsize=9)
fig.tight_layout(); fig.savefig("figures/e4_alignment.png", dpi=150); plt.close(fig)
# controls side by side
Fz = rows(E2T, "zz-fisher-rbf (classical)"); Hl = rows(E2T, "heis-lin matched t=0.05 Cx"); Hp = rows(E2T, "heis-proj t=0.05 Cx")   # no C-edge hits in either; at t = 0.1 the control is better by +0.0086 [+0.0003, +0.0168] (nonlinear terms hurt the quantum kernel)
pz = paired(Fz, ZZ); ph = paired(Hl.loc[Hl.index.intersection(Hp.index)], Hp.loc[Hl.index.intersection(Hp.index)])
fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.5))
for a, (x, yv, lab, pp, t) in zip(ax, [(ZZ.roc_auc, Fz.roc_auc.reindex(ZZ.index), "quantum zz-fid (tuned s)", pz, "ZZ fidelity kernel vs\nclassical RBF with its Fisher metric"),
                                      (Hp.roc_auc, Hl.roc_auc.reindex(Hp.index), "quantum heis-proj (t = 0.05, C to 1e6)", ph, "Heisenberg projected kernel (t = 0.05) vs\nclassical RBF on A·x (matched bandwidth)")]):
    v = yv.dropna(); xv = x.reindex(v.index); a.scatter(xv, v, color="#1A365D", s=18); lo, hi = min(xv.min(), v.min()) - .01, max(xv.max(), v.max()) + .01
    a.plot([lo, hi], [lo, hi], "k:", lw=1); a.set_xlabel(lab + " AUC"); a.set_ylabel("classical control AUC"); a.set_title(t, fontsize=8.5)
    a.text(0.04, 0.84, f"control − quantum\nΔ = {pp['d']:+.4f}\n[{pp['lo']:+.4f}, {pp['hi']:+.4f}]  n={pp['n']}", transform=a.transAxes, fontsize=8)
fig.tight_layout(); fig.savefig("figures/controls_side_by_side.png", dpi=150); plt.close(fig)
print("controls:", pz, ph)
json.dump(dict(eq_total=eq_total, repro=repro, accounting=acc), open("results/e4_accounting.json", "w"), indent=1, default=float)
print("DONE")
