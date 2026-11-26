"""Step 0 compatibility check (PROJECT_BRIEF Section 10, Technical Requirements 3.1 and 5).

Run on the judging laptop:  python scripts/compat_check.py
Writes results/compat_check_<hostname>.json and prints a summary.

Kernel routes follow Section 10.2: statevector route Gram = |S S^dagger|^2 versus the
compute-uncompute route K = P(0...0) of U(x')^dagger U(x).
ZZ feature map written by hand (Havlicek et al. 2019, arXiv:1804.11326), using
Qiskit's convention phi_ij = (pi - x_i)(pi - x_j); not final, only a benchmark circuit.
"""
import json, os, platform, socket, subprocess, sys, time
from importlib.metadata import version

import numpy as np
import pennylane as qml

PKGS = ["pennylane", "pennylane_lightning", "numpy", "scipy", "scikit-learn",
        "pandas", "matplotlib", "pytest", "jupyter", "nbconvert"]
EXPECTED = {"pennylane": "0.45.1", "pennylane_lightning": "0.45.0", "numpy": "2.4.6",
            "scipy": "1.17.1", "scikit-learn": "1.9.1"}
N_QUBITS, REPS, N_SAMPLES = 4, 2, 200


def cpu_model():
    try:
        if sys.platform == "win32":
            out = subprocess.run(["powershell", "-NoProfile", "-Command",
                                  "(Get-CimInstance Win32_Processor).Name"],
                                 capture_output=True, text=True, timeout=20).stdout.strip()
            if out:
                return out
        elif sys.platform == "darwin":
            return subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"],
                                  capture_output=True, text=True).stdout.strip()
        else:
            for line in open("/proc/cpuinfo"):
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or "unknown"


def zz_map(x, wires):
    for _ in range(REPS):
        for w in wires:
            qml.Hadamard(w)
            qml.PhaseShift(2 * x[w], wires=w)
        for i in range(len(wires) - 1):  # linear entanglement
            qml.CNOT([i, i + 1])
            qml.PhaseShift(2 * (np.pi - x[i]) * (np.pi - x[i + 1]), wires=i + 1)
            qml.CNOT([i, i + 1])


def main():
    report = {"python": sys.version.split()[0], "platform": platform.platform(),
              "host": socket.gethostname(), "cpu": cpu_model(), "cores": os.cpu_count(),
              "versions": {}, "checks": {}}
    for p in PKGS:
        try:
            report["versions"][p] = version(p)
        except Exception as e:
            report["versions"][p] = f"MISSING ({e.__class__.__name__})"
    report["checks"]["versions_match_section10"] = all(
        report["versions"].get(k) == v for k, v in EXPECTED.items())
    report["checks"]["python_3_11"] = report["python"].startswith("3.11")

    wires = list(range(N_QUBITS))
    dq = qml.device("default.qubit", wires=N_QUBITS)
    dl = qml.device("lightning.qubit", wires=N_QUBITS)

    @qml.qnode(dq)
    def state(x):
        zz_map(x, wires)
        return qml.state()

    @qml.qnode(dq)
    def cu_prob(x1, x2):
        zz_map(x1, wires)
        qml.adjoint(zz_map)(x2, wires)
        return qml.probs(wires=wires)

    @qml.qnode(dl, diff_method="adjoint")
    def light_expval(x):
        zz_map(x, wires)
        return qml.expval(qml.PauliZ(0))

    report["checks"]["lightning_adjoint_runs"] = bool(np.isfinite(light_expval(np.array([0.1, 0.2, 0.3, 0.4]))))

    rng = np.random.default_rng(2026)
    X = rng.uniform(0, np.pi, size=(N_SAMPLES, N_QUBITS))
    t0 = time.perf_counter()
    S = np.array([state(x) for x in X])
    K = np.abs(S.conj() @ S.T) ** 2
    report["statevector_gram_200_s"] = round(time.perf_counter() - t0, 3)

    blk = 20
    t0 = time.perf_counter()
    K_cu = np.array([[cu_prob(X[i], X[j])[0] for j in range(blk)] for i in range(blk)])
    per_entry = (time.perf_counter() - t0) / blk ** 2
    report["compute_uncompute_per_entry_ms"] = round(per_entry * 1e3, 2)
    report["compute_uncompute_full_gram_est_s"] = round(per_entry * N_SAMPLES * (N_SAMPLES - 1) / 2, 1)
    diff = float(np.max(np.abs(K[:blk, :blk] - K_cu)))
    report["route_max_abs_diff_20x20"] = diff
    report["checks"]["routes_agree_1e-10"] = diff < 1e-10

    y = np.where(X[:, 0] > np.pi / 2, 1, -1)
    ta = qml.kernels.target_alignment(X[:30], y[:30], lambda a, b: cu_prob(a, b)[0])
    report["target_alignment_30"] = float(ta)
    report["checks"]["target_alignment_runs"] = bool(np.isfinite(ta))

    specs = qml.specs(cu_prob)(X[0], X[1])
    res = specs["resources"]
    gate_sizes = dict(getattr(res, "gate_sizes", {}))
    report["cu_circuit"] = {"num_wires": N_QUBITS,
                            "num_gates": getattr(res, "num_gates", None),
                            "two_qubit_gates": gate_sizes.get(2),
                            "depth": getattr(res, "depth", None)}
    report["checks"]["specs_runs"] = report["cu_circuit"]["num_gates"] is not None

    report["all_passed"] = all(report["checks"].values())
    os.makedirs("results", exist_ok=True)
    path = os.path.join("results", f"compat_check_{report['host']}.json")
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    print(f"\nWritten: {path}")
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
