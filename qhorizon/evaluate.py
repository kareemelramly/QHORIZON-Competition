"""Shared evaluation harness (EXPERIMENT_PLAN.md §0). Fairness is enforced here:
identical outer splits for every model, preprocessing fitted on outer-training rows only,
inner-CV search inside the model factory, the same metrics for every model.

run_experiment(exp, model_name, model_factory, X, y) -> DataFrame of per-fold rows, cached to
results/<exp>_folds.csv (+ test scores in results/<exp>_scores.csv). Set recompute=True to rerun.
"""
import json
import os
import platform
import sys
import time
from importlib.metadata import version

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score,
                             roc_auc_score)
from sklearn.model_selection import StratifiedKFold

from .data import RES
from .preprocess import make_preprocessor

OUTER_SEEDS = (2026, 2027, 2028)
N_FOLDS = 5


def outer_splits(y, seeds=OUTER_SEEDS):
    """Yield (seed, fold, train_idx, test_idx); identical for every model."""
    for seed in seeds:
        for f, (tr, te) in enumerate(StratifiedKFold(N_FOLDS, shuffle=True, random_state=seed).split(np.zeros(len(y)), y)):
            yield seed, f, tr, te


def transform_fold(X, tr, te, pre_factory=make_preprocessor):
    """Fit the preprocessor on training rows only, transform both."""
    pre = pre_factory().fit(X[tr])
    return pre.transform(X[tr]), pre.transform(X[te])


def scores_of(model, Z):
    if hasattr(model, "decision_function"):
        try:
            return np.asarray(model.decision_function(Z), float)
        except AttributeError:
            pass
    return np.asarray(model.predict_proba(Z), float)[:, 1]


def n_params(model):
    est = getattr(model, "best_estimator_", model)
    if hasattr(est, "n_params"):
        return int(est.n_params)
    if hasattr(est, "steps"):
        est = est.steps[-1][1]
    if hasattr(est, "n_support_"):
        return int(np.sum(est.n_support_))
    if hasattr(est, "coef_"):
        return int(est.coef_.size + np.size(getattr(est, "intercept_", 0)))
    if hasattr(est, "n_samples_fit_"):
        return int(est.n_samples_fit_)
    return -1


def fold_metrics(y, score, pred):
    """Gamma = 1 is the positive class for every metric (Gate A)."""
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return dict(roc_auc=roc_auc_score(y, score), pauc_fpr01=roc_auc_score(y, score, max_fpr=0.1),
                accuracy=accuracy_score(y, pred), bal_acc=balanced_accuracy_score(y, pred),
                f1=f1_score(y, pred, pos_label=1, zero_division=0),
                sensitivity=tp / (tp + fn) if tp + fn else np.nan, specificity=tn / (tn + fp) if tn + fp else np.nan)


def edge_hits(model):
    """Parameters whose selected value sits on the edge of a list grid (edge rule, Step 4)."""
    grid, best = getattr(model, "param_grid", None), getattr(model, "best_params_", None)
    if not grid or not best:
        return []
    grids = grid if isinstance(grid, list) else [grid]
    hits = []
    for g in grids:
        for k, vals in g.items():
            vals = list(vals)
            if k in best and len(vals) > 1 and all(isinstance(v, (int, float)) for v in vals):
                if best[k] in (min(vals), max(vals)):
                    hits.append(f"{k}={best[k]}")
    return hits


def fit_fold(X, y, tr, te, model_factory, pre_factory=make_preprocessor):
    """The only code path that fits anything: preprocessing and model see training rows only."""
    Ztr, Zte = transform_fold(X, tr, te, pre_factory)
    t0 = time.perf_counter()
    model = model_factory().fit(Ztr, y[tr])
    return model, Ztr, Zte, time.perf_counter() - t0


def code_version():
    """Hash of the qhorizon package source (cache invalidation when code changes)."""
    import hashlib, glob
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.py"))):
        h.update(open(f, "rb").read())
    return h.hexdigest()[:12]


def config_key(model_factory, seeds, pre_factory):
    """Cache key: model settings (repr includes grids), seeds, preprocessing and code version."""
    import hashlib
    desc = f"{model_factory()!r}|{tuple(seeds)}|{getattr(pre_factory, '__name__', repr(pre_factory))}|{code_version()}"
    return hashlib.sha256(desc.encode()).hexdigest()[:16]


def _paths(exp):
    return os.path.join(RES, f"{exp}_folds.csv"), os.path.join(RES, f"{exp}_scores.csv")


