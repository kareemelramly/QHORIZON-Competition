"""Quantum kernels (Step 5). Every circuit is <= 10 qubits (asserted at construction).

Encodings (features already in [0, pi]; s or t is the tuned input scale):
  angle       RY(s*x_i) per qubit (product state)
  zonly       reps x [H, P(2 s x_i)]                       (ZZ map with entanglement removed)
  zz          reps x [H, P(2 s x_i), pairs CNOT-P(phi_ij)-CNOT], phi_ij = 2(pi - s x_i)(pi - s x_j)
              Havlicek et al. 2019 (arXiv:1804.11326); phi convention as Qiskit's ZZFeatureMap
              (https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.circuit.library.zz_feature_map)
              pair_mode: "full" | "noquad" (drop 2 s^2 x_i x_j) | "fixed" (phi = 2 pi^2, data-independent)
  amplitude   L2-normalised x padded to 2^n amplitudes (qml.AmplitudeEmbedding); zero vector gets 1e-9
  heisenberg  fixed random Rot per qubit (seed 2026), then L Trotter layers of
              exp(-i (t/L) x_j (XX + YY + ZZ)) on ring pairs (j, j+1 mod n)
              Bowles, Ahmed & Schuld 2024 (arXiv:2403.07059, App. C10) and Huang et al. 2021;
              adapted from d+1 to d qubits (competition limit 10); n = 2 rejected (degenerate ring)
  zz + trainable: a Rot layer per qubit per rep with weights W (zero init = fixed ZZ), for E4

Kernels:
  fidelity    K = |<psi(x)|psi(x')>|^2 from statevectors (exact infinite-shot value of the
              compute-uncompute circuit U(x')^dag U(x), P(0...0); route="compute_uncompute" is the reference)
  projected   K = exp(-gamma * sum_k sum_P (tr[P rho_k(x)] - tr[P rho_k(x')])^2), 1-RDM Pauli features,
              gamma = 1 / (Var(phi) * dim(phi)) from training rows (Huang et al. 2021, Bowles C24)
Shots: fidelity Binomial(shots, K)/shots per entry (training Gram symmetrised, unit diagonal);
       projected: each <P> estimated as 2*Binomial(shots, (1+<P>)/2)/shots - 1.
Depolarizing (global, visibility v): K -> v^2 K + (1 - v^2)/2^n.
"""
import numpy as np
import pennylane as qml
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import SVC

MAX_QUBITS = 10
ROT_SEED = 2026
ENCODINGS = ("angle", "zonly", "zz", "amplitude", "heisenberg")


