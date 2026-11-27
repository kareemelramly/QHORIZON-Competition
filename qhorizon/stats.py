"""Paired statistics over outer folds.

Nadeau & Bengio (2003), Machine Learning 52:239-281: corrected resampled t, variance x (1/J + n_test/n_train).
TOST: Schuirmann (1987); here via the 90% corrected CI lying inside +/- margin.
"""
import numpy as np
from scipy import stats
from sklearn.metrics import roc_curve


def nb_ci(d, n_train, n_test, level=0.90):
    d = np.asarray(d, float); J = len(d)
    se = np.sqrt(np.var(d, ddof=1) * (1.0 / J + n_test / n_train))
    t = d.mean() / se if se > 0 else 0.0
    q = stats.t.ppf(0.5 + level / 2, J - 1)
    return dict(mean=float(d.mean()), se=float(se), t=float(t), p=float(2 * stats.t.sf(abs(t), J - 1)),
                ci_low=float(d.mean() - q * se), ci_high=float(d.mean() + q * se), J=J)


def tost(d, n_train, n_test, margin):
    c = nb_ci(d, n_train, n_test, level=0.90)
    return dict(margin=margin, equivalent=bool(c["ci_low"] > -margin and c["ci_high"] < margin),
                smallest_margin=float(max(abs(c["ci_low"]), abs(c["ci_high"]))))


def wilcoxon(d):
    d = np.asarray(d, float)
    if np.allclose(d, 0):
        return dict(statistic=float("nan"), p=1.0)
    r = stats.wilcoxon(d, zero_method="wilcox", alternative="two-sided")
    return dict(statistic=float(r.statistic), p=float(r.pvalue))


def tpr_at_fpr(y, score, fpr_target):
    """y: gamma = 1 positive; FPR = fraction of hadrons scored as gamma."""
    fpr, tpr, _ = roc_curve(y, score)
    return float(np.interp(fpr_target, fpr, tpr))