def run_experiment(exp, model_name, model_factory, X, y, recompute=False, seeds=OUTER_SEEDS,
                   pre_factory=make_preprocessor, extra=None, save=True):
    fp_folds, fp_scores = _paths(exp)
    key = config_key(model_factory, seeds, pre_factory)
    if save and not recompute and os.path.exists(fp_folds):
        old = pd.read_csv(fp_folds)
        hit = old[(old.model == model_name) & (old.get("config_key", pd.Series(dtype=str)) == key)]
        if len(hit) == len(tuple(seeds)) * N_FOLDS:
            return hit.reset_index(drop=True)
        saved = old[old.model == model_name]
        if os.environ.get("QH_USE_SAVED") == "1" and len(saved) == len(tuple(seeds)) * N_FOLDS:
            # run_all.py default: reuse the saved fits even if the code hash changed since they were made
            print(f"[saved] {exp}/{model_name}: using the saved fits in {os.path.basename(fp_folds)}")
            return saved.reset_index(drop=True)
        if (old.model == model_name).any():
            print(f"[cache] {exp}/{model_name}: stored rows do not match the current settings or code; recomputing")
    rows, srows = [], []
    for seed, f, tr, te in outer_splits(y, seeds):
        model, Ztr, Zte, t_fit = fit_fold(X, y, tr, te, model_factory, pre_factory)
        sc = scores_of(model, Zte)
        pred = np.asarray(model.predict(Zte)).astype(int)
        r = dict(exp=exp, model=model_name, config_key=key, seed=seed, fold=f, n_train=len(tr), n_test=len(te),
                 train_seconds=round(t_fit, 3), n_params=n_params(model),
                 best_params=json.dumps(getattr(model, "best_params_", {}), default=float),
                 edge_hits=json.dumps(edge_hits(model)),
                 test_hash=int(np.sum(te * 2654435761 % 1000003)), **fold_metrics(y[te], sc, pred))
        if extra:
            r.update(extra(model, Ztr, Zte))
        rows.append(r)
        srows += [dict(model=model_name, seed=seed, fold=f, sample_pos=int(i), y=int(yy), score=float(s))
                  for i, yy, s in zip(te, y[te], sc)]
    df = pd.DataFrame(rows)
    if save:
        os.makedirs(RES, exist_ok=True)
        for path, new in ((fp_folds, df), (fp_scores, pd.DataFrame(srows))):
            if os.path.exists(path):
                old = pd.read_csv(path)
                new = pd.concat([old[old.model != model_name], new], ignore_index=True)
            new.to_csv(path, index=False)
        write_env(exp)
    return df


def write_env(exp):
    from .data import SHA256, SAMPLE_SEED
    env = dict(python=sys.version.split()[0], platform=platform.platform(), outer_seeds=list(OUTER_SEEDS),
               inner_seed=5151, sample_seed=SAMPLE_SEED, data_sha256=SHA256,
               versions={p: version(p) for p in ["pennylane", "pennylane_lightning", "numpy", "scipy", "scikit-learn", "pandas"]})
    json.dump(env, open(os.path.join(RES, f"{exp}_env.json"), "w"), indent=2)


from sklearn.base import BaseEstimator as _BE, ClassifierMixin as _CM, clone as _clone


class TopN(_BE, _CM):
    """E3 width rule (pre-registered, Step 2): keep the n features with the largest univariate |ROC-AUC - 0.5|,
    ranked on the rows passed to fit (outer-training rows only), then fit a clone of `inner` on them.
    Attribute access falls through to the fitted inner model (best_params_, K_train_, param_grid, ...)."""

    def __init__(self, inner=None, n=10):
        self.inner, self.n = inner, n

    def fit(self, Z, y):
        from sklearn.metrics import roc_auc_score
        Z = np.asarray(Z, float)
        a = np.array([abs(roc_auc_score(y, Z[:, j]) - 0.5) for j in range(Z.shape[1])])
        self.cols_ = np.sort(np.argsort(-a, kind="stable")[: self.n])
        self.est_ = _clone(self.inner).fit(Z[:, self.cols_], y)
        self.classes_ = self.est_.classes_
        return self

    def decision_function(self, Z):
        return self.est_.decision_function(np.asarray(Z, float)[:, self.cols_])

    def predict(self, Z):
        return self.est_.predict(np.asarray(Z, float)[:, self.cols_])

    def __getattr__(self, k):
        if k in ("est_", "inner", "n") or k.startswith("__"):
            raise AttributeError(k)
        return getattr(self.__dict__["est_"], k) if "est_" in self.__dict__ else (_ for _ in ()).throw(AttributeError(k))
