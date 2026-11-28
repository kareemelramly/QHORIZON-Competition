"""Run every step of the study in order, then check the results against the saved version.

    python run_all.py                  short run (about 20 min): reuse the saved model fits in results/,
                                       rebuild every table, figure and reported number from them
    python run_all.py --from-scratch   long run (about 6 h on 2 cores): set the saved results aside
                                       (results/ -> results_saved/), start from an empty results/ folder and
                                       recompute everything, including the dataset choice, the experiment sample,
                                       every model fit and the first grids that fired the edge rule.
                                       No step reads the saved results; they are only used at the very end to
                                       check that the new results match them.

Each step is one command from README.md; this file only runs them one after another and times them.
"""
import glob, json, os, shutil, subprocess, sys, tempfile, time
import numpy as np, pandas as pd

SCRATCH = "--from-scratch" in sys.argv or "--recompute" in sys.argv   # --recompute kept as an alias
R = ["--recompute"] if SCRATCH else []
ENV = dict(os.environ)
ENV.pop("QH_USE_SAVED", None)
if not SCRATCH:
    ENV["QH_USE_SAVED"] = "1"   # short run: reuse the saved fits
FG = ["--first-grids"]

STEPS = [
    ("Dataset choice: probe of the 3 shortlisted datasets", ["scripts/select_dataset_probe.py"]),
    ("Headline-model choice on the development rows", ["scripts/select_headline_model.py"]),
    ("E1: fit all models on 15 paired folds", ["scripts/e1_run.py"] + R),
    ("E1: first heis-proj grids (edge rule)", ["scripts/e1_run.py"] + FG + R),
    ("E1: tables and figures", ["scripts/e1_analyze.py"]),
    ("E1: post-hoc check, wider t and C grids", ["scripts/e1_grid_edge_check.py"] + R),
    ("E2: ablations and classical controls", ["scripts/e2_run.py"] + R),
    ("E2: first grids (edge rule)", ["scripts/e2_run.py"] + FG + R),
    ("E2: extra controls", ["scripts/e2_controls_extra.py"]),
    ("E2: rotation-seed control", ["scripts/e2_rotation_control.py"]),
    ("E2: rotation-seed control, shifted C grid", ["scripts/e2_rotation_control.py", "--cshift"]),
    ("E2: tables and figures", ["scripts/e2_analyze.py"]),
    ("E3: width sweep 2 to 10 qubits", ["scripts/e3_run.py"] + R),
    ("E3: first grids (edge rule)", ["scripts/e3_run.py"] + FG + R),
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
if SCRATCH:
    STEPS.insert(0, ("Circuit diagram", ["scripts/draw_circuit.py"]))
else:   # the first-grid archives are not refitted in the short run (nothing to rebuild from them)
    STEPS = [s for s in STEPS if "--first-grids" not in s[1]]

# ---------- set the saved results aside ----------
if SCRATCH:
    if os.path.exists("results_saved"):
        sys.exit("results_saved/ already exists (left by an earlier --from-scratch run). "
                 "Restore it to results/ or delete it, then run again.")
    os.rename("results", "results_saved")
    os.makedirs("results")
    REF = "results_saved"
    print("Saved results moved to results_saved/. Starting from an empty results/ folder.", flush=True)
else:
    SNAP = tempfile.mkdtemp()
    shutil.copytree("results", os.path.join(SNAP, "results"))
    REF = os.path.join(SNAP, "results")

t_all = time.perf_counter()
for i, (label, cmd) in enumerate(STEPS, 1):
    print(f"\n[{i}/{len(STEPS)}] {label}:  python {' '.join(cmd)}", flush=True)
    t0 = time.perf_counter()
    subprocess.run([sys.executable] + cmd, check=True, env=ENV)
    print(f"      done in {(time.perf_counter() - t0) / 60:.1f} min", flush=True)
print(f"\nAll steps done in {(time.perf_counter() - t_all) / 60:.1f} min.")

# ---------- compare with the saved results ----------
TOL = 1e-6   # largest allowed absolute difference in any reported value
TIMING = ("second", "time", "wall")
skip_col = lambda c: c == "config_key" or any(t in c.lower() for t in TIMING)   # config_key holds a hash of the code


def same_csv(old, new):
    a, b = pd.read_csv(old), pd.read_csv(new)
    a = a.loc[:, ~a.isna().all()] if len(a) else a   # drop columns that are empty in every row
    b = b.loc[:, ~b.isna().all()] if len(b) else b
    if a.shape != b.shape or set(a.columns) != set(b.columns):
        return False, f"shape {a.shape} vs {b.shape}"
    key = [c for c in ("model", "seed", "fold", "sample_pos") if c in a]
    if key:
        a, b = a.sort_values(key).reset_index(drop=True), b.sort_values(key).reset_index(drop=True)
    worst, bad = 0.0, []
    for c in a.columns:
        if skip_col(c):
            continue
        if a[c].dtype.kind in "fi" and b[c].dtype.kind in "fi":
            x, y = a[c].to_numpy(float), b[c].to_numpy(float)
            if (np.isnan(x) != np.isnan(y)).any():
                bad.append(c); continue
            d = float(np.nanmax(np.abs(x - y))) if (~np.isnan(x)).any() else 0.0
            if d > TOL:
                bad.append(c)
            worst = max(worst, d)
        elif not (a[c].astype(str) == b[c].astype(str)).all():
            bad.append(c)
    return not bad, (f"columns {bad}" if bad else f"max difference {worst:.1e}")


def same_json(x, y):
    if isinstance(x, dict) and isinstance(y, dict):
        keys = {k for k in set(x) | set(y) if not any(t in k.lower() for t in TIMING + ("env", "version", "platform"))}
        return all(k in x and k in y and same_json(x[k], y[k]) for k in keys)
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(same_json(a, b) for a, b in zip(x, y))
    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
        return bool((np.isnan(x) and np.isnan(y)) or abs(x - y) <= TOL)
    return x == y


print("Comparing every result file with the saved version:")
same, timing_only, close, differ, missing = 0, [], [], [], []
for old in sorted(glob.glob(os.path.join(REF, "*"))):
    name = os.path.basename(old); new = os.path.join("results", name)
    if name.endswith(".log") or name == "MANIFEST.sha256":
        continue
    if not os.path.exists(new):
        missing.append(name); continue
    if open(old, "rb").read() == open(new, "rb").read():
        same += 1; continue
    if name.endswith(".json") and ("env" in name or "timing" in name):
        timing_only.append(name); continue
    if name.endswith(".json"):
        (close if same_json(json.load(open(old)), json.load(open(new))) else differ).append(name); continue
    if name.endswith(".csv"):
        ok, why = same_csv(old, new)
        (close if ok else differ).append(f"{name} ({why})"); continue
    differ.append(name)

print(f"  identical: {same} files")
print(f"  differ only in run times or machine details: {len(timing_only)}" + (f" ({', '.join(timing_only)})" if timing_only else ""))
print(f"  same results, different row order, empty columns or run times (every value within {TOL:g}): {len(close)}")
for c in close:
    print(f"      {c}")
if missing:
    print(f"  MISSING (not produced by this run): {missing}")
if differ:
    print(f"  DIFFER in results: {differ}")
if not (differ or missing):
    print("  differ in results: none. Every reported result was reproduced.")
    subprocess.run([sys.executable, "scripts/make_manifest.py"], check=True)   # new run times -> new checksums for the notebook
    if SCRATCH:
        print("\nThe saved results are kept in results_saved/ for reference; delete that folder when you no longer need it.")
elif SCRATCH:
    print("\nThe new results are in results/ and the saved ones in results_saved/. To go back to the saved results:"
          "\n  delete results/ and rename results_saved/ to results/")
if not SCRATCH:
    shutil.rmtree(SNAP, ignore_errors=True)
