"""Step 11 (Gate C): every number quoted in FINDINGS.md is computed here from results/ files and written to
results/findings_numbers.csv with its comparator and source (TR-E4; Step 10 review Q8.2). FINDINGS.md quotes keys
from that file; tests/test_findings_numbers.py checks every quoted value against it.
Also: seed-2029 stability rows (results/s11_folds.csv) scored against the flip criteria of PREDICTIONS.md Revision 8.
    python scripts/step11_findings_numbers.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from qhorizon import stats
R = "results/"; OUT = []
def F(name): return pd.read_csv(R + name)
def rows(df, m, seeds=None):
    d = df[df.model == m]
    if seeds is not None: d = d[d.seed.isin(seeds)]
    assert len(d), m
    return d.set_index(["seed", "fold"]).sort_index()
def put(key, value, comparator="", source="", selector="", lo=np.nan, hi=np.nan, n=np.nan):
    OUT.append(dict(key=key, value=float(value), lo=float(lo), hi=float(hi), n_folds=n, comparator=comparator, source=source, selector=selector))
def paired(key, A, B, comparator, source, selector):
    idx = A.index.intersection(B.index); a, b = A.loc[idx], B.loc[idx]
    assert (a.test_hash == b.test_hash).all(), key
    d = (a.roc_auc - b.roc_auc).values; c = stats.nb_ci(d, 800, 200)
    put(key, c["mean"], comparator, source, selector, c["ci_low"], c["ci_high"], len(d)); return c["mean"], c["ci_low"], c["ci_high"]
def auc(key, A, source, selector):
    put(key, A.roc_auc.mean(), "absolute ROC-AUC (mean over folds)", source, selector, n=len(A)); put(key + ".sd", A.roc_auc.std(), "sd over folds", source, selector, n=len(A))

E1, E2, E2T, E2G, E3, E4, E4T = F("e1_folds.csv"), F("e2_folds.csv"), F("e2t_folds.csv"), F("e2g_folds.csv"), F("e3_folds.csv"), F("e4_folds.csv"), F("e4t_folds.csv")
G1 = F("e1_heis_proj_grid1_folds.csv")
# ---- E1
for m in ("rbf", "heis-proj", "logreg", "knn", "vqc"): auc(f"e1.auc.{m}", rows(E1, m), "e1_folds.csv", f"model=={m}")
RBF, HP, ZZ = rows(E1, "rbf"), rows(E1, "heis-proj"), rows(E2, "zz-fid")
paired("e1.d.heisproj_vs_rbf", HP, RBF, "heis-proj minus RBF", "e1_folds.csv", "heis-proj vs rbf, 15 folds")
paired("e1.d.heisproj_grid1_vs_rbf", rows(G1, "heis-proj (grid 1: t 0.2-4)"), RBF, "heis-proj (first grid, t 0.2 to 4) minus RBF", "e1_heis_proj_grid1_folds.csv", "")
paired("e1.d.vqc_vs_heisproj", rows(E1, "vqc"), HP, "VQC minus heis-proj", "e1_folds.csv", "")
paired("e1.d.vqc_vs_rbf", rows(E1, "vqc"), RBF, "VQC minus RBF", "e1_folds.csv", "")
paired("e1.d.rbf_vs_logreg", RBF, rows(E1, "logreg"), "RBF minus LogReg", "e1_folds.csv", "")
P = json.load(open(R + "e1_paired.json"))
c = P["heis-proj-rbf:pauc_fpr01"]; put("e1.d.pauc_heisproj_vs_rbf", c["mean"], "heis-proj minus RBF, standardised pAUC FPR ≤ 0.1", "e1_paired.json", "heis-proj-rbf:pauc_fpr01", c["ci_low"], c["ci_high"], 15)
S1 = F("e1_summary.csv").set_index("model")
put("e1.tpr05.rbf", S1.loc["rbf", "tpr05_mean"], "TPR at FPR 0.05, pooled per seed, mean of 3 seeds", "e1_summary.csv", "rbf tpr05_mean")
put("e1.tpr05.heisproj", S1.loc["heis-proj", "tpr05_mean"], "TPR at FPR 0.05, pooled per seed, mean of 3 seeds", "e1_summary.csv", "heis-proj tpr05_mean")
put("e1.ggen.median", HP.g_gen.median(), "Huang g_gen(heis-proj vs tuned RBF), median over folds; √N = 28.3", "e1_folds.csv", "heis-proj g_gen")
put("e1.t_at_edge_folds", (HP.best_params.map(lambda b: json.loads(b)["scale"]) == 0.1).sum(), "folds selecting t = 0.1 (grid bottom, after one shift)", "e1_folds.csv", "heis-proj best_params")
# ---- E2 (vs zz-fid unless stated)
for m in ("zz-fid", "z-only", "angle-fid", "zz-ring", "zz-noquad", "zz-fixedpair", "zz-proj", "prod-proj", "heis-fid", "amplitude-fid", "amplitude-twin (poly-2)", "zz-fid-s1", "angle-fid-s1"):
    auc(f"e2.auc.{m}", rows(E2, m), "e2_folds.csv", f"model=={m}")
for m in ("z-only", "angle-fid", "zz-ring", "zz-noquad", "zz-fixedpair", "zz-fid-s1"):
    paired(f"e2.d.{m}_vs_zzfid", rows(E2, m), ZZ, f"{m} minus zz-fid", "e2_folds.csv", "")
for m in ("zz-fid", "z-only", "angle-fid", "prod-proj", "heis-fid", "zz-proj", "amplitude-fid"):
    paired(f"e2.d.{m}_vs_rbf", rows(E2, m), RBF, f"{m} minus RBF", "e2_folds.csv + e1_folds.csv", "")
paired("e2.d.prodproj_vs_heisproj", rows(E2, "prod-proj"), HP, "prod-proj (no entanglement) minus heis-proj", "e2_folds.csv + e1_folds.csv", "")
paired("e2.d.heisfid_vs_heisproj", rows(E2, "heis-fid"), HP, "heis-fid minus heis-proj", "e2_folds.csv + e1_folds.csv", "")
a, b = rows(E2, "amplitude-fid"), rows(E2, "amplitude-twin (poly-2)")
put("e2.amp_twin_max_abs", (a.roc_auc - b.roc_auc.loc[a.index]).abs().max(), "max per-fold |amplitude-fid minus its classical poly-2 twin|", "e2_folds.csv", "")
paired("e2.d.vqcnone_vs_vqc", rows(E2G, "vqc-none"), rows(E1, "vqc", [2026]), "VQC without entanglement minus VQC (linear), seed 2026", "e2g_folds.csv + e1_folds.csv", "")
for r in ("rot7", "rot99"): paired(f"e2.d.heisproj_{r}_vs_default", rows(E2G, f"heis-proj {r}"), rows(E1, "heis-proj", [2026]), f"heis-proj with rotation seed {r[3:]} minus default (2026)", "e2g_folds.csv + e1_folds.csv", "")
# fixed-t (post-hoc) and controls
paired("e2.d.heisproj_t005_vs_rbf", rows(E2T, "heis-proj t=0.05"), RBF, "heis-proj at fixed t = 0.05 (post-hoc, best of four t on test folds) minus RBF", "e2t_folds.csv + e1_folds.csv", "")
auc("e2.auc.heisproj_t005", rows(E2T, "heis-proj t=0.05"), "e2t_folds.csv", "model==heis-proj t=0.05")
paired("ctl.d.fisher_vs_zzfid", rows(E2T, "zz-fisher-rbf (classical)"), ZZ, "classical Fisher-metric RBF minus quantum zz-fid", "e2t_folds.csv + e2_folds.csv", "")
paired("ctl.d.heislin_vs_heisproj_t005", rows(E2T, "heis-lin matched t=0.05 Cx"), rows(E2T, "heis-proj t=0.05 Cx"), "classical RBF on A·x (matched bandwidth) minus quantum heis-proj, t = 0.05, C ≤ 1e6", "e2t_folds.csv", "")
paired("ctl.d.heislin_vs_heisproj_t01", rows(E2T, "heis-lin matched t=0.1"), rows(E2T, "heis-proj t=0.1"), "classical RBF on A·x (matched bandwidth) minus quantum heis-proj, t = 0.1", "e2t_folds.csv", "")
for r, suf in (("7", ""), ("99", ""), ("2026", ""), ("7", " grid2"), ("99", " grid2"), ("2026", " grid2")):
    auc(f"ctl.rot{r}_t005{suf.strip()}", rows(E2G, f"heis-lin matched t=0.05 rot{r}{suf}"), "e2g_folds.csv", f"heis-lin matched t=0.05 rot{r}{suf}")
# ---- E3
E3S = F("e3_summary.csv")
for _, r in E3S.iterrows():
    if pd.notna(r.d_rbf): put(f"e3.d.{r.arm.replace(' ', '_')}_vs_rbf.n{r.n}", r.d_rbf, f"{r.arm} minus RBF on the same {r.n} features", "e3_summary.csv", f"n=={r.n} arm=={r.arm}", r.d_rbf_lo, r.d_rbf_hi, 15)
C3 = F("e3_concentration.csv")
for _, r in C3.iterrows(): put(f"e3.offdiag.{r.kernel.replace(' ', '_')}.n{r.n}", r.offdiag_mean, "mean off-diagonal kernel value, seed 2026 fold 0, exact", "e3_concentration.csv", f"n=={r.n} kernel=={r.kernel}")
put("e3.shots10pct.zzfid_tuned.n10", C3[(C3.n == 10) & (C3.kernel == "zz-fid selected s")].shots_for_10pct.iloc[0], "shots per entry for 10% relative SE, (1−K̄)/(0.01K̄)", "e3_concentration.csv", "")
# ---- E4 shots
S4 = F("e4_shots_summary.csv")
for _, r in S4[S4.shots.notna()].iterrows():
    k = f"e4.{r.kernel}.{int(r.shots)}"
    put(k + ".auc", r.auc, "absolute ROC-AUC", "e4_shots_summary.csv", f"{r.kernel} {r.level}", n=15)
    put(k + ".d_exact", r.d_exact, "minus the same kernel's exact version", "e4_shots_summary.csv", f"{r.kernel} {r.level}", r.d_exact_lo, r.d_exact_hi, 15)
    put(k + ".d_rbf", r.d_rbf, "minus exact RBF", "e4_shots_summary.csv", f"{r.kernel} {r.level}", r.d_rbf_lo, r.d_rbf_hi, 15)
    if pd.notna(r.min_eig_train): put(k + ".min_eig", r.min_eig_train, "minimum eigenvalue of the raw noisy training Gram (fold mean)", "e4_shots_summary.csv", "")
    if pd.notna(r.clip_frac_fro): put(k + ".clip", r.clip_frac_fro, "Frobenius fraction removed by clipping (fold mean)", "e4_shots_summary.csv", "")
    if pd.notna(r.get("d_1000", np.nan)): put(k + ".d_1000", r.d_1000, "100 shots minus 1000 shots, same kernel", "e4_shots_summary.csv", "", r.d_1000_lo, r.d_1000_hi, 15)
A4 = json.load(open(R + "e4_accounting.json"))
for nm, kk in (("fid7_minus_proj1000", "e4.eqtotal.fid7_vs_proj1000"), ("fid1000_minus_proj133000", "e4.eqtotal.fid1000_vs_proj133000")):
    c = A4["eq_total"][nm]; put(kk, c["d"], nm.replace("_", " ") + " (equal total shots)", "e4_accounting.json", f"eq_total.{nm}", c["lo"], c["hi"], c["n"])
for nm in ("ratio_train", "ratio_total"): put(f"e4.circuits.{nm}", A4["accounting"][nm], "fidelity circuits / projected circuits", "e4_accounting.json", f"accounting.{nm}")
B = F("e4_spectral_truncation.csv"); B2 = F("e4_spectral_truncation_exact_s.csv")
put("e4.spec.k_exact_s", B2.k_kept.mean(), "eigen-directions above the measured 1000-shot noise norm, exact-optimal s", "e4_spectral_truncation_exact_s.csv", "k_kept mean")
put("e4.spec.noise_exact_s", B2.noise_norm.mean(), "noise norm ‖K_noisy − K‖₂ at exact-optimal s", "e4_spectral_truncation_exact_s.csv", "")
put("e4.spec.k_s01", B.k_trunc_measured.mean(), "eigen-directions above the noise norm at s = 0.1", "e4_spectral_truncation.csv", "")
put("e4.spec.noise_s01", B.noise_norm.mean(), "noise norm at s = 0.1", "e4_spectral_truncation.csv", "")
for c_, nm in (("auc_exact", "exact_at_exact_s"), ("auc_trunc", "trunc_at_exact_s"), ("auc_noisy_fixed_s", "noisy_at_exact_s")): put(f"e4.spec.{nm}", B2[c_].mean(), "AUC (15 folds)", "e4_spectral_truncation_exact_s.csv", c_)
for c_, nm in (("auc_exact_same_s", "exact_at_s01"), ("auc_trunc_measured", "trunc_at_s01")): put(f"e4.spec.{nm}", B[c_].mean(), "AUC (15 folds)", "e4_spectral_truncation.csv", c_)
put("e4.spec.retreat_cost", B2.auc_exact.mean() - B.auc_exact_same_s.mean(), "exact AUC at exact-optimal s minus exact AUC at s = 0.1 (cost of the retreat)", "both spectral files", "")
put("e4.spec.residual_noise", B.auc_exact_same_s.mean() - B.auc_noisy_1000.mean(), "exact at s = 0.1 minus noisy tuned (residual noise)", "e4_spectral_truncation.csv", "")
TT = json.load(open(R + "e4_trainable_summary.json"))
put("e4.trained.d_fixed", TT["d_fixed"]["d"], "alignment-trained minus fixed zz-fid, seed 2026 (5 folds)", "e4_trainable_summary.json", "d_fixed", TT["d_fixed"]["lo"], TT["d_fixed"]["hi"], 5)
for k in ("align_before", "align_after", "offdiag_before", "offdiag_after", "cta_full_before", "cta_full_after"): put(f"e4.trained.{k}", TT[k], k.replace("_", " "), "e4_trainable_summary.json", k)
# ---- E6
S6 = F("e6_summary.csv")
for _, r in S6.iterrows(): put(f"e6.ari.{r.method.split(' ')[0]}{'_s1' if 's = 1' in r.method else ''}", r.ari, "adjusted Rand index vs class label, training rows, mean of 15 folds", "e6_summary.csv", r.method)
# ---- extra diagnostics quoted in FINDINGS.md
V = json.load(open(R + "step09_vqc_loss_check.json"))
for k in ("mean_linear", "mean_none", "constant_model_loss"): put(f"vqc.loss.{k}", V[k], "final VQC training loss (seed 2026 folds)", "step09_vqc_loss_check.json", k)
AL = json.load(open(R + "step10_checks.json"))["aliasing_n2"][0]; mk = AL["mean_K"]; i = int(np.argmin(mk[:6]))
put("alias.K_near", mk[0], "mean ZZ kernel, n = 2, s = 1, nearest distance bin", "step10_checks.json", "aliasing_n2[0].mean_K[0]")
put("alias.K_trough", mk[i], "trough of the same curve", "step10_checks.json", f"mean_K[{i}]")
put("alias.K_rise", max(mk[i:]), "maximum after the trough", "step10_checks.json", "mean_K max after trough")
W = F("e4_width_checks.csv").query("setting == 't=0.1'").set_index("n")
for n in (4, 10): put(f"width.linerr.n{n}", W.loc[n, "lin_err_median"], "median relative linearisation error of the Pauli features at t = 0.1", "e4_width_checks.csv", f"n=={n} setting==t=0.1")
for n in (4, 6, 8):
    g = rows(E3, f"rbf n={n}").best_params.map(lambda b: json.loads(b)["gamma"] * n / 10)
    put(f"e3.rbf_widest_folds.n{n}", int((g.round(6) == g.round(6).min()).sum()) if n == 4 else int((g.round(4) <= 0.003).sum()), "folds where RBF chose its smallest γ (n = 10 units)", "e3_folds.csv", f"rbf n={n}")
    t = rows(E3, f"heis-proj n={n}").best_params.map(lambda b: json.loads(b)["scale"])
    put(f"e3.heis_t_edge_folds.n{n}", int((t == t.min()).sum()), "folds where heis-proj chose its bottom t", "e3_folds.csv", f"heis-proj n={n}")
# ---- Stability (seed 2029)
if os.path.exists(R + "s11_folds.csv"):
    S = F("s11_folds.csv"); have = set(S.model); st = []
    def s(m): return rows(S, m)
    checks = [  # key, quantum/a model, reference model, 15-fold source a, 15-fold source b, kind
        ("heis-proj vs RBF (E1)", "heis-proj", "rbf", rows(E1, "heis-proj"), RBF, "equiv"),
        ("RBF vs LogReg (E1)", "rbf", "logreg", RBF, rows(E1, "logreg"), "sign"),
        ("VQC vs heis-proj (E1)", "vqc", "heis-proj", rows(E1, "vqc"), HP, "sign"),
        ("zz-fid vs RBF (E2)", "zz-fid", "rbf", ZZ, RBF, "equiv"),
        ("z-only vs zz-fid (E2)", "z-only", "zz-fid", rows(E2, "z-only"), ZZ, "equiv"),
        ("angle-fid vs zz-fid (E2)", "angle-fid", "zz-fid", rows(E2, "angle-fid"), ZZ, "equiv"),
        ("prod-proj vs heis-proj (E2)", "prod-proj", "heis-proj", rows(E2, "prod-proj"), HP, "equiv"),
        ("heis-fid vs heis-proj (E2)", "heis-fid", "heis-proj", rows(E2, "heis-fid"), HP, "equiv"),
        ("zz-fid s=1 vs zz-fid (E2)", "zz-fid-s1", "zz-fid", rows(E2, "zz-fid-s1"), ZZ, "sign"),
        ("amplitude vs poly-2 twin (E2)", "amplitude-fid", "amplitude-twin (poly-2)", rows(E2, "amplitude-fid"), rows(E2, "amplitude-twin (poly-2)"), "equiv"),
        ("Fisher control vs zz-fid", "zz-fisher-rbf (classical)", "zz-fid", rows(E2T, "zz-fisher-rbf (classical)"), ZZ, "equiv"),
        ("A·x control vs heis-proj, t = 0.05", "heis-lin matched t=0.05 Cx", "heis-proj t=0.05 Cx", rows(E2T, "heis-lin matched t=0.05 Cx"), rows(E2T, "heis-proj t=0.05 Cx"), "equiv"),
        ("zz-fid s=1 vs RBF, n = 2 (E3)", "zz-fid s=1 n=2", "rbf n=2", rows(E3, "zz-fid s=1 n=2"), rows(E3, "rbf n=2"), "sign"),
        ("zz-fid vs RBF, n = 2 (E3)", "zz-fid n=2", "rbf n=2", rows(E3, "zz-fid n=2"), rows(E3, "rbf n=2"), "equiv"),
        ("zz-fid s=1 vs RBF, n = 6 (E3)", "zz-fid s=1 n=6", "rbf n=6", rows(E3, "zz-fid s=1 n=6"), rows(E3, "rbf n=6"), "sign"),
        ("zz-fid vs RBF, n = 6 (E3)", "zz-fid n=6", "rbf n=6", rows(E3, "zz-fid n=6"), rows(E3, "rbf n=6"), "equiv"),
        ("zz-fid 1000 shots vs exact (E4)", "zz-fid shots1000", "zz-fid", rows(E4, "zz-fid shots1000"), ZZ, "shots"),
        ("heis-proj 1000 shots vs exact (E4)", "heis-proj shots1000", "heis-proj", rows(E4, "heis-proj shots1000"), HP, "shots"),
        ("zz-fid 100 shots vs exact (E4)", "zz-fid shots100 grid2", "zz-fid", rows(E4, "zz-fid shots100 grid2"), ZZ, "shots"),
        ("heis-proj 100 shots vs exact (E4)", "heis-proj shots100 grid2", "heis-proj", rows(E4, "heis-proj shots100 grid2"), HP, "shots")]
    for name, a, b, A15, B15, kind in checks:
        if a not in have or b not in have: continue
        idx = A15.index.intersection(B15.index); d15 = (A15.roc_auc.loc[idx] - B15.roc_auc.loc[idx]).values; c15 = stats.nb_ci(d15, 800, 200)
        sa, sb = s(a), s(b); d5 = (sa.roc_auc - sb.roc_auc.loc[sa.index]).values; c5 = stats.nb_ci(d5, 800, 200)
        if kind == "sign": flip = (c15["ci_low"] > 0 or c15["ci_high"] < 0) and np.sign(c5["mean"]) != np.sign(c15["mean"])
        elif kind == "equiv": flip = abs(c5["mean"]) > 0.025
        else: flip = c15["mean"] <= -0.02 and c5["mean"] > -0.005
        st.append(dict(check=name, kind=kind, d15=c15["mean"], lo15=c15["ci_low"], hi15=c15["ci_high"], d2029=c5["mean"], lo2029=c5["ci_low"], hi2029=c5["ci_high"], flip=bool(flip)))
        put(f"s11.{a}_vs_{b}".replace(" ", "_"), c5["mean"], f"seed 2029 (5 folds): {name}", "s11_folds.csv", f"{a} minus {b}", c5["ci_low"], c5["ci_high"], 5)
    ST = pd.DataFrame(st); ST.to_csv(R + "s11_stability.csv", index=False)
    pd.set_option("display.width", 220); print(ST.round(4).to_string())
O = pd.DataFrame(OUT); assert O.key.is_unique, O.key[O.key.duplicated()].tolist()
O.to_csv(R + "findings_numbers.csv", index=False); print(len(O), "numbers written")
