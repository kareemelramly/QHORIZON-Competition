"""Step 5 quantum-module tests (TR-T1 to TR-T11 as adapted in steps/step_05_quantum.md)."""
import numpy as np
import pytest

from qhorizon import data, evaluate, quantum_kernels as Q, vqc
from qhorizon.preprocess import make_preprocessor

RNG = np.random.default_rng(0)
X10 = RNG.uniform(0, np.pi, (20, 10))


@pytest.mark.parametrize("enc,kernel,s", [("zz", "fidelity", 0.1), ("heisenberg", "fidelity", 1.0),
                                          ("angle", "fidelity", 1.0), ("heisenberg", "projected", 1.0),
                                          ("angle", "projected", 1.0), ("amplitude", "fidelity", 1.0)])
def test_gram_symmetric_psd_unit_diagonal(enc, kernel, s):
    fm = Q.FeatureMap(enc, 10)
    S = fm.states(X10, s)
    if kernel == "fidelity":
        K = Q.fidelity_gram(S, S)
    else:
        P = Q.pauli_features(S, fm.n); K = Q.projected_gram(P, P, Q.gamma0(P))
    assert np.allclose(K, K.T, atol=1e-12)
    assert Q.min_eig(K) >= -1e-8
    assert np.allclose(np.diag(K), 1.0, atol=1e-10)


def test_hand_derived_kernels():
    x, xp, s = 0.7, 2.1, 0.9
    # 1 qubit, RY(s x)|0>: <psi(x)|psi(x')> = cos(s (x - x')/2)  ->  K = cos^2(s (x - x')/2)
    fm = Q.FeatureMap("angle", 1)
    S = fm.states(np.array([[x], [xp]]), s)
    assert np.isclose(Q.fidelity_gram(S, S)[0, 1], np.cos(s * (x - xp) / 2) ** 2)
    # 1 qubit, H then P(2 s x): (|0> + e^{2isx}|1>)/sqrt2  ->  K = cos^2(s (x - x'))
    fm = Q.FeatureMap("zonly", 1, reps=1)
    S = fm.states(np.array([[x], [xp]]), s)
    assert np.isclose(Q.fidelity_gram(S, S)[0, 1], np.cos(s * (x - xp)) ** 2)
    # 2 qubits, product angle state: K = prod_i cos^2(s (x_i - x'_i)/2)
    a, b = np.array([0.3, 1.2]), np.array([2.0, 0.4])
    S = Q.FeatureMap("angle", 2).states(np.vstack([a, b]), s)
    assert np.isclose(Q.fidelity_gram(S, S)[0, 1], np.prod(np.cos(s * (a - b) / 2) ** 2))


@pytest.mark.parametrize("enc,s", [("zz", 0.1), ("heisenberg", 1.0)])
def test_statevector_matches_compute_uncompute_10x10(enc, s):
    fm = Q.FeatureMap(enc, 10)
    Xb = X10[:10]
    S = fm.states(Xb, s); K = Q.fidelity_gram(S, S)
    Kcu = np.array([[fm.compute_uncompute(Xb[i], Xb[j], s) for j in range(10)] for i in range(10)])
    assert np.max(np.abs(K - Kcu)) < 1e-10


def test_amplitude_equals_squared_cosine():
    fm = Q.FeatureMap("amplitude", 10)
    S = fm.states(X10, 1.0)
    U = X10 / np.linalg.norm(X10, axis=1, keepdims=True)
    assert fm.n == 4 and np.allclose(Q.fidelity_gram(S, S), (U @ U.T) ** 2, atol=1e-10)


def test_pauli_features_product_state():
    s = 1.3
    P = Q.pauli_features(Q.FeatureMap("angle", 10).states(X10, s), 10)
    assert np.allclose(P[:, 0::3], np.sin(s * X10)) and np.allclose(P[:, 1::3], 0) and np.allclose(P[:, 2::3], np.cos(s * X10))


def test_depolarizing_closed_form_two_qubits():
    v, n = 0.7, 2
    S = Q.FeatureMap("zz", 2).states(RNG.uniform(0, np.pi, (2, 2)), 0.5)
    rho = [np.outer(s, s.conj()) for s in S]
    rv = [v * r + (1 - v) * np.eye(4) / 4 for r in rho]
    explicit = np.trace(rv[0] @ rv[1]).real
    assert np.isclose(explicit, Q.depolarize(Q.fidelity_gram(S, S)[0, 1], v, n))


def test_shot_models_unbiased():
    rng = np.random.default_rng(1)
    K, shots, reps = 0.3, 1000, 4000
    draws = np.array([Q.shots_fidelity(np.array([[K]]), shots, rng, symmetric=False)[0, 0] for _ in range(reps)])
    se = np.sqrt(K * (1 - K) / shots / reps)
    assert abs(draws.mean() - K) < 3 * se
    phi = np.full(reps, 0.4)
    est = Q.shots_pauli(phi, shots, rng)
    assert abs(est.mean() - 0.4) < 3 * np.sqrt((1 - 0.4 ** 2) / shots / reps)


def test_noisy_grams_psd_handling():
    fm = Q.FeatureMap("heisenberg", 10)
    S = fm.states(X10, 1.0); rng = np.random.default_rng(2)
    P = Q.shots_pauli(Q.pauli_features(S, 10), 100, rng)
    assert Q.min_eig(Q.projected_gram(P, P, Q.gamma0(P))) >= -1e-8     # projected stays PSD under shot noise
    Kn = Q.shots_fidelity(Q.fidelity_gram(S, S), 100, rng)
    assert Q.min_eig(Q.clip_psd(Kn)) >= -1e-8


