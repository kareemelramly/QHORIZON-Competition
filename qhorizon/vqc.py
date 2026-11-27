"""Variational quantum classifier (Step 5; fixed settings per EXPERIMENT_PLAN.md).

Encoding RY(x_i) per qubit (features in [0, pi]); L layers of [Rot(W[l, i]) on every qubit, then
CNOTs per entanglement {none, linear, ring}]; readout f(x) = sum_i w_i <Z_i> + b (all qubits, so no
feature is ignored when entanglement is "none"; Step 0 fix). Loss: binary cross-entropy on sigmoid(f).
Adam (lr 0.01), 5 epochs, batch 32, class-balanced batches reshuffled every epoch (the MAGIC file is
class-sorted), trained on a random stratified subsample of n_sub training rows.
lightning.qubit with adjoint differentiation (PennyLane docs: https://docs.pennylane.ai/projects/lightning).
Hybrid loop pattern: starter notebook 07 (variational circuits). Initialisation: Rot angles ~ N(0, 0.1),
readout w ~ N(0, 0.1), bias = log-odds of the training class prior (starts at the prior, avoiding the
divergence seen in Step 1, which came from class-sorted batches).
"""
import time

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp
from sklearn.base import BaseEstimator, ClassifierMixin

from .data import stratified_batches

MAX_QUBITS = 10


class VQC(BaseEstimator, ClassifierMixin):
    def __init__(self, layers=2, entanglement="linear", lr=0.01, epochs=5, batch=32, n_sub=800, seed=0,
                 device="lightning.qubit"):
        self.layers, self.entanglement, self.lr, self.epochs = layers, entanglement, lr, epochs
        self.batch, self.n_sub, self.seed, self.device = batch, n_sub, seed, device

    def _build(self, n):
        if n > MAX_QUBITS:
            raise ValueError(f"{n} qubits exceeds the competition limit of {MAX_QUBITS}")
        self.n_ = n
        dev = qml.device(self.device, wires=n)
        pairs = [] if self.entanglement == "none" else [(i, i + 1) for i in range(n - 1)]
        if self.entanglement == "ring" and n > 2:
            pairs.append((n - 1, 0))

        @qml.qnode(dev, diff_method="adjoint" if self.device == "lightning.qubit" else "best")
        def circ(x, W):
            for i in range(n):
                qml.RY(x[i], wires=i)
            for l in range(self.layers):
                for i in range(n):
                    qml.Rot(W[l, i, 0], W[l, i, 1], W[l, i, 2], wires=i)
                for i, j in pairs:
                    qml.CNOT([i, j])
            return [qml.expval(qml.PauliZ(i)) for i in range(n)]
        self.circ_ = circ

    def _f(self, x, W, w, b):
        return pnp.dot(w, pnp.stack(self.circ_(x, W))) + b

    def fit(self, Z, y):
        Z, y = np.asarray(Z, float), np.asarray(y, int)
        rng = np.random.default_rng(self.seed)
        if self.n_sub and len(y) > self.n_sub:      # random stratified subsample (never the first rows)
            idx = np.concatenate([rng.choice(np.flatnonzero(y == k), round(self.n_sub * np.mean(y == k)), replace=False)
                                  for k in (0, 1)])
            Z, y = Z[idx], y[idx]
        self._build(Z.shape[1])
        W = pnp.array(rng.normal(0, 0.1, (self.layers, self.n_, 3)), requires_grad=True)
        w = pnp.array(rng.normal(0, 0.1, self.n_), requires_grad=True)
        p = y.mean()
        b = pnp.array(np.log(p / (1 - p)), requires_grad=True)
        opt = qml.AdamOptimizer(self.lr)
        yy = y.astype(float)

        def loss(W, w, b, xb, yb):
            tot = 0.0
            for x, t in zip(xb, yb):
                z = self._f(x, W, w, b)
                tot = tot + pnp.logaddexp(0.0, z) - t * z          # BCE with logits, numerically stable
            return tot / len(xb)

        self.loss_steps_, self.loss_epochs_, self.grad_norms_ = [], [], []
        t0 = time.perf_counter()
        for ep in range(self.epochs):
            ep_losses = []
            for bidx in stratified_batches(y, self.batch, rng):
                args = (W, w, b, Z[bidx], yy[bidx])
                g, l = opt.compute_grad(loss, args, {})
                self.grad_norms_.append(float(np.sqrt(sum(np.sum(np.asarray(gi) ** 2) for gi in g))))
                W, w, b = opt.apply_grad(g, args)[:3]
                ep_losses.append(float(l)); self.loss_steps_.append(float(l))
            self.loss_epochs_.append(float(np.mean(ep_losses)))
        self.fit_seconds_ = time.perf_counter() - t0
        self.W_, self.w_, self.b_ = np.asarray(W), np.asarray(w), float(b)
        self.classes_ = np.array([0, 1])
        self.n_params = int(self.W_.size + self.w_.size + 1)
        return self

    def decision_function(self, Z):
        return np.array([float(self._f(x, self.W_, self.w_, self.b_)) for x in np.asarray(Z, float)])

    def predict(self, Z):
        return (self.decision_function(Z) > 0).astype(int)
