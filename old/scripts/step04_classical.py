"""Step 4: classical baselines on the experiment sample (15 outer folds), saved as E1 rows.
    python scripts/step04_classical.py [--recompute]
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from qhorizon import classical, data, evaluate

recompute = "--recompute" in sys.argv
X, y = data.load_experiment()
print(f"experiment sample: N={len(y)}, gamma rate {y.mean():.3f}")
for name, fac in classical.MODELS.items():
    t0 = time.perf_counter()
    df = evaluate.run_experiment("e1", name, fac, X, y, recompute=recompute)
    print(f"{name:7s} AUC {df.roc_auc.mean():.4f} ± {df.roc_auc.std():.4f} | bal_acc {df.bal_acc.mean():.3f} | "
          f"sens {df.sensitivity.mean():.3f} spec {df.specificity.mean():.3f} | pAUC(0-0.1) {df.pauc_fpr01.mean():.3f} | "
          f"{time.perf_counter()-t0:.0f}s")
    print("         selected:", df.best_params.value_counts().head(4).to_dict())
