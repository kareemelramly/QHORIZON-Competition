"""Step 7 analysis of E1 (reads cached results only). Writes results/e1_summary.csv, e1_paired.json, e1_confusion.csv, figures/e1_auc_paired.png"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
from qhorizon import stats

F = pd.read_csv("results/e1_folds.csv"); S = pd.read_csv("results/e1_scores.csv")
order = ["rbf", "heis-proj", "logreg", "knn", "vqc"]
cols = ["roc_auc", "pauc_fpr01", "bal_acc", "sensitivity", "specificity", "accuracy", "f1"]
# TPR at FPR 0.05/0.10 pooled per seed
tp = []
for m, g in S.groupby("model"):
    for seed, gs in g.groupby("seed"):
        tp.append(dict(model=m, seed=seed, tpr05=stats.tpr_at_fpr(gs.y.values, gs.score.values, 0.05),
                       tpr10=stats.tpr_at_fpr(gs.y.values, gs.score.values, 0.10)))
TP = pd.DataFrame(tp)
rows = []
for m in order:
    d = F[F.model == m]; t = TP[TP.model == m]
    r = dict(model=m, n_folds=len(d), train_s_mean=d.train_seconds.mean(), n_params=int(d.n_params.median()))
    for c in cols: r[c + "_mean"], r[c + "_sd"] = d[c].mean(), d[c].std()
    r["tpr05_mean"], r["tpr05_sd"], r["tpr10_mean"], r["tpr10_sd"] = t.tpr05.mean(), t.tpr05.std(), t.tpr10.mean(), t.tpr10.std()
    rows.append(r)
pd.DataFrame(rows).to_csv("results/e1_summary.csv", index=False)
print(pd.DataFrame(rows)[["model", "roc_auc_mean", "roc_auc_sd", "pauc_fpr01_mean", "tpr05_mean", "tpr10_mean", "bal_acc_mean", "sensitivity_mean", "specificity_mean", "n_params"]].round(4).to_string())

def paired(a, b, col="roc_auc"):
    A = F[F.model == a].set_index(["seed", "fold"]); B = F[F.model == b].set_index(["seed", "fold"])
    assert (A.test_hash == B.test_hash.reindex(A.index)).all()
    d = (A[col] - B[col].reindex(A.index)).values
    ntr, nte = int(A.n_train.iloc[0]), int(A.n_test.iloc[0])
    return d, ntr, nte
out = {}
for a, b in [("heis-proj", "rbf"), ("rbf", "logreg"), ("heis-proj", "logreg"), ("vqc", "heis-proj"), ("vqc", "rbf")]:
    for col in ["roc_auc", "pauc_fpr01"]:
        d, ntr, nte = paired(a, b, col)
        out[f"{a}-{b}:{col}"] = dict(**stats.nb_ci(d, ntr, nte), tost02=stats.tost(d, ntr, nte, 0.02), wilcoxon=stats.wilcoxon(d),
                                    wins=int((d > 0).sum()), mean_raw=float(d.mean()), sd=float(d.std(ddof=1)))
# low-FPR, per-seed difference (3 values: descriptive only)
for k in ["tpr05", "tpr10"]:
    a = TP[TP.model == "heis-proj"].sort_values("seed")[k].values; b = TP[TP.model == "rbf"].sort_values("seed")[k].values
    out[f"heis-proj-rbf:{k}_per_seed"] = dict(diffs=(a - b).tolist(), mean=float((a - b).mean()), heis=a.tolist(), rbf=b.tolist())
H = F[F.model == "heis-proj"]
out["g_gen"] = dict(median=float(H.g_gen.median()), min=float(H.g_gen.min()), max=float(H.g_gen.max()), n_nan=int(H.g_gen.isna().sum()),
                    sqrt_N=float(H.sqrt_N.iloc[0]), lam_median=float(H.g_lambda.median()), g_tra_max=float(H.g_tra.max()))
out["min_eig_train_heis"] = dict(min=float(H.min_eig_train.min()))
# hyperparameters, edges
out["selected"] = {m: F[F.model == m].best_params.value_counts().to_dict() for m in order}
out["edge_hits"] = {m: F[F.model == m].edge_hits.value_counts().to_dict() for m in order}
V = F[F.model == "vqc"]
out["vqc"] = dict(final_epoch_loss_mean=float(np.mean([json.loads(s)[-1] for s in V.loss_epochs])),
                  first_epoch_loss_mean=float(np.mean([json.loads(s)[0] for s in V.loss_epochs])),
                  grad_mean=float(V.grad_norm_mean.mean()), grad_min=float(V.grad_norm_min.min()), train_s=float(V.train_seconds.mean()))
out["train_seconds"] = {m: float(F[F.model == m].train_seconds.mean()) for m in order}
json.dump(out, open("results/e1_paired.json", "w"), indent=2, default=float)
print(json.dumps({k: out[k] for k in ["heis-proj-rbf:roc_auc", "heis-proj-rbf:pauc_fpr01", "heis-proj-rbf:tpr05_per_seed", "heis-proj-rbf:tpr10_per_seed", "g_gen", "vqc", "rbf-logreg:roc_auc", "vqc-heis-proj:roc_auc", "train_seconds"]}, indent=1, default=float))
print("selected", json.dumps(out["selected"], indent=0)[:1500]); print("edge", out["edge_hits"])

# confusion matrices pooled over all 15 folds (counts); gamma = positive
cm = []
for m in order:
    g = S[S.model == m]; pred = None
    # recompute class from fold predictions is unavailable; use sensitivity/specificity x counts per fold
    d = F[F.model == m]
    nP = (S[S.model == m].groupby(["seed", "fold"]).y.sum()).values; nN = (S[S.model == m].groupby(["seed", "fold"]).y.count().values - nP)
    dd = d.sort_values(["seed", "fold"])
    TPc = (dd.sensitivity.values * nP).round().sum(); TNc = (dd.specificity.values * nN).round().sum()
    cm.append(dict(model=m, TP=int(TPc), FN=int(nP.sum() - TPc), TN=int(TNc), FP=int(nN.sum() - TNc)))
pd.DataFrame(cm).to_csv("results/e1_confusion.csv", index=False); print(pd.DataFrame(cm))

# figure
os.makedirs("figures", exist_ok=True)
C = {"rbf": "#C05621", "heis-proj": "#2B6CB0"}
INK, GRID = "#2D3748", "#E2E8F0"
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
A = F[F.model == "rbf"].sort_values(["seed", "fold"]).roc_auc.values; B = F[F.model == "heis-proj"].sort_values(["seed", "fold"]).roc_auc.values
for a, b in zip(A, B): ax.plot([0, 1], [a, b], color="#A0AEC0", lw=0.8, zorder=1)
for x, v, m in [(0, A, "rbf"), (1, B, "heis-proj")]:
    ax.scatter([x] * 15, v, s=22, color=C[m], zorder=3, edgecolor="white", linewidth=0.8)
    ax.hlines(v.mean(), x - .12, x + .12, color=INK, lw=2, zorder=4)
ax.set_xticks([0, 1], ["RBF SVM (tuned)", "heis-proj (10 qubits, tuned)"]); ax.set_xlim(-.4, 1.4)
ax.set_ylabel("ROC-AUC on outer test fold")
c = out["heis-proj-rbf:roc_auc"]
ax.set_title(f"AUC per fold, 15 paired folds\nΔ = {c['mean']:+.4f}, 90% CI [{c['ci_low']:+.4f}, {c['ci_high']:+.4f}] (Nadeau–Bengio)", loc="left", fontsize=9, color=INK)
for m, ls in [("rbf", "-"), ("heis-proj", "-")]:
    g = S[S.model == m]
    fprs = np.linspace(0, 1, 401); tprs = []
    for (seed, fold), gg in g.groupby(["seed", "fold"]):
        f_, t_, _ = roc_curve(gg.y, gg.score); tprs.append(np.interp(fprs, f_, t_))
    ax2.plot(fprs, np.mean(tprs, 0), color=C[m], lw=2, label={"rbf": "RBF SVM", "heis-proj": "heis-proj"}[m])
ax2.axvspan(0, 0.1, color=GRID, alpha=0.7, zorder=0); ax2.set_xlim(0, 0.2); ax2.set_ylim(0.3, 0.9)
ax2.set_xlabel("FPR (hadrons accepted as gammas)"); ax2.set_ylabel("TPR (gammas kept)")
ax2.set_title("Mean ROC, low-FPR region (shaded: pAUC window)", loc="left", fontsize=10, color=INK); ax2.legend(frameon=False, fontsize=9)
for a_ in (ax, ax2):
    a_.spines[["top", "right"]].set_visible(False); a_.grid(axis="y", color=GRID, lw=0.6); a_.set_axisbelow(True)
plt.tight_layout(); plt.savefig("figures/e1_auc_paired.png", dpi=160)

# VQC loss curves
fig, ax = plt.subplots(figsize=(6, 3.6))
for s in V.loss_steps: ax.plot(json.loads(s), color="#2B6CB0", lw=0.6, alpha=0.35)
L = np.mean([json.loads(s) for s in V.loss_steps], 0); k = 10
ax.plot(np.arange(len(L) - k + 1) + k // 2, np.convolve(L, np.ones(k) / k, "valid"), color=INK, lw=2, label="mean of 15 folds (10-step average)")
ax.axhline(0.6451, color="#C05621", lw=1, ls="--", label="constant model (class ratio)")
ax.set_xlabel("training step (batch of 32)"); ax.set_ylabel("cross-entropy"); ax.legend(frameon=False, fontsize=8)
ax.set_title("VQC training loss, 15 folds, fixed settings", loc="left", fontsize=10, color=INK)
ax.spines[["top", "right"]].set_visible(False); plt.tight_layout(); plt.savefig("figures/e1_vqc_loss.png", dpi=160)