class FeatureMap:
    def __init__(self, encoding, n_features, reps=2, entanglement="linear", pair_mode="full",
                 trotter_layers=3, trainable=False, rot_seed=None):
        if encoding not in ENCODINGS:
            raise ValueError(f"unknown encoding {encoding}")
        self.encoding, self.d = encoding, int(n_features)
        self.n = int(np.ceil(np.log2(max(self.d, 2)))) if encoding == "amplitude" else self.d
        if self.n > MAX_QUBITS:
            raise ValueError(f"{self.n} qubits exceeds the competition limit of {MAX_QUBITS}")
        if encoding == "heisenberg" and self.n < 3:
            raise ValueError("Heisenberg ring needs n >= 3 (n = 2 is degenerate: only x0 + x1 enters)")
        if encoding == "zz" and entanglement == "none":
            encoding = self.encoding = "zonly"
        self.reps, self.entanglement, self.pair_mode = reps, entanglement, pair_mode
        self.L, self.trainable = trotter_layers, trainable
        self.wires = list(range(self.n))
        self.rot_seed = ROT_SEED if rot_seed is None else int(rot_seed)
        self.rot = np.random.default_rng(self.rot_seed).uniform(0, 2 * np.pi, (self.n, 3))
        self.dev = qml.device("default.qubit", wires=self.n)

    # ---- circuit ----
    def pairs(self):
        if self.entanglement == "none" or self.n < 2:
            return []
        p = [(i, i + 1) for i in range(self.n - 1)]
        if self.entanglement == "ring" and self.n > 2:
            p.append((self.n - 1, 0))
        return p

    def _pair_angle(self, a, b, s):
        if self.pair_mode == "noquad":
            return 2 * (np.pi ** 2 - np.pi * s * (a + b))
        if self.pair_mode == "fixed":
            return 2 * np.pi ** 2 + 0 * a
        return 2 * (np.pi - s * a) * (np.pi - s * b)

    def apply(self, x, s, W=None):
        e = self.encoding
        if e == "angle":
            for w in self.wires:
                qml.RY(s * x[..., w], wires=w)
        elif e in ("zonly", "zz"):
            for r in range(self.reps):
                for w in self.wires:
                    qml.Hadamard(w)
                    qml.PhaseShift(2 * s * x[..., w], wires=w)
                    if self.trainable and W is not None:
                        qml.Rot(*W[r, w], wires=w)
                if e == "zz":
                    for i, j in self.pairs():
                        qml.CNOT([i, j])
                        qml.PhaseShift(self._pair_angle(x[..., i], x[..., j], s), wires=j)
                        qml.CNOT([i, j])
        elif e == "amplitude":
            qml.AmplitudeEmbedding(_nonzero(x), wires=self.wires, normalize=True, pad_with=0.0)
        elif e == "heisenberg":
            for w in self.wires:
                qml.Rot(*self.rot[w], wires=w)
            ring = [(j, (j + 1) % self.n) for j in range(self.n)]
            for _ in range(self.L):
                for j, k in ring:
                    th = 2 * (s / self.L) * x[..., j]       # IsingXX(phi) = exp(-i phi/2 XX)
                    qml.IsingXX(th, wires=[j, k]); qml.IsingYY(th, wires=[j, k]); qml.IsingZZ(th, wires=[j, k])

    def states(self, X, s, W=None):
        X = np.atleast_2d(np.asarray(X, float))

        @qml.qnode(self.dev)
        def c(x):
            self.apply(x, s, W)
            return qml.state()
        return np.asarray(c(X))

    def compute_uncompute(self, x1, x2, s, W=None):
        """Reference route: P(0...0) of U(x2)^dag U(x1)."""
        @qml.qnode(self.dev)
        def c(a, b):
            self.apply(a, s, W)
            qml.adjoint(self.apply)(b, s, W)
            return qml.probs(wires=self.wires)
        return float(c(np.asarray(x1, float), np.asarray(x2, float))[0])

    def circuit_cost(self, kernel="fidelity", s=1.0):
        """qubits, depth, gates, two-qubit gates (qml.specs; logical, untranspiled = lower bounds)."""
        x = np.full(self.d, 0.5)
        if kernel == "fidelity":
            @qml.qnode(self.dev)
            def c(a, b):
                self.apply(a, s); qml.adjoint(self.apply)(b, s); return qml.probs(wires=self.wires)
            r = qml.specs(c)(x, x)["resources"]
        else:
            @qml.qnode(self.dev)
            def c(a):
                self.apply(a, s); return qml.state()
            r = qml.specs(c)(x)["resources"]
        return dict(qubits=self.n, depth=r.depth, gates=r.num_gates, two_qubit=int(dict(r.gate_sizes).get(2, 0)),
                    circuits_per_gram=("N(N-1)/2" if kernel == "fidelity" else "3N (one per Pauli basis)"))


def _nonzero(x):
    x = np.array(x, float)
    zero = np.linalg.norm(np.atleast_2d(x), axis=-1) == 0
    if np.any(zero):
        x = np.atleast_2d(x); x[zero, 0] = 1e-9
    return x


# ---- kernels ----
def fidelity_gram(Sa, Sb):
    return np.abs(np.conj(Sa) @ Sb.T) ** 2


def pauli_features(S, n):
    """1-RDM expectations (<X_k>, <Y_k>, <Z_k>) for k = 0..n-1 from statevectors (N, 2^n)."""
    psi = S.reshape((len(S),) + (2,) * n)
    out = []
    for k in range(n):
        a = np.moveaxis(psi, k + 1, 1).reshape(len(S), 2, -1)
        rho = np.einsum("nam,nbm->nab", a, a.conj())
        out += [2 * rho[:, 0, 1].real, -2 * rho[:, 0, 1].imag, (rho[:, 0, 0] - rho[:, 1, 1]).real]
    return np.stack(out, axis=1)


