"""The judges' notebook: names the qhorizon kernel, runs end to end on cached results (RECOMPUTE off), and every cell executes."""
import json, os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(ROOT, "notebooks", "main.ipynb")

def test_kernel_metadata():
    nb = json.load(open(NB, encoding="utf8"))
    assert nb["metadata"]["kernelspec"]["name"] == "qhorizon"

def test_tier_switch_present():
    src = "".join("".join(c["source"]) for c in json.load(open(NB, encoding="utf8"))["cells"] if c["cell_type"] == "code")
    for tier in ("off", "headline", "all"): assert f'"{tier}"' in src
    assert "MANIFEST.sha256" in src

def test_executes_off_tier(tmp_path):
    nbconvert = pytest.importorskip("nbconvert")
    env = dict(os.environ, QH_RECOMPUTE="off")
    r = subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                        "--ExecutePreprocessor.kernel_name=qhorizon", "--output", str(tmp_path / "out.ipynb"), NB],
                       capture_output=True, text=True, env=env, cwd=ROOT, timeout=600)
    assert r.returncode == 0, r.stderr[-1500:]