def test_no_entanglement_has_no_two_qubit_gates():
    assert Q.FeatureMap("zz", 10, entanglement="none").circuit_cost("fidelity", 0.1)["two_qubit"] == 0
    assert Q.FeatureMap("angle", 10).circuit_cost("fidelity", 1.0)["two_qubit"] == 0
    assert Q.FeatureMap("zz", 10).circuit_cost("fidelity", 0.1)["two_qubit"] > 0


@pytest.mark.parametrize("enc,d", [("angle", 11), ("zz", 11), ("zonly", 11), ("heisenberg", 11), ("amplitude", 1025)])
def test_more_than_ten_qubits_raises(enc, d):
    with pytest.raises(ValueError):
        Q.FeatureMap(enc, d)


def test_vqc_eleven_qubits_raises():
    with pytest.raises(ValueError):
        vqc.VQC(epochs=0, n_sub=None).fit(RNG.uniform(0, np.pi, (8, 11)), np.r_[np.ones(4), np.zeros(4)].astype(int))


def test_heisenberg_two_qubits_rejected():
    with pytest.raises(ValueError):
        Q.FeatureMap("heisenberg", 2)


def test_trainable_zz_at_zero_equals_fixed_zz():
    W = np.zeros((2, 10, 3))
    a = Q.FeatureMap("zz", 10, trainable=True).states(X10[:4], 0.1, W)
    b = Q.FeatureMap("zz", 10).states(X10[:4], 0.1)
    assert np.allclose(Q.fidelity_gram(a, a), Q.fidelity_gram(b, b))


def _dev_rows(n):
    X, y = data.load_magic(); dev = data.dev_indices()
    idx = np.random.default_rng(4).choice(dev, n, replace=False)
    return X.to_numpy(float)[idx], y[idx]


def test_vqc_loss_decreases_toy():
    X = RNG.uniform(0, np.pi, (160, 4)); y = (X[:, 0] + X[:, 1] > np.pi).astype(int)
    m = vqc.VQC(epochs=3, n_sub=None, seed=1).fit(X, y)
    assert m.loss_epochs_[-1] < m.loss_epochs_[0]


def test_vqc_loss_decreases_magic_10_qubits():
    X, y = _dev_rows(200)
    Z = make_preprocessor().fit_transform(X)
    m = vqc.VQC(epochs=3, n_sub=None, seed=1).fit(Z, y)
    assert m.n_ == 10 and m.loss_epochs_[-1] < m.loss_epochs_[0]


def test_vqc_no_ignored_feature_without_entanglement():
    X = RNG.uniform(0, np.pi, (16, 10)); y = np.r_[np.ones(8), np.zeros(8)].astype(int)
    m = vqc.VQC(entanglement="none", epochs=0, n_sub=None, seed=3).fit(X, y)
    base = m.decision_function(X[:1])[0]
    for i in range(10):
        x2 = X[:1].copy(); x2[0, i] += 0.5
        assert abs(m.decision_function(x2)[0] - base) > 1e-6


@pytest.mark.parametrize("name", ["heis-proj", "zz-fid"])
def test_quantum_fit_ignores_test_rows(name):
    """Step 4 promise: random test features + permuted test labels leave selection and model unchanged."""
    X, y = _dev_rows(150)
    tr, te = np.arange(120), np.arange(120, 150)
    m1, Z1, _, _ = evaluate.fit_fold(X, y, tr, te, Q.factory(name))
    X2, y2 = X.copy(), y.copy()
    rng = np.random.default_rng(5)
    X2[te] = rng.uniform(X.min(0), X.max(0), size=(len(te), X.shape[1])); y2[te] = rng.permutation(y[te])
    m2, Z2, _, _ = evaluate.fit_fold(X2, y2, tr, te, Q.factory(name))
    assert m1.best_params_ == m2.best_params_
    assert np.array_equal(m1.decision_function(Z1), m2.decision_function(Z2))


def test_test_gram_uses_cached_training_states():
    X, y = _dev_rows(120)
    Z = make_preprocessor().fit_transform(X)
    m = Q.factory("heis-proj")().fit(Z, y)
    assert np.allclose(m.test_gram(Z), m.K_train_, atol=1e-12)


def test_geometric_difference_identical_kernels_small():
    from qhorizon.stats import geometric_difference
    S = Q.FeatureMap("heisenberg", 10).states(X10, 1.0)
    P = Q.pauli_features(S, 10); K = Q.projected_gram(P, P, Q.gamma0(P))
    g = geometric_difference(K, K)
    assert g is not None and g["g_gen"] <= 1.0 + 1e-6


def test_vqc_prior_from_training_rows_only():
    X, y = _dev_rows(80)
    tr, te = np.arange(60), np.arange(60, 80)
    fac = lambda: vqc.VQC(epochs=1, n_sub=None, seed=2)
    m1, Z1, _, _ = evaluate.fit_fold(X, y, tr, te, fac)
    y2 = y.copy(); y2[te] = 1 - y[te]
    m2, Z2, _, _ = evaluate.fit_fold(X, y2, tr, te, fac)
    assert m1.b_ == m2.b_ and np.allclose(m1.decision_function(Z1), m2.decision_function(Z2))
