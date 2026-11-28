"""Step 0 smoke tests: package imports and pinned framework versions."""
from importlib.metadata import version


def test_package_importable():
    import qhorizon
    assert qhorizon.MAX_QUBITS == 10


def test_framework_versions_pinned():
    assert version("pennylane") == "0.45.1"
    assert version("pennylane_lightning") == "0.45.0"


def test_no_qiskit_dependency():
    import importlib.util
    # Section 10.1: qiskit is not a dependency of this project.
    with open("requirements.txt") as f:
        assert "qiskit" not in "".join(l for l in f if not l.startswith("#"))
    assert importlib.util.find_spec("qhorizon") is not None
