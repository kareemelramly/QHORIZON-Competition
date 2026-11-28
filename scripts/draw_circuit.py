"""Draw the 10-qubit Heisenberg-ring encoding circuit (figures/circuit_heisenberg_10q.png)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib; matplotlib.use("Agg")
import numpy as np, pennylane as qml
from qhorizon.quantum_kernels import FeatureMap

fm = FeatureMap("heisenberg", 10)
@qml.qnode(fm.dev)
def circuit(x):
    fm.apply(x, 1.0)
    return qml.probs(wires=fm.wires)
fig, ax = qml.draw_mpl(circuit, decimals=None, style="pennylane")(np.zeros(10))
fig.savefig(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures", "circuit_heisenberg_10q.png"), dpi=100, bbox_inches="tight")
print("figures/circuit_heisenberg_10q.png written")
