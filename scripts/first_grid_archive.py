"""Helper for the --first-grids mode of e1_run.py, e2_run.py and e3_run.py.

The edge rule (pre-registered) moves a grid one step when a boundary value is picked in most folds. The first-grid
fits that triggered each shift are kept as archive files (results/<tag>_folds.csv, <tag>_scores.csv). run_experiment
writes them under the experiment name <tag>; this helper restores the original experiment label and drops the env file.
"""
import os
import pandas as pd

RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def archive(tag, exp):
    fp = os.path.join(RES, f"{tag}_folds.csv")
    d = pd.read_csv(fp); d["exp"] = exp; d.to_csv(fp, index=False)
    env = os.path.join(RES, f"{tag}_env.json")
    if os.path.exists(env):
        os.remove(env)
