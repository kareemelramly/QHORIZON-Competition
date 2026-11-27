"""Gate C: FINDINGS.md is a fresh render of report/FINDINGS.tmpl.md from results/findings_numbers.csv, every source
file exists, frozen results match the manifest, and headline values recompute from the fold CSVs."""
import os, subprocess, sys
import numpy as np, pandas as pd
from qhorizon import stats
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = pd.read_csv(os.path.join(ROOT, "results", "findings_numbers.csv")).set_index("key")

def test_findings_is_fresh_render():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "render_findings.py"), "--check"])
    assert r.returncode == 0, "FINDINGS.md differs from a render of the template: run scripts/render_findings.py"

def test_sources_exist_and_comparators_named():
    for key, r in N.iterrows():
        for f in str(r.source).replace(" + ", ",").replace("both spectral files", "e4_spectral_truncation.csv").split(","):
            assert os.path.exists(os.path.join(ROOT, "results", f.strip())), (key, f)
        assert isinstance(r.comparator, str) and r.comparator, key

def test_manifest():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "make_manifest.py"), "--check"])
    assert r.returncode == 0

def _d(fa, ma, fb, mb):
    A = pd.read_csv(os.path.join(ROOT, "results", fa)).query("model == @ma").set_index(["seed", "fold"]).sort_index()
    B = pd.read_csv(os.path.join(ROOT, "results", fb)).query("model == @mb").set_index(["seed", "fold"]).sort_index()
    return stats.nb_ci((A.roc_auc - B.roc_auc.loc[A.index]).values, 800, 200)

def test_headline_recomputes():
    c = _d("e1_folds.csv", "heis-proj", "e1_folds.csv", "rbf")
    assert np.isclose(c["mean"], N.loc["e1.d.heisproj_vs_rbf", "value"]) and np.isclose(c["ci_low"], N.loc["e1.d.heisproj_vs_rbf", "lo"])
    c = _d("e2t_folds.csv", "zz-fisher-rbf (classical)", "e2_folds.csv", "zz-fid")
    assert np.isclose(c["mean"], N.loc["ctl.d.fisher_vs_zzfid", "value"])
    assert c["ci_low"] < 0 < c["ci_high"]
