"""Classical models with the 25-configuration budget (EXPERIMENT_PLAN.md §0).

Each factory returns an unfitted GridSearchCV (inner stratified 5-fold, seed 5151, ROC-AUC).
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, Normalizer
from sklearn.svm import SVC

INNER_SEED = 5151
C_GRID = [0.1, 1, 10, 100, 1000]
GAMMA_GRID = [0.003, 0.01, 0.03, 0.1, 0.3]   # Step 4 edge rule: 0.03 (old bottom edge) chosen in 15/15 folds
LR_GRID = list(np.logspace(-3, 3, 25))
K_GRID = list(range(1, 50, 2))
POLY_C_GRID = list(np.logspace(-2, 4, 25))


def inner_cv():
    return StratifiedKFold(5, shuffle=True, random_state=INNER_SEED)


def _gs(est, grid):
    return GridSearchCV(est, grid, scoring="roc_auc", cv=inner_cv())


def rbf():
    return _gs(SVC(kernel="rbf"), {"gamma": GAMMA_GRID, "C": C_GRID})


def logreg():
    return _gs(LogisticRegression(max_iter=5000), {"C": LR_GRID})


def knn():
    return _gs(KNeighborsClassifier(), {"n_neighbors": K_GRID})


def _nonzero(Z):
    Z = np.array(Z, float)
    Z[np.linalg.norm(Z, axis=1) == 0, 0] = 1e-9   # zero-vector rule, same as the amplitude encoding
    return Z


def classical_twin_amplitude():
    """SVC(poly, degree 2, coef0 0) on L2-normalised features = squared cosine kernel (TR-B3, TR-T8)."""
    pipe = Pipeline([("nz", FunctionTransformer(_nonzero)), ("l2", Normalizer()),
                     ("svc", SVC(kernel="poly", degree=2, coef0=0.0, gamma=1.0))])
    return _gs(pipe, {"svc__C": POLY_C_GRID})


MODELS = {"rbf": rbf, "logreg": logreg, "knn": knn}