def gamma0(phi_train):
    return 1.0 / (phi_train.var() * phi_train.shape[1])


def projected_gram(Pa, Pb, gamma):
    d2 = (Pa ** 2).sum(1)[:, None] + (Pb ** 2).sum(1)[None, :] - 2 * Pa @ Pb.T
    return np.exp(-gamma * np.maximum(d2, 0.0))


def shots_fidelity(K, shots, rng, symmetric=True):
    Kn = rng.binomial(shots, np.clip(K, 0, 1)) / shots
    if symmetric:
        Kn = np.triu(Kn, 1); Kn = Kn + Kn.T; np.fill_diagonal(Kn, 1.0)
    return Kn


def shots_pauli(phi, shots, rng):
    return 2 * rng.binomial(shots, np.clip((1 + phi) / 2, 0, 1)) / shots - 1


def depolarize(K, v, n):
    return v ** 2 * K + (1 - v ** 2) / 2 ** n


def min_eig(K):
    return float(np.linalg.eigvalsh((K + K.T) / 2).min())


def clip_psd(K):
    w, V = np.linalg.eigh((K + K.T) / 2)
    return (V * np.maximum(w, 0)) @ V.T


# ---- estimator ----
class QuantumKernelSearch(BaseEstimator, ClassifierMixin):
    """Fidelity or projected quantum-kernel SVM with inner-CV search over (scale, C).

    States for each scale are computed once on the outer-training rows; the inner CV slices
    that Gram (sklearn handles precomputed kernels). Test rows are compared only with the cached
    training states (and, for projected, the training gamma). param_grid / best_params_ follow
    sklearn names so the harness can log edge hits.
    """

    def __init__(self, encoding="heisenberg", kernel="projected", scale_grid=(0.2, 0.5, 1, 2, 4),
                 C_grid=(0.1, 1, 10, 100, 1000), reps=2, entanglement="linear", pair_mode="full",
                 inner_seed=5151, shots=None, shot_seed=0, W=None, rot_seed=None):
        self.encoding, self.kernel, self.scale_grid, self.C_grid = encoding, kernel, scale_grid, C_grid
        self.rot_seed = rot_seed
        self.reps, self.entanglement, self.pair_mode = reps, entanglement, pair_mode
        self.inner_seed, self.shots, self.shot_seed, self.W = inner_seed, shots, shot_seed, W

    def _fmap(self, d):
        return FeatureMap(self.encoding, d, reps=self.reps, entanglement=self.entanglement,
                          pair_mode=self.pair_mode, trainable=self.W is not None, rot_seed=self.rot_seed)

    def _rng(self, Z, s, tag):
        """Shot-noise seed that differs per fold (training-data fingerprint), scale and role."""
        import zlib
        return np.random.default_rng([int(self.shot_seed), zlib.crc32(np.ascontiguousarray(Z).tobytes()), int(round(s * 1e6)), tag])

    def _features(self, S, Z, s, tag):
        """Exact or shot-noisy per-sample quantities: statevectors (fidelity) or Pauli features (projected)."""
        if self.kernel == "fidelity":
            return S
        P = pauli_features(S, self.fmap_.n)
        return shots_pauli(P, self.shots, self._rng(Z, s, tag)) if self.shots else P

    def _gram(self, Fa, Fb, gamma, rng=None, symmetric=False):
        if self.kernel == "fidelity":
            K = fidelity_gram(Fa, Fb)
            return shots_fidelity(K, self.shots, rng, symmetric=symmetric) if self.shots else K
        return projected_gram(Fa, Fb, gamma)

    def _fit_ready(self, K):
        return clip_psd(K) if (self.kernel == "fidelity" and self.shots) else K

    def fit(self, Z, y):
        """Inner CV is done by hand so that everything fitted (projected gamma, PSD clipping of noisy
        fidelity Grams) uses inner-training rows only; statevectors are per-row and are reused."""
        from sklearn.metrics import roc_auc_score
        Z, y = np.asarray(Z, float), np.asarray(y)
        self.fmap_ = self._fmap(Z.shape[1])
        self.param_grid = {"scale": list(self.scale_grid), "C": list(self.C_grid)}
        splits = list(StratifiedKFold(5, shuffle=True, random_state=self.inner_seed).split(Z, y))
        best, self.inner_scores_ = None, {}
        for s in self.scale_grid:
            S = self.fmap_.states(Z, s, self.W)
            F = self._features(S, Z, s, 0)
            Kfull = self._gram(F, F, None, self._rng(Z, s, 1), symmetric=True) if self.kernel == "fidelity" else None
            scores = {C: [] for C in self.C_grid}
            for itr, iva in splits:
                if self.kernel == "fidelity":
                    Ktr, Kva = self._fit_ready(Kfull[np.ix_(itr, itr)]), Kfull[np.ix_(iva, itr)]
                else:
                    g = gamma0(F[itr])
                    Ktr, Kva = projected_gram(F[itr], F[itr], g), projected_gram(F[iva], F[itr], g)
                for C in self.C_grid:
                    m = SVC(kernel="precomputed", C=C).fit(Ktr, y[itr])
                    scores[C].append(roc_auc_score(y[iva], m.decision_function(Kva)))
            for C in self.C_grid:
                sc = float(np.mean(scores[C])); self.inner_scores_[(s, float(C))] = sc
                if best is None or sc > best[0]:
                    best = (sc, s, C, S, F, Kfull)
        _, self.scale_, self.C_, self.S_train_, self.F_train_, Kfull = best
        self.gamma_ = None if self.kernel == "fidelity" else gamma0(self.F_train_)
        self.P_train_ = None if self.kernel == "fidelity" else self.F_train_
        self.K_train_raw_ = Kfull if self.kernel == "fidelity" else projected_gram(self.F_train_, self.F_train_, self.gamma_)
        self.K_train_ = self._fit_ready(self.K_train_raw_)
        self.min_eig_train_ = min_eig(self.K_train_raw_)
        self.best_params_ = {"scale": self.scale_, "C": self.C_}
        self.svc_ = SVC(kernel="precomputed", C=self.C_).fit(self.K_train_, y)
        self.classes_ = self.svc_.classes_
        self.n_params = int(np.sum(self.svc_.n_support_))
        off = self.K_train_raw_[~np.eye(len(self.K_train_raw_), dtype=bool)]
        self.offdiag_mean_, self.offdiag_var_ = float(off.mean()), float(off.var())
        self._Ztrain_fp = Z
        return self

    def test_gram(self, Z):
        Z = np.asarray(Z, float)
        S = self.fmap_.states(Z, self.scale_, self.W)
        F = self._features(S, Z, self.scale_, 2)
        return self._gram(F, self.F_train_, self.gamma_, self._rng(Z, self.scale_, 3), symmetric=False)

    def decision_function(self, Z):
        return self.svc_.decision_function(self.test_gram(Z))

    def predict(self, Z):
        return self.svc_.predict(self.test_gram(Z))


