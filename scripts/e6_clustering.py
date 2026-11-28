"""Step 10, E6: unsupervised quantum-kernel clustering. SpectralClustering(affinity='precomputed', n_clusters=2) on the
Gram matrix of each outer-training set (no labels used to fit); labels only for scoring (ARI, NMI) on those rows.
Hyperparameters per fold are the E1/E2 inner-CV choices (stated, not re-tuned). Notebook 10 (max-cut clustering) is the
related course idea (a similarity graph); no annealer here.
    python scripts/e6_clustering.py"""
import os, sys, json, time, warnings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.cluster import SpectralClustering, KMeans
from sklearn.metrics import adjusted_rand_score as ARI, normalized_mutual_info_score as NMI
from sklearn.metrics.pairwise import rbf_kernel
from qhorizon import data, evaluate, stats, quantum_kernels as Q
warnings.filterwarnings("ignore")
X, y = data.load_experiment()
E1 = pd.read_csv("results/e1_folds.csv"); E2 = pd.read_csv("results/e2_folds.csv")
def sel(df, model, seed, fold, key): return json.loads(df[(df.model == model) & (df.seed == seed) & (df.fold == fold)].best_params.iloc[0])[key]
rows = []; t0 = time.perf_counter()
for seed, f, tr, te in evaluate.outer_splits(y):
    Z, _ = evaluate.transform_fold(X, tr, te); yt = y[tr]; N = len(Z); off = ~np.eye(N, dtype=bool)
    grams = {}
    grams["rbf (tuned)"] = rbf_kernel(Z, gamma=sel(E1, "rbf", seed, f, "gamma"))
    t = sel(E1, "heis-proj", seed, f, "scale"); S = Q.FeatureMap("heisenberg", 10).states(Z, t); P = Q.pauli_features(S, 10)
    grams["heis-proj (tuned t)"] = Q.projected_gram(P, P, Q.gamma0(P))
    fm = Q.FeatureMap("zz", 10)
    for name, s in (("zz-fid (tuned s)", sel(E2, "zz-fid", seed, f, "scale")), ("zz-fid (s = 1)", 1.0)):
        S = fm.states(Z, s); grams[name] = Q.fidelity_gram(S, S)
    for name, K in grams.items():
        lab = SpectralClustering(n_clusters=2, affinity="precomputed", random_state=0, assign_labels="kmeans").fit_predict(K)
        rows.append(dict(seed=seed, fold=f, method=name, ari=ARI(yt, lab), nmi=NMI(yt, lab), offdiag_mean=float(K[off].mean()),
                         cluster_balance=float(min(lab.mean(), 1 - lab.mean()))))
    lab = KMeans(2, n_init=10, random_state=0).fit_predict(Z)
    rows.append(dict(seed=seed, fold=f, method="k-means (features)", ari=ARI(yt, lab), nmi=NMI(yt, lab), offdiag_mean=np.nan, cluster_balance=float(min(lab.mean(), 1 - lab.mean()))))
    print(f"fold {seed}/{f} {time.perf_counter()-t0:.0f}s", flush=True)
R = pd.DataFrame(rows); R.to_csv("results/e6_folds.csv", index=False)
ref = R[R.method == "rbf (tuned)"].set_index(["seed", "fold"]); S_ = []
for m, g in R.groupby("method", sort=False):
    g = g.set_index(["seed", "fold"]); r = dict(method=m, ari=g.ari.mean(), ari_sd=g.ari.std(), nmi=g.nmi.mean(), nmi_sd=g.nmi.std(), offdiag_mean=g.offdiag_mean.mean(),
                                               balance=g.cluster_balance.mean())
    if m != "rbf (tuned)":
        d = (g.ari - ref.ari.reindex(g.index)).values; c = stats.nb_ci(d, 800, 200); r.update(d_ari=c["mean"], d_lo=c["ci_low"], d_hi=c["ci_high"], wins=int((d > 0).sum()))
    S_.append(r)
S_ = pd.DataFrame(S_); S_.to_csv("results/e6_summary.csv", index=False); pd.set_option("display.width", 200); print(S_.round(4).to_string())
fig, ax = plt.subplots(figsize=(6.2, 3.4)); cols = ["#1A365D", "#2B6CB0", "#2D3748", "#718096", "#A0AEC0"]
for i, (m, g) in enumerate(R.groupby("method", sort=False)): ax.bar(i, g.ari.mean(), yerr=g.ari.std(), color=cols[i % 5], capsize=3, width=.6)
ax.set_xticks(range(len(S_))); ax.set_xticklabels([m.replace(" (", "\n(") for m in S_.method], fontsize=7); ax.set_ylabel("ARI vs class label (training rows)")
ax.set_title("E6: spectral clustering on kernel Grams (15 folds)", fontsize=9); fig.tight_layout(); fig.savefig("figures/e6_ari.png", dpi=150)
print("DONE", flush=True)
