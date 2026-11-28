"""Step 9 review (Q6 FIX): shot noise must act on the test-vs-train kernel entries, not only on the training Gram."""
import numpy as np
from qhorizon import quantum_kernels as Q

RNG = np.random.default_rng(1)
Z = RNG.uniform(0, np.pi, (60, 4)); y = np.r_[np.zeros(30), np.ones(30)].astype(int)
Zte = RNG.uniform(0, np.pi, (25, 4))
SPEC = dict(encoding="zz", kernel="fidelity", scale_grid=(0.1,), C_grid=(1,))


def test_fidelity_test_gram_is_noisy_with_binomial_variance():
    shots = 100
    exact = Q.QuantumKernelSearch(**SPEC).fit(Z, y)
    noisy = Q.QuantumKernelSearch(**SPEC, shots=shots, shot_seed=3).fit(Z, y)
    Ke, Kn = exact.test_gram(Zte), noisy.test_gram(Zte)
    assert Ke.shape == Kn.shape == (25, 60)
    assert not np.allclose(Ke, Kn)                              # test entries carry shot noise
    d = Kn - Ke
    assert abs(d.mean()) < 0.01                                 # unbiased
    expected_var = float(np.mean(Ke * (1 - Ke) / shots))        # Binomial(shots, K)/shots
    assert 0.6 * expected_var < d.var() < 1.6 * expected_var


def test_projected_test_features_are_noisy():
    spec = dict(encoding="heisenberg", kernel="projected", scale_grid=(0.2,), C_grid=(1,))
    exact = Q.QuantumKernelSearch(**spec).fit(Z, y)
    noisy = Q.QuantumKernelSearch(**spec, shots=100, shot_seed=3).fit(Z, y)
    assert not np.allclose(exact.test_gram(Zte), noisy.test_gram(Zte))
    assert not np.allclose(exact.F_train_, noisy.F_train_)       # training features noisy too
