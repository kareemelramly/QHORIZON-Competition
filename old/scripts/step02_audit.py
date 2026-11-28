"""Step 2 data audit of MAGIC Gamma Telescope (full file, descriptive only; no model training).

    python scripts/step02_audit.py
Outputs: results/step02_audit.json, results/step02_describe.csv, figures/magic_correlation.png
PCA here is descriptive (full data). Experiments fit any reduction on training folds only.
"""
import json, os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step01_screen import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")


def main():
    os.makedirs(FIG, exist_ok=True)
    X, y = load("magic")
    n, d = X.shape
    counts = {int(k): int(v) for k, v in zip(*np.unique(y, return_counts=True))}
    assert sum(counts.values()) == n, "class counts do not sum to N"
    full = X.assign(target=y)
    dup_mask = full.duplicated(keep=False)
    feat_dup = X.duplicated(keep=False)
    conflict = int(full[feat_dup].groupby(list(X.columns)).target.nunique().gt(1).sum())
    screened = pd.read_csv(os.path.join(RES, "step01_phaseB_subsample_magic.csv")).row_index.to_numpy()
    pool = np.setdiff1d(np.arange(n), screened)
    # duplicate groups that straddle screened and pool rows
    key = X.round(10).astype(str).agg("|".join, axis=1)
    straddle = int(len(set(key.iloc[screened]) & set(key.iloc[pool])))
    desc = X.describe().T
    desc["skew"] = X.skew()
    desc["n_zero"] = (X == 0).sum()
    desc.to_csv(os.path.join(RES, "step02_describe.csv"))
    corr = X.corr(method="pearson")
    Zs = StandardScaler().fit_transform(X)
    cum = np.cumsum(PCA().fit(Zs).explained_variance_ratio_)
    comps = {f"{int(t*100)}%": int(np.searchsorted(cum, t) + 1) for t in (0.80, 0.90, 0.95)}
    top_pairs = (corr.where(np.triu(np.ones_like(corr, bool), 1)).stack().abs().sort_values(ascending=False).head(5))
    out = dict(
        n_rows=n, n_features=d, feature_types="all continuous (float)", class_counts=counts,
        class_labels={"0": "gamma (signal)", "1": "hadron (background)"},
        positive_rate=round(counts[1] / n, 4), majority_baseline_accuracy=round(max(counts.values()) / n, 4),
        missing_values=int(X.isna().sum().sum()),
        exact_duplicate_rows_incl_label=int(dup_mask.sum()), duplicate_rows_beyond_first=int(full.duplicated().sum()),
        feature_duplicate_groups_with_conflicting_labels=conflict,
        screened_rows=int(len(screened)), experiment_pool_rows=int(len(pool)),
        experiment_pool_positive_rate=round(float(y[pool].mean()), 4),
        duplicate_groups_straddling_screened_and_pool=straddle,
        pca_components_for_variance=comps, pca_cumulative=[round(float(c), 4) for c in cum],
        top_abs_correlations={f"{a}~{b}": round(float(corr.loc[a, b]), 3) for (a, b) in top_pairs.index},
        most_skewed=desc["skew"].abs().sort_values(ascending=False).head(3).round(2).to_dict(),
    )
    json.dump(out, open(os.path.join(RES, "step02_audit.json"), "w"), indent=2)

    # Figure: diverging blue <-> gray <-> red, fixed [-1, 1], values printed (identity not by colour alone)
    cmap = LinearSegmentedColormap.from_list("div", ["#0e3d7e", "#338ced", "#efefef", "#ec4647", "#8f1d1e"])
    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=200)
    im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1)
    for i in range(d):
        for j in range(d):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.5,
                    color="#efefef" if abs(v) > 0.6 else "#191919")
    ax.set_xticks(range(d), corr.columns, rotation=45, ha="right", fontsize=7, color="#191919")
    ax.set_yticks(range(d), corr.columns, fontsize=7, color="#191919")
    ax.set_xticks(np.arange(-.5, d), minor=True); ax.set_yticks(np.arange(-.5, d), minor=True)
    ax.grid(which="minor", color="#ffffff", linewidth=2); ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=7, colors="#666666"); cb.outline.set_visible(False)
    cb.set_label("Pearson correlation", fontsize=7, color="#666666")
    ax.set_title(f"MAGIC features: pairwise correlation (N = {n:,})", fontsize=9, color="#191919", loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "magic_correlation.png"))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
