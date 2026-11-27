"""Step 4 harness tests: labels, sample hygiene, leakage, split identity, determinism, shuffled labels."""
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from qhorizon import classical, data, evaluate
from qhorizon.preprocess import make_preprocessor


@pytest.fixture(scope="module")
def full():
    return data.load_magic()


@pytest.fixture(scope="module")
def exp():
    return data.load_experiment()


def test_labels_gamma_positive(full):
    X, y = full
    assert y.sum() == 12332 and (1 - y).sum() == 6688          # UCI: g = 12332, h = 6688


def test_auc_convention():
    rng = np.random.default_rng(0)
    raw = rng.integers(0, 2, 500)            # PMLB coding, hadron = 1
    s = rng.normal(size=500) + raw
    y = 1 - raw                              # our coding, gamma = 1
    assert np.isclose(roc_auc_score(y, -s), roc_auc_score(raw, s))


def test_sample_disjoint_from_dev(full):
    X, y = full
    idx, dev = data.experiment_sample(X, y), data.dev_indices()
    assert len(np.intersect1d(idx, dev)) == 0
    key = data._row_keys(X, y)
    assert not key.iloc[idx].isin(set(key.iloc[dev])).any()
    assert key.iloc[idx].is_unique


def test_sample_class_ratio_and_order(full):
    X, y = full
    idx = data.experiment_sample(X, y)
    pool = data.experiment_pool(X, y)
    assert abs(y[idx].mean() - y[pool].mean()) < 0.02
    assert abs(y[idx][:100].mean() - y[pool].mean()) < 0.15     # not class-sorted


def test_stratified_batches_ratio():
    y = np.r_[np.ones(520), np.zeros(280)].astype(int)   # sorted on purpose
    batches = data.stratified_batches(y, 32, np.random.default_rng(1))
    assert sorted(np.concatenate(batches).tolist()) == list(range(800))
    assert all(abs(y[b].mean() - 0.65) < 0.1 for b in batches)


class _Spy:
    fitted_rows = []

    def __init__(self):
        self.p = make_preprocessor()

    def fit(self, Z):
        _Spy.fitted_rows.append(Z.copy()); self.p.fit(Z); return self

    def transform(self, Z):
        return self.p.transform(Z)

    def fit_transform(self, Z):
        return self.fit(Z).transform(Z)


def _leaked(fold_fn, X, tr, te):
    _Spy.fitted_rows = []
    fold_fn(X, tr, te, _Spy)
    train_set = {r.tobytes() for r in X[tr]}
    return any(any(r.tobytes() not in train_set for r in Z) for Z in _Spy.fitted_rows)


def _wrong_fold(X, tr, te, pre_factory):
    """Starter notebook 09 pattern: scaler.fit_transform(X_test)."""
    p = pre_factory()
    Ztr = p.fit_transform(X[tr])
    Zte = pre_factory().fit_transform(X[te])
    return Ztr, Zte


def test_leakage_detected_only_for_wrong_pipeline(exp):
    X, y = exp
    seed, f, tr, te = next(evaluate.outer_splits(y))
    assert not _leaked(evaluate.transform_fold, X, tr, te)
    assert _leaked(_wrong_fold, X, tr, te)


def test_split_identity_across_models(exp):
    X, y = exp
    sub = np.arange(300)
    a = evaluate.run_experiment("t", "rbf", classical.rbf, X[sub], y[sub], seeds=(2026,), save=False)
    b = evaluate.run_experiment("t", "knn", classical.knn, X[sub], y[sub], seeds=(2026,), save=False)
    assert a.test_hash.tolist() == b.test_hash.tolist()


def test_determinism(exp):
    X, y = exp
    sub = np.arange(300)
    a = evaluate.run_experiment("t", "rbf", classical.rbf, X[sub], y[sub], seeds=(2026,), save=False)
    b = evaluate.run_experiment("t", "rbf", classical.rbf, X[sub], y[sub], seeds=(2026,), save=False)
    pd.testing.assert_frame_equal(a.drop(columns="train_seconds"), b.drop(columns="train_seconds"))


def test_shuffled_labels_chance(exp):
    """Full nested tuning (25 RBF configurations), 15 folds; tolerance ±0.03 (Step 4 review)."""
    X, y = exp
    ys = np.random.default_rng(7).permutation(y)
    r = evaluate.run_experiment("t", "rbf", classical.rbf, X, ys, save=False)
    assert abs(r.bal_acc.mean() - 0.5) < 0.03 and abs(r.roc_auc.mean() - 0.5) < 0.03


def test_test_rows_cannot_influence_fit(exp):
    """Randomise outer-test features and permute their labels: selection and fitted model must be identical."""
    X, y = exp
    seed, f, tr, te = next(evaluate.outer_splits(y))
    m1, Ztr1, _, _ = evaluate.fit_fold(X, y, tr, te, classical.rbf)
    X2, y2 = X.copy(), y.copy()
    rng = np.random.default_rng(3)
    X2[te] = rng.uniform(X.min(0), X.max(0), size=(len(te), X.shape[1]))
    y2[te] = rng.permutation(y[te])
    m2, Ztr2, _, _ = evaluate.fit_fold(X2, y2, tr, te, classical.rbf)
    assert m1.best_params_ == m2.best_params_
    assert np.array_equal(Ztr1, Ztr2)
    assert np.array_equal(m1.decision_function(Ztr1), m2.decision_function(Ztr2))


def test_edge_hits_logged():
    from sklearn.model_selection import GridSearchCV
    from sklearn.svm import SVC
    class M: param_grid = {"gamma": [0.01, 0.1, 1], "C": [1, 10]}; best_params_ = {"gamma": 0.01, "C": 10}
    assert evaluate.edge_hits(M()) == ["gamma=0.01", "C=10"]
