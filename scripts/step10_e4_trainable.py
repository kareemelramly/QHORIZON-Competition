"""Step 10, E4 part 1: alignment-trained ZZ kernel, 5 folds of seed 2026, vs fixed zz-fid (E2 rows) on the same folds.
    python scripts/step10_e4_trainable.py [--recompute]"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from qhorizon import data, evaluate
from qhorizon.trainable import AlignmentTrainedZZ
recompute = "--recompute" in sys.argv
X, y = data.load_experiment()

def extra(m, Ztr, Zte):
    r = dict(align_before=m.alignment_before_, align_after=m.alignment_after_, align_trace=json.dumps([round(a, 5) for a in m.alignment_trace_]))
    r.update({k: float(v) for k, v in m.diag_.items()})
    return r

t0 = time.perf_counter()
df = evaluate.run_experiment("e4t", "zz-trained (alignment)", lambda: AlignmentTrainedZZ(), X, y, seeds=(2026,), recompute=recompute, extra=extra)
print(f"AUC {df.roc_auc.mean():.4f} | align {df.align_before.mean():.4f} -> {df.align_after.mean():.4f} | full-train KTA {df.kta_full_before.mean():.4f} -> {df.kta_full_after.mean():.4f} | {time.perf_counter()-t0:.0f}s", flush=True)
print("DONE", flush=True)
