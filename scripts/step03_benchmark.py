"""Step 3 micro-benchmarks on the DEVELOPMENT set (timing and correctness only; no model selection).

    python scripts/step03_benchmark.py
Output: results/step03_benchmark.json
Measures: experiment-pool size after de-duplication; one nested outer fold (N = 1000, 25 configurations)
per model family; statevector vs compute-uncompute agreement on a 5x5 block (ZZ, Heisenberg); one VQC
epoch (10 qubits, lightning.qubit, adjoint); one kernel-alignment gradient step on 150 rows; circuit cost
(qubits, depth, gates, two-qubit gates) from qml.specs.
"""
import json, os, sys, time
import numpy as np, pandas as pd, pennylane as qml
from pennylane import numpy as pnp
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import step01_phaseB as B
import step02_devselect as D

out = {}
X, y = B.load("magic"); Xf = X.to_numpy(float)
scr = pd.read_csv(os.path.join(B.RES, "step01_phaseB_subsample_magic.csv")).row_index.to_numpy()

# 1. experiment pool size
full = X.assign(target=y)
key = full.round(10).astype(str).agg("|".join, axis=1)
pool = np.setdiff1d(np.arange(len(y)), scr)
pool = pool[~key.iloc[pool].isin(set(key.iloc[scr])).to_numpy()]
pool = pool[~key.iloc[pool].duplicated().to_numpy()]
out["pool_rows_after_dedup"] = int(len(pool)); out["pool_positive_rate"] = round(float(y[pool].mean()), 4)

# 2. one nested outer fold per model family on dev rows
Xd, yd = Xf[scr], y[scr]
tr, te = next(StratifiedKFold(5, shuffle=True, random_state=777).split(Xd, yd))
p = B.pre().fit(Xd[tr]); Ztr, Zte = np.clip(p.transform(Xd[tr]), 0, np.pi), np.clip(p.transform(Xd[te]), 0, np.pi)
inner = StratifiedKFold(5, shuffle=True, random_state=5151)
fold_t = {}
for name, est, grid in [("rbf", SVC(), {"gamma": B.G_GRID, "C": B.C_GRID}),
                        ("logreg", LogisticRegression(max_iter=5000), {"C": B.LR_GRID}),
                        ("knn", KNeighborsClassifier(), {"n_neighbors": B.K_GRID})]:
    t0 = time.perf_counter(); GridSearchCV(est, grid, scoring="roc_auc", cv=inner).fit(Ztr, yd[tr]); fold_t[name] = time.perf_counter() - t0
for name in ["heis-proj", "heis-fid", "zz-fid", "zz-proj", "angle-fid"]:
    fmap, grid, kind = D.CANDS[name]
    t0 = time.perf_counter()
    for s in grid:
        Str = D.states(fmap, Ztr, s); Ktr, _ = D.grams(kind, Str, Str[:1])
        GridSearchCV(SVC(kernel="precomputed"), {"C": B.C_GRID}, scoring="roc_auc", cv=inner).fit(Ktr, yd[tr])
    D.grams(kind, Str, D.states(fmap, Zte, s))
    fold_t[name] = time.perf_counter() - t0
out["nested_outer_fold_seconds_N1000"] = {k: round(v, 2) for k, v in fold_t.items()}

# 3. route agreement 5x5 (fidelity)
def cu_block(fmap, Xb, s):
    @qml.qnode(D.DEV)
    def cu(a, b):
        fmap(a, s); qml.adjoint(fmap)(b, s); return qml.probs(wires=D.WIRES)
    S = D.states(fmap, Xb, s); K = D.fid(S, S)
    return float(max(abs(K[i, j] - float(cu(Xb[i], Xb[j])[0])) for i in range(5) for j in range(5)))
out["route_max_abs_diff_5x5"] = {"zz": cu_block(D.zz, Ztr[:5], 0.03), "heis": cu_block(D.heis, Ztr[:5], 1.0)}

# 4. VQC epoch (10 qubits)
out["vqc_epoch"] = B.vqc_epoch_timing()

# 5. one kernel-alignment gradient step, trainable ZZ (Rot layer per rep), 150 rows, default.qubit backprop
dev = qml.device("default.qubit", wires=D.N)
def tzz(x, W, s=0.03):
    for r in range(2):
        for w in D.WIRES:
            qml.Hadamard(w); qml.PhaseShift(2 * s * x[..., w], wires=w); qml.Rot(*W[r, w], wires=w)
        for i in range(D.N - 1):
            qml.CNOT([i, i + 1]); qml.PhaseShift(2 * (np.pi - s * x[..., i]) * (np.pi - s * x[..., i + 1]), wires=i + 1); qml.CNOT([i, i + 1])
@qml.qnode(dev, diff_method="backprop")
def st(x, W):
    tzz(x, W); return qml.state()
Xa, ya = Ztr[:150], np.where(yd[tr][:150] == 1, 1.0, -1.0)
W = pnp.zeros((2, D.N, 3), requires_grad=True)
def neg_ta(W):
    S = st(Xa, W); K = pnp.abs(S @ pnp.conj(S).T) ** 2
    Y = pnp.outer(ya, ya)
    return -pnp.sum(K * Y) / (pnp.sqrt(pnp.sum(K * K)) * len(ya))
opt = qml.AdamOptimizer(0.05)
t0 = time.perf_counter(); W, c0 = opt.step_and_cost(neg_ta, W); out["alignment_step_seconds_150rows"] = round(time.perf_counter() - t0, 2)
out["alignment_initial"] = round(float(-c0), 4)

# 6. circuit cost
def cost_fid(fmap, s):
    @qml.qnode(D.DEV)
    def cu(a, b):
        fmap(a, s); qml.adjoint(fmap)(b, s); return qml.probs(wires=D.WIRES)
    r = qml.specs(cu)(Ztr[0], Ztr[1])["resources"]
    return dict(qubits=D.N, gates=r.num_gates, two_qubit=dict(r.gate_sizes).get(2), depth=r.depth)
def cost_single(fmap, s):
    @qml.qnode(D.DEV)
    def c(a):
        fmap(a, s); return qml.state()
    r = qml.specs(c)(Ztr[0])["resources"]
    return dict(qubits=D.N, gates=r.num_gates, two_qubit=dict(r.gate_sizes).get(2), depth=r.depth)
out["circuit_cost"] = {"zz_fidelity_compute_uncompute": cost_fid(D.zz, 0.03), "heis_fidelity_compute_uncompute": cost_fid(D.heis, 1.0),
                       "angle_fidelity_compute_uncompute": cost_fid(D.angle, 1.0),
                       "heis_projected_single_circuit": cost_single(D.heis, 1.0), "zz_projected_single_circuit": cost_single(D.zz, 0.03)}
json.dump(out, open(os.path.join(B.RES, "step03_benchmark.json"), "w"), indent=2)
print(json.dumps(out, indent=1))