# ---- model registry (EXPERIMENT_PLAN.md §0 grids) ----
C_GRID = (0.1, 1, 10, 100, 1000)
T_GRID = (0.1, 0.2, 0.5, 1, 2)   # shifted one step past the 0.2 edge at Step 7 (edge rule: 8/15 folds selected 0.2); was (0.2, 0.5, 1, 2, 4)
S_ZZ = (0.003, 0.01, 0.03, 0.1, 0.3)
S_ANGLE = (0.3, 0.6, 1, 1.5, 2)
S_ANGLE2 = (0.15, 0.3, 0.6, 1, 1.5)   # Step 8 edge rule: s = 0.3 (bottom) in 10/15 folds for angle-fid and prod-proj
SPECS = {
    # C grid shifted one step up at Step 7 (edge rule: C = 1000 selected in 9/15 folds on the second grid); t cap of one shift reached
    "heis-proj": dict(encoding="heisenberg", kernel="projected", scale_grid=T_GRID, C_grid=(1, 10, 100, 1000, 10000)),
    "heis-fid": dict(encoding="heisenberg", kernel="fidelity", scale_grid=T_GRID),
    "zz-fid": dict(encoding="zz", kernel="fidelity", scale_grid=S_ZZ),
    "zz-proj": dict(encoding="zz", kernel="projected", scale_grid=S_ZZ),
    "zz-ring": dict(encoding="zz", kernel="fidelity", scale_grid=S_ZZ, entanglement="ring", C_grid=(1, 10, 100, 1000, 10000)),   # Step 8 edge rule: C = 1000 in 8/15
    "z-only": dict(encoding="zz", kernel="fidelity", scale_grid=S_ZZ, entanglement="none"),
    "zz-noquad": dict(encoding="zz", kernel="fidelity", scale_grid=S_ZZ, pair_mode="noquad"),
    "zz-fixedpair": dict(encoding="zz", kernel="fidelity", scale_grid=S_ZZ, pair_mode="fixed"),
    "angle-fid": dict(encoding="angle", kernel="fidelity", scale_grid=S_ANGLE2),
    "prod-proj": dict(encoding="angle", kernel="projected", scale_grid=S_ANGLE2),
    "zz-fid-s1": dict(encoding="zz", kernel="fidelity", scale_grid=(1.0,)),
    "angle-fid-s1": dict(encoding="angle", kernel="fidelity", scale_grid=(1.0,)),
    "amplitude-fid": dict(encoding="amplitude", kernel="fidelity", scale_grid=(1.0,),
                          C_grid=tuple(np.logspace(-2, 4, 25))),
}


