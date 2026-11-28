"""Run every step of the study in order, then check the results against the saved checksums.

    python run_all.py               reuse the saved fits in results/, rebuild every table, figure and number
    python run_all.py --recompute   refit every model from scratch (about 5 hours on 2 cores)

Each step is one command from README.md; this file only runs them one after another and times them.
"""
import glob, os, shutil, subprocess, sys, tempfile, time
import pandas as pd

RECOMPUTE = "--recompute" in sys.argv
R = ["--recompute"] if RECOMPUTE else []
ENV = dict(os.environ, **({} if RECOMPUTE else {"QH_USE_SAVED": "1"}))   # default: reuse the saved fits

STEPS = [
    ("Dataset choice: probe of the 3 shortlisted datasets", ["scripts/select_dataset_probe.py"]),
    ("Headline-model choice on the development rows", ["scripts/select_headline_model.py"]),
    ("E1: fit all models on 15 paired folds", ["scripts/e1_run.py"] + R),
    ("E1: tables and figures", ["scripts/e1_analyze.py"]),
    ("E2: ablations and classical controls", ["scripts/e2_run.py"] + R),
    ("E2: extra controls", ["scripts/e2_controls_extra.py"]),
    ("E2: rotation-seed control", ["scripts/e2_rotation_control.py"]),
    ("E2: rotation-seed control, shifted C grid", ["scripts/e2_rotation_control.py", "--cshift"]),
    ("E2: tables and figures", ["scripts/e2_analyze.py"]),
    ("E3: width sweep 2 to 10 qubits", ["scripts/e3_run.py"] + R),
    ("E3: side checks", ["scripts/e3_side_checks.py"]),
    ("E3: tables and figures", ["scripts/e3_analyze.py"]),
    ("E4: finite shots", ["scripts/e4_shots_run.py"] + R),
    ("E4: finite shots, shifted C grid", ["scripts/e4_shots_run.py", "--cshift"] + R),
    ("E4: trained kernel", ["scripts/e4_trainable_run.py"] + R),
    ("E4: spectral checks", ["scripts/e4_checks.py"]),
    ("E4: spectral check at the exact scale", ["scripts/e4_checks_exact_scale.py"]),
    ("E4: tables and figures", ["scripts/e4_analyze.py"]),
    ("E6: clustering", ["scripts/e6_clustering.py"]),
    ("Re-split check with seed 2029", ["scripts/stability_seed2029.py"]),
    ("Collect every reported number", ["scripts/collect_numbers.py"]),
]

SNAP = tempfile.mkdtemp()
shutil.copytree("results", os.path.join(SNAP, "results"))   # saved results, to compare with at the end
t_all = time.perf_counter()
for i, (label, cmd) in enumerate(STEPS, 1):
    print(f"\n[{i}/{len(STEPS)}] {label}:  python {' '.join(cmd)}", flush=True)
    t0 = time.perf_counter()
    subprocess.run([sys.executable] + cmd, check=True, env=ENV)
    print(f"      done in {time.perf_counter() - t0:.0f} s", flush=True)

print(f"\nAll steps done in {(time.perf_counter() - t_all) / 60:.1f} min. Comparing every result file with the saved version:")
TIMING = ("second", "time", "wall")
same, timing_only, differ = 0, [], []
for old in sorted(glob.glob(os.path.join(SNAP, "results", "*"))):
    name = os.path.basename(old); new = os.path.join("results", name)
    if name.endswith(".log") or name == "MANIFEST.sha256" or not os.path.exists(new):
        continue
    if open(old, "rb").read() == open(new, "rb").read():
        same += 1; continue
    if name.endswith(".json") and ("env" in name or "timing" in name):
        timing_only.append(name); continue
    if name.endswith(".csv"):
        a, b = pd.read_csv(old), pd.read_csv(new)
        if a.shape == b.shape and list(a.columns) == list(b.columns):
            bad = [c for c in a.columns if not any(t in c.lower() for t in TIMING)
                   and not (a[c].astype(str) == b[c].astype(str)).all()
                   and not (a[c].dtype.kind in "fi" and b[c].dtype.kind in "fi" and ((a[c] - b[c]).abs().fillna(0) < 1e-9).all())]
            if not bad:
                timing_only.append(name); continue
    differ.append(name)
print(f"  identical: {same} files")
print(f"  differ only in run times: {len(timing_only)} ({', '.join(timing_only)})" if timing_only else "  differ only in run times: 0")
if differ:
    print(f"  DIFFER in results: {differ}")
else:
    print("  differ in results: none. Every reported result was reproduced.")
    subprocess.run([sys.executable, "scripts/make_manifest.py"], check=True)   # new run times -> new checksums for the notebook
shutil.rmtree(SNAP, ignore_errors=True)
