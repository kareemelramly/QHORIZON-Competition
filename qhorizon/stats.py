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


def _sqrtm_psd(K):
    w, V = np.linalg.eigh((K + K.T) / 2)
    return (V * np.sqrt(np.maximum(w, 0))) @ V.T


def geometric_difference(K_Q, K_C, lambdas=None, g_tra_max=0.045):
    """Huang et al. 2021 (Nat. Commun. 12:2631; arXiv:2011.01938, App. L, eqs. L8-L9).
    Both Grams normalised to trace N. g_gen = sqrt(|| sqrt(KQ) sqrt(KC) (KC + lam I)^-2 sqrt(KC) sqrt(KQ) ||_inf),
    reported at the largest lam whose training-error term g_tra = lam * sqrt(|| sqrt(KQ) (KC + lam I)^-2 sqrt(KQ) ||_inf)
    stays below g_tra_max (0.045 in Huang et al.), i.e. the minimum g_gen under that condition.
    Small g relative to sqrt(N): the classical kernel can match the quantum one on any labels (no advantage possible)."""
    N = len(K_Q)
    KQ, KC = K_Q * N / np.trace(K_Q), K_C * N / np.trace(K_C)
    sQ, sC = _sqrtm_psd(KQ), _sqrtm_psd(KC)
    lambdas = np.logspace(-8, 1, 46) if lambdas is None else lambdas
    best = None
    for lam in lambdas:
        R = np.linalg.inv(KC + lam * np.eye(N)); R2 = R @ R
        g_tra = lam * np.sqrt(np.linalg.norm(sQ @ R2 @ sQ, 2))
        if g_tra < g_tra_max:
            g_gen = np.sqrt(np.linalg.norm(sQ @ sC @ R2 @ sC @ sQ, 2))
            best = dict(g_gen=float(g_gen), g_tra=float(g_tra), lam=float(lam), sqrt_N=float(np.sqrt(N)))
    return best
