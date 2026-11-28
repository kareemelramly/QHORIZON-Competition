"""MAGIC data: SHA-checked loader, development set, experiment pool and sample.

Source: UCI dataset 159, MAGIC Gamma Telescope (Bock et al. 2004), via PMLB
(Romano et al. 2021) at commit 7c1f4bdc00136dc2e55c87fa6b8ba6e8af6d1a68, file datasets/magic/magic.tsv.gz.
PMLB codes hadron = 1; we recode once here to gamma = 1 (positive, UCI's signal class).
The raw file is sorted by class (12,332 gammas, then 6,688 hadrons): never slice its first rows.
"""
import hashlib
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "magic.tsv.gz")
SHA256 = "c823ea26d676538f9194d41f290798ff2f3fe59255c340418fd9439d8fc9c07f"
RES = os.path.join(ROOT, "results")
DEV_FILE = os.path.join(RES, "step01_phaseB_subsample_magic.csv")
SAMPLE_FILE = os.path.join(RES, "exp_sample_indices.csv")
FEATURES = ["FLength", "FWidth", "FSize", "FConc", "FConc1", "FAsym", "FM3Long", "FM3Trans", "FAlpha", "FDist"]
SAMPLE_SEED, SAMPLE_N = 2026, 1000


def load_magic():
    """Return X (DataFrame, 19,020 x 10) and y (gamma = 1, hadron = 0)."""
    h = hashlib.sha256(open(RAW, "rb").read()).hexdigest()
    if h != SHA256:
        raise ValueError(f"magic.tsv.gz SHA-256 mismatch: {h}")
    d = pd.read_csv(RAW, sep="\t")
    y = (1 - d.pop("target").to_numpy()).astype(int)   # PMLB hadron=1 -> gamma=1
    return d[FEATURES], y


def _row_keys(X, y):
    return X.round(10).astype(str).agg("|".join, axis=1) + "|" + pd.Series(y, index=X.index).astype(str)


def dev_indices():
    """The 1000 rows seen in Step 1 (screen and Phase B); model selection only."""
    return pd.read_csv(DEV_FILE).row_index.to_numpy()


def experiment_pool(X, y):
    """All rows minus the dev rows, minus rows duplicating a dev row, then de-duplicated."""
    dev = dev_indices()
    key = _row_keys(X, y)
    pool = np.setdiff1d(np.arange(len(y)), dev)
    pool = pool[~key.iloc[pool].isin(set(key.iloc[dev])).to_numpy()]
    pool = pool[~key.iloc[pool].duplicated().to_numpy()]
    return pool


def experiment_sample(X, y, recompute=False):
    """Stratified random 1000-row sample of the pool (seed 2026); indices cached to results/."""
    if os.path.exists(SAMPLE_FILE) and not recompute:
        return pd.read_csv(SAMPLE_FILE).row_index.to_numpy()
    pool = experiment_pool(X, y)
    rng = np.random.default_rng(SAMPLE_SEED)
    yp = y[pool]
    idx = np.concatenate([rng.choice(pool[yp == k], round(SAMPLE_N * np.mean(yp == k)), replace=False)
                          for k in (0, 1)])
    idx = rng.permutation(idx)          # random order: never class-sorted
    os.makedirs(RES, exist_ok=True)
    pd.DataFrame({"row_index": idx}).to_csv(SAMPLE_FILE, index=False)
    return idx


def load_experiment():
    """X (ndarray 1000 x 10), y for the experiment sample."""
    X, y = load_magic()
    idx = experiment_sample(X, y)
    return X.to_numpy(float)[idx], y[idx]


def stratified_batches(y, batch_size, rng):
    """Shuffled mini-batches whose class ratio tracks the overall ratio (for VQC training)."""
    pos, neg = rng.permutation(np.flatnonzero(y == 1)), rng.permutation(np.flatnonzero(y == 0))
    n_b = int(np.ceil(len(y) / batch_size))
    parts = [np.concatenate([p, n]) for p, n in zip(np.array_split(pos, n_b), np.array_split(neg, n_b))]
    return [rng.permutation(b) for b in parts]
