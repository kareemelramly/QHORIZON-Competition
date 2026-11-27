"""Preprocessing (EXPERIMENT_PLAN.md §0), fitted on outer-training rows only.

median impute -> QuantileTransformer(uniform, 500 quantiles) -> MinMax to [0, pi] -> clip to [0, pi].
The quantile step was adopted on the development set (results/step03_skew_decision.json).
Note: starter notebook 09 fits a scaler on test data; never reuse its split or scaling code.
"""
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, MinMaxScaler, QuantileTransformer


def _clip(Z):
    return np.clip(Z, 0.0, np.pi)


def make_preprocessor(n_quantiles=500):
    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("quantile", QuantileTransformer(output_distribution="uniform", n_quantiles=n_quantiles, random_state=0)),
        ("minmax", MinMaxScaler(feature_range=(0.0, np.pi))),
        ("clip", FunctionTransformer(_clip)),
    ])
