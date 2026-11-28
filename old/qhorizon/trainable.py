"""E4 trainable embedding kernel (Step 10): ZZ map with a Rot layer per qubit per rep (zero init = fixed ZZ),
trained by kernel-target alignment on a random stratified subsample of the rows passed to fit (outer-training rows
only), then an SVM on all of those rows with C tuned by inner CV.

s is the fold's tuned value: the same inner CV (same seed) as the fixed zz-fid model, so the two share s.
Gradients: forward finite differences (h = 1e-3) on the 60 parameters; Adam by hand (lr 0.05)."""
import zlib
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.model_selection import train_test_split
from . import quantum_kernels as Q


def target_alignment(K, y):
    """Kernel-target alignment with class-rescaled labels (PennyLane kernel-alignment tutorial):
    T = y' y'^T with y'_i = +1/n_plus or -1/n_minus; A = <K, T> / sqrt(<K, K> <T, T>)."""
    yy = np.where(y == 1, 1.0 / (y == 1).sum(), -1.0 / (y == 0).sum())
    T = np.outer(yy, yy)
    return float((K * T).sum() / np.sqrt((K * K).sum() * (T * T).sum()))


def centred_alignment(K, y):
    """Centred alignment (Cortes et al. 2012): removes the contribution of the kernel's mean level."""
    n = len(K); H = np.eye(n) - np.ones((n, n)) / n
    Kc = H @ K @ H; T = np.outer(2.0 * y - 1, 2.0 * y - 1); Tc = H @ T @ H
    return float((Kc * Tc).sum() / np.sqrt((Kc * Kc).sum() * (Tc * Tc).sum()))


class AlignmentTrainedZZ(BaseEstimator, ClassifierMixin):
    def __init__(self, steps=30, lr=0.05, subsample=150, h=1e-3, reps=2, train_seed=2026, inner_seed=5151,
                 scale_grid=Q.S_ZZ, C_grid=Q.C_GRID):
        self.steps, self.lr, self.subsample, self.h, self.reps = steps, lr, subsample, h, reps
        self.train_seed, self.inner_seed, self.scale_grid, self.C_grid = train_seed, inner_seed, scale_grid, C_grid

    def fit(self, Z, y):
        Z, y = np.asarray(Z, float), np.asarray(y)
        n = Z.shape[1]
        base = Q.QuantumKernelSearch(encoding="zz", kernel="fidelity", scale_grid=self.scale_grid, C_grid=self.C_grid,
                                     inner_seed=self.inner_seed).fit(Z, y)
        s = base.scale_
        rng_seed = [int(self.train_seed), zlib.crc32(np.ascontiguousarray(Z).tobytes())]
        idx, _ = train_test_split(np.arange(len(Z)), train_size=self.subsample, stratify=y,
                                  random_state=int(np.random.default_rng(rng_seed).integers(2 ** 31)))
        Zs, ys = Z[idx], y[idx]
        fm = Q.FeatureMap("zz", n, reps=self.reps, trainable=True)

        def align(W):
            S = fm.states(Zs, s, W)
            return target_alignment(Q.fidelity_gram(S, S), ys)

        W = np.zeros((self.reps, n, 3)); m = np.zeros_like(W); v = np.zeros_like(W)
        self.alignment_before_ = a0 = align(W); self.alignment_trace_ = [a0]
        for t in range(1, self.steps + 1):
            base_val = self.alignment_trace_[-1]; g = np.zeros_like(W)
            for r in range(self.reps):
                for q in range(n):
                    for k in range(3):
                        Wp = W.copy(); Wp[r, q, k] += self.h
                        g[r, q, k] = (align(Wp) - base_val) / self.h
            g = -g                                                  # minimise -alignment
            m = 0.9 * m + 0.1 * g; v = 0.999 * v + 0.001 * g * g
            W = W - self.lr * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
            self.alignment_trace_.append(align(W))
        self.alignment_after_ = self.alignment_trace_[-1]; self.W_ = W
        # diagnostics on all outer-training rows (not used for training the embedding beyond the subsample)
        Sf0, Sf1 = fm.states(Z, s, np.zeros_like(W)), fm.states(Z, s, W)
        K0, K1 = Q.fidelity_gram(Sf0, Sf0), Q.fidelity_gram(Sf1, Sf1)
        self.diag_ = dict(kta_full_before=target_alignment(K0, y), kta_full_after=target_alignment(K1, y),
                          cta_full_before=centred_alignment(K0, y), cta_full_after=centred_alignment(K1, y),
                          offdiag_before=float(K0[~np.eye(len(K0), dtype=bool)].mean()),
                          offdiag_after=float(K1[~np.eye(len(K1), dtype=bool)].mean()), W_abs_mean=float(np.abs(W).mean()))
        self.svm_ = Q.QuantumKernelSearch(encoding="zz", kernel="fidelity", scale_grid=(s,), C_grid=self.C_grid,
                                          inner_seed=self.inner_seed, W=W).fit(Z, y)
        self.scale_, self.C_ = s, self.svm_.C_
        self.best_params_ = {"scale": s, "C": self.C_}
        self.classes_ = self.svm_.classes_
        self.param_grid = {"scale": [s], "C": list(self.C_grid)}
        self.n_params = 60
        return self

    def decision_function(self, Z):
        return self.svm_.decision_function(Z)

    def predict(self, Z):
        return self.svm_.predict(Z)