def heisenberg_jacobian(n, rot_seed=None, h=1e-4):
    """A = d(phi)/d(u) at u = 0 for the Heisenberg map, where phi = the 3n single-qubit Pauli features and
    u = t * x (every data gate angle is (t/L) x_j, so phi depends on t and x only through t * x).
    Central differences, step h. For small t: phi(x) ~ phi(0) + t A x."""
    fm = FeatureMap("heisenberg", n, rot_seed=rot_seed)
    E = np.vstack([h * np.eye(n), -h * np.eye(n)])
    P = pauli_features(fm.states(E, 1.0), n)
    return ((P[:n] - P[n:]) / (2 * h)).T          # (3n, n)


class HeisLinearControl(BaseEstimator, ClassifierMixin):
    """Classical control for the small-t limit of heis-proj (Step 7 outside review, Q3):
    features A x with A = heisenberg_jacobian, then the same projected-kernel step exp(-gamma0 ||A(x - x')||^2)
    with gamma0 from the (inner-)training rows, and the same C grid and inner CV as heis-proj.
    No quantum simulation at fit or predict time: A is a fixed 30 x 10 matrix."""

    def __init__(self, C_grid=(1, 10, 100, 1000, 10000), rot_seed=None, inner_seed=5151, t_match=None):
        """t_match: if set, gamma is fixed to gamma0(Pauli features at t_match) * t_match^2 from the
        (inner-)training rows, the small-t effective bandwidth of heis-proj at that t (Step 8 follow-up)."""
        self.C_grid, self.rot_seed, self.inner_seed, self.t_match = C_grid, rot_seed, inner_seed, t_match

    def _gamma(self, F, Z):
        if self.t_match is None:
            return gamma0(F)
        fm = FeatureMap("heisenberg", Z.shape[1], rot_seed=self.rot_seed)
        return gamma0(pauli_features(fm.states(Z, self.t_match), Z.shape[1])) * self.t_match ** 2

    def fit(self, Z, y):
        from sklearn.metrics import roc_auc_score
        Z, y = np.asarray(Z, float), np.asarray(y)
        self.A_ = heisenberg_jacobian(Z.shape[1], self.rot_seed)
        F = Z @ self.A_.T
        self.param_grid = {"C": list(self.C_grid)}
        splits = list(StratifiedKFold(5, shuffle=True, random_state=self.inner_seed).split(Z, y))
        sc = {C: [] for C in self.C_grid}
        for itr, iva in splits:
            g = self._gamma(F[itr], Z[itr]); Ktr, Kva = projected_gram(F[itr], F[itr], g), projected_gram(F[iva], F[itr], g)
            for C in self.C_grid:
                sc[C].append(roc_auc_score(y[iva], SVC(kernel="precomputed", C=C).fit(Ktr, y[itr]).decision_function(Kva)))
        self.C_ = max(self.C_grid, key=lambda C: np.mean(sc[C]))
        self.best_params_ = {"C": self.C_}
        self.F_train_, self.gamma_ = F, self._gamma(F, Z)
        self.K_train_ = projected_gram(F, F, self.gamma_)
        self.svc_ = SVC(kernel="precomputed", C=self.C_).fit(self.K_train_, y)
        self.classes_ = self.svc_.classes_
        self.n_params = int(np.sum(self.svc_.n_support_))
        return self

    def decision_function(self, Z):
        return self.svc_.decision_function(projected_gram(np.asarray(Z, float) @ self.A_.T, self.F_train_, self.gamma_))

    def predict(self, Z):
        return (self.decision_function(Z) > 0).astype(int)


def factory(name, **over):
    kw = dict(SPECS[name]); kw.update(over)
    return lambda: QuantumKernelSearch(**kw)


def fisher_metric(fm, x, s, h=1e-4):
    """Quantum Fisher (Fubini-Study) metric F_ij = 4 Re(<d_i psi|d_j psi> - <d_i psi|psi><psi|d_j psi>) of the
    encoding at input x and scale s, by central differences of the statevector. Fidelity ~ exp(-1/4 D^T F D)."""
    d = len(x)
    E = np.vstack([x, x + h * np.eye(d), x - h * np.eye(d)])
    S = fm.states(E, s)
    psi, dpsi = S[0], (S[1:d + 1] - S[d + 1:]) / (2 * h)
    G = np.conj(dpsi) @ dpsi.T
    b = np.conj(dpsi) @ psi
    return 4 * np.real(G - np.outer(b, np.conj(b)))


class FisherRBFControl(BaseEstimator, ClassifierMixin):
    """Classical control for a fidelity kernel (Step 8 outside review, Q1): SVM on exp(-1/4 D^T F(s) D), with F the
    quantum Fisher metric of the encoding at the training-row mean; same (scale, C) grid and inner CV as the quantum arm.
    Quantum simulation is used only to compute the 10 x 10 matrix F per scale."""

    def __init__(self, encoding="zz", scale_grid=(0.003, 0.01, 0.03, 0.1, 0.3), C_grid=(0.1, 1, 10, 100, 1000),
                 reps=2, entanglement="linear", pair_mode="full", inner_seed=5151):
        self.encoding, self.scale_grid, self.C_grid = encoding, scale_grid, C_grid
        self.reps, self.entanglement, self.pair_mode, self.inner_seed = reps, entanglement, pair_mode, inner_seed

    def _L(self, Z, s):
        fm = FeatureMap(self.encoding, Z.shape[1], reps=self.reps, entanglement=self.entanglement, pair_mode=self.pair_mode)
        F = fisher_metric(fm, Z.mean(0), s)
        w, V = np.linalg.eigh((F + F.T) / 2)
        return (V * np.sqrt(np.maximum(w, 0))).T            # F = L^T L

    def fit(self, Z, y):
        from sklearn.metrics import roc_auc_score
        Z, y = np.asarray(Z, float), np.asarray(y)
        self.param_grid = {"scale": list(self.scale_grid), "C": list(self.C_grid)}
        splits = list(StratifiedKFold(5, shuffle=True, random_state=self.inner_seed).split(Z, y))
        best = None
        for s in self.scale_grid:
            P = Z @ self._L(Z, s).T
            K = projected_gram(P, P, 0.25)
            for C in self.C_grid:
                sc = np.mean([roc_auc_score(y[iva], SVC(kernel="precomputed", C=C).fit(K[np.ix_(itr, itr)], y[itr]).decision_function(K[np.ix_(iva, itr)]))
                              for itr, iva in splits])
                if best is None or sc > best[0]:
                    best = (sc, s, C)
        _, self.scale_, self.C_ = best
        self.best_params_ = {"scale": self.scale_, "C": self.C_}
        self.L_ = self._L(Z, self.scale_)
        self.P_train_ = Z @ self.L_.T
        self.K_train_ = projected_gram(self.P_train_, self.P_train_, 0.25)
        self.svc_ = SVC(kernel="precomputed", C=self.C_).fit(self.K_train_, y)
        self.classes_ = self.svc_.classes_; self.n_params = int(np.sum(self.svc_.n_support_))
        return self

    def decision_function(self, Z):
        return self.svc_.decision_function(projected_gram(np.asarray(Z, float) @ self.L_.T, self.P_train_, 0.25))

    def predict(self, Z):
        return (self.decision_function(Z) > 0).astype(int)
