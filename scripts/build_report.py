"""Build report/report.pdf from report/report.tex (Step 13, academic LaTeX format, round 2).
Numbers are read from results/ (findings_numbers.csv, e1_summary.csv, e1_paired.json) or copied from FINDINGS.md;
report/report_text.txt (plain text of the body) is checked by scripts/check_report_numbers.py.
    python scripts/build_report.py          (needs pdflatex + latexmk)
"""
import json, os, re, subprocess
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, REP = os.path.join(ROOT, "results"), os.path.join(ROOT, "report")
FN = pd.read_csv(os.path.join(RES, "findings_numbers.csv")).set_index("key")
S = pd.read_csv(os.path.join(RES, "e1_summary.csv")).set_index("model")
PJ = json.load(open(os.path.join(RES, "e1_paired.json")))

def v(k): return FN.loc[k, "value"]
def ci(k, d=4):
    r = FN.loc[k]; return f"${r.value:+.{d}f}$ [${r.lo:+.{d}f}$, ${r.hi:+.{d}f}$]"

# ---------- E1 table ----------
names = {"rbf": "RBF SVM (tuned)", "heis-proj": "Heisenberg projected, 10 qubits", "logreg": "Logistic regression",
         "knn": "$k$-NN", "vqc": "VQC, 10 qubits"}
pairs = {"heis-proj": ("heis-proj-rbf:roc_auc", 1), "logreg": ("rbf-logreg:roc_auc", -1), "vqc": ("vqc-rbf:roc_auc", 1)}
trows = []
for k in ("rbf", "heis-proj", "logreg", "knn", "vqc"):
    r = S.loc[k]; d, p = "reference", "--"
    if k in pairs:
        key, sg = pairs[k]; q = PJ[key]; lo, hi = sorted((sg * q["ci_low"], sg * q["ci_high"]))
        d = f"${sg * q['mean']:+.4f}$ [${lo:+.4f}$, ${hi:+.4f}$]"; p = "$<0.001$" if q["p"] < 0.001 else f"{q['p']:.3f}"
    elif k == "knn": d = "not tested"
    trows.append(f"{names[k]} & {r.roc_auc_mean:.4f} $\\pm$ {r.roc_auc_sd:.4f} & {r.pauc_fpr01_mean:.3f} & {r.bal_acc_mean:.3f} & {d} & {p} \\\\")
TABLE = "\n".join(trows)

# ---------- extra tables (single-column version) ----------
def f4(x): return f"${x:+.4f}$"
E2 = pd.read_csv(os.path.join(RES, "e2_summary.csv")).set_index("model")
lab2 = [("heis-proj", "Heisenberg, projected (headline)"), ("heis-fid", "Heisenberg, fidelity"), ("zz-fid", "ZZ, fidelity"),
        ("zz-proj", "ZZ, projected"), ("zz-ring", "ZZ, ring entanglement"), ("z-only", "ZZ without entangling gates"),
        ("zz-noquad", "ZZ, pair term without $s^2$"), ("zz-fixedpair", "ZZ, constant pair term"), ("angle-fid", "Angle (RY), fidelity"),
        ("prod-proj", "Angle (RY), projected"), ("amplitude-fid", "Amplitude, fidelity (4 qubits)"),
        ("zz-fid-s1", "ZZ, default scale $s=1$")]
r2 = []
for k, nm in lab2:
    r = E2.loc[k]; od = "--" if pd.isna(r.offdiag_mean) else f"{r.offdiag_mean:.3f}"
    cpg = "$3N$" if str(r.circuits_per_gram).startswith("3N") else "$N(N-1)/2$"
    r2.append(f"{nm} & {r.auc:.4f} & {f4(r.d_vs_rbf)} [{f4(r.d_vs_rbf_lo)}, {f4(r.d_vs_rbf_hi)}] & {od} & {int(r.qubits)} & {int(r.depth)} & {int(r.two_qubit)} & {cpg} \\\\")
T2 = "\n".join(r2)
E3 = pd.read_csv(os.path.join(RES, "e3_summary.csv")); C3 = pd.read_csv(os.path.join(RES, "e3_concentration.csv"))
r3 = []
for n in (2, 4, 6, 8, 10):
    g = E3[E3.n == n].set_index("arm"); c = C3[C3.n == n].set_index("kernel")
    cell = lambda a: f"{f4(g.loc[a, 'd_rbf'])} [{f4(g.loc[a, 'd_rbf_lo'])}, {f4(g.loc[a, 'd_rbf_hi'])}]" if a in g.index else "--"
    r3.append(f"{n} & {g.loc['rbf', 'auc']:.4f} & {cell('zz-fid s=1')} & {cell('zz-fid')} & {cell('heis-proj')} & {c.loc['zz-fid s=1', 'offdiag_mean']:.4f} / {c.loc['zz-fid selected s', 'offdiag_mean']:.3f} \\\\")
T3 = "\n".join(r3)
E4 = pd.read_csv(os.path.join(RES, "e4_shots_summary.csv"))
r4 = []
for _, r in E4[E4.level != "exact"].iterrows():
    lv = "exact" if r.level == "exact" else f"{int(r.shots):,}".replace(",", "{,}")
    note = " (equal total)" if "equal" in r.level else ""
    d = "reference" if r.level == "exact" else f"{f4(r.d_exact)} [{f4(r.d_exact_lo)}, {f4(r.d_exact_hi)}]"
    r4.append(f"{r.kernel} & {lv}{note} & {r.auc:.4f} & {d} & {r.scale_median:g} \\\\")
T4 = "\n".join(r4)
EX = E4[E4.level == "exact"].set_index("kernel").auc
TS = ("All 74, strict rule & 36 & 21 & 13 & 4 \\\\\nAll 74, point-estimate rule & 45 & 21 & 4 & 4 \\\\\n"
      "Blind before E1 (19) & 8 & 6 & 4 & 1 \\\\\nInformed by pilot data (9) & 6 & 2 & 0 & 1 \\\\")

TEX = r"""\documentclass[11pt,letterpaper]{article}
\usepackage[margin=0.6in,top=0.55in,bottom=0.6in]{geometry}
\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage[utf8]{inputenc}
\usepackage{microtype,booktabs,graphicx,amsmath,amssymb,xcolor}
\usepackage[numbers,sort&compress]{natbib}
\usepackage[colorlinks=true,linkcolor=black,citecolor=black,urlcolor=black]{hyperref}
\usepackage{titlesec,float,caption,multicol}\captionsetup{font=small,labelfont=bf}
\titleformat{\section}{\normalfont\large\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalfont\normalsize\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{1.0ex plus .3ex}{0.5ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex}{0.3ex}
\setlength{\parskip}{0.25ex}\setlength{\textfloatsep}{8pt}\setlength{\abovecaptionskip}{3pt}
\renewcommand{\bibfont}{\footnotesize}\setlength{\bibsep}{1pt}
\newcommand{\D}{\Delta}
\renewcommand{\topfraction}{0.95}\renewcommand{\bottomfraction}{0.8}\renewcommand{\textfraction}{0.05}\renewcommand{\floatpagefraction}{0.85}\setcounter{topnumber}{4}\setcounter{totalnumber}{6}\setcounter{bottomnumber}{3}
\title{\vspace{-1.2em}\Large\bfseries Do Quantum Kernels Beat a Tuned Classical Kernel?\\ A Controlled Study on the MAGIC Gamma-Telescope Data}
\author{Kareem Abdellatif\\ \small Q//Horizon 2026 (AUC / Afretec) \quad\textperiodcentered\quad code, data and logs: repository README}
\date{\vspace{-2.2em}}
\begin{document}\maketitle

\begin{abstract}\noindent
We ask whether quantum kernels or a variational quantum classifier (VQC) on 10 simulated qubits learn anything on a real 10-feature task that a tuned classical model does not. On a 1000-row sample of MAGIC, with 15 paired outer folds, a tuned Heisenberg projected kernel differs from a tuned RBF SVM by @E1D@ ROC-AUC (90\% corrected CI), equivalent at a $\pm0.02$ margin. Classical Gaussian kernels whose metric is read once from the circuit match the quantum kernels in AUC. Quantum kernels lose at default input scale and under finite shots, and a VQC is 0.12 AUC behind. The only gain is cost among quantum kernels.
\end{abstract}

\section{Introduction}
\textbf{Question.} Does a quantum kernel or a VQC on 10 simulated qubits learn anything on a real classification task that a tuned classical model does not, and if not, why? We answer it with five experiments, each built around hypotheses written before its result (\texttt{PREDICTIONS.md}) and a classical control, adding the error bars and tests missing from earlier QSVM comparisons~\cite{durch2023}. Table~\ref{tab:overview} gives the questions and answers; Section~4 gives the evidence.

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{The study at a glance. $\D$ is ROC-AUC difference with 90\% corrected CI over 15 paired folds.}\label{tab:overview}
\begin{tabular}{p{0.07\textwidth}p{0.38\textwidth}p{0.49\textwidth}}\toprule
 & Question & Answer \\\midrule
E1 & Does the tuned 10-qubit kernel beat a tuned RBF SVM? & No. Equivalent: $\D$ @E1D@. The VQC trails by 0.125. \\
E2 & Do entanglement, encoding or kernel type matter once the scale is tuned? & No. All 10-qubit variants within 0.01; classical Gaussian controls match the quantum kernels. \\
E3 & Does concentration with width explain the default-scale failure? & No. The default ZZ kernel already loses 0.13 at 2 qubits; the cause is bandwidth. \\
E4 & Do finite shots or a trained embedding change the picture? & Shots cost about 0.03 at 1000; training gives no gain; the projected kernel needs 133$\times$ fewer circuits. \\
E6 & Do quantum Gram matrices cluster the classes? & Uninformative: ARI $\approx 0$ for every kernel, classical included. \\
Re-split & Does a re-partition (seed 2029) of the same rows flip a conclusion? & No: 0 of 20 comparisons. \\\bottomrule
\end{tabular}\end{table}

\section{Dataset and approach}
\textbf{Data.} MAGIC Gamma Telescope (UCI 159) \cite{bock2004}, obtained through PMLB \cite{pmlb} at a pinned commit and SHA-256 checked on every load: 19{,}020 simulated air-shower images, 10 numeric features, gamma (signal) vs hadron. Chosen from seven screened datasets with the team member's input (score 93 vs 81 for SAheart and 70 for Phoneme): its 10 features map onto 10 qubits with no reduction, allowing a width sweep from 2 to 10, and it showed the largest pre-registered quantum-vs-classical gap ($t=-5.31$). Experiments use one fixed sample of 1000 rows (seed 2026), disjoint from the 1000 rows used to choose the dataset.

\textbf{Protocol.} 5-fold stratified cross-validation repeated with seeds 2026--2028 gives 15 paired outer folds, identical for every model. Hyperparameters are tuned on training rows only (inner 5-fold, ROC-AUC). Preprocessing (median impute, quantile transform, rescale to $[0,\pi]$) is fitted on training rows only. A parameter at its grid edge in more than half the folds triggers one recorded grid shift.

\textbf{Statistics.} Differences are paired by fold, with 90\% Nadeau--Bengio corrected CIs \cite{nadeau2003}. ``Equivalent'' means the whole interval lies inside $\pm0.02$ AUC; this margin was set after a pilot (disclosed in \texttt{PREDICTIONS.md}), so we also report the smallest margin the data support. Partial AUC (FPR $\le 0.1$) covers the low-false-alarm region.

\section{Models}
\textbf{Quantum kernels} (PennyLane, exact statevector unless shots are stated). Encodings: ZZ feature map \cite{havlicek2019} (2 repetitions, linear CNOT chain); a Heisenberg-ring Hamiltonian encoding with 3 Trotter layers \cite{bowles2024}; angle (RY); amplitude \cite{schuld2017}. Kernels: fidelity $K=|\langle\psi(x)|\psi(x')\rangle|^2$, and projected, a Gaussian on the 30 single-qubit Pauli expectations \cite{huang2021}. Each kernel has a tuned input scale ($s$ or $t$) and feeds a standard SVM. All code is our own (method sources cited; libraries in~\cite{tools}). \textbf{VQC:} RY encoding, 2 layers of rotations and CNOTs, readout from every qubit, Adam, 5 epochs, 71 parameters, one fixed setting. \textbf{Classical:} tuned RBF SVM, logistic regression and $k$-NN, plus two control kernels that test whether a quantum kernel is a classical Gaussian (Section~\ref{sec:e2}).

\section{Results}
\subsection{E1: headline comparison}
@E1TEXT@

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{E1 on 15 paired outer folds. sd is over folds; $p$ is the corrected resampled $t$-test \cite{nadeau2003}. Only heis-proj vs RBF is the pre-registered headline test; the other rows are reference rows and their $p$-values are descriptive.}\label{tab:e1}
\begin{tabular}{lccccc}\toprule
Model & ROC-AUC mean $\pm$ sd & pAUC$_{\mathrm{FPR}\le0.1}$ & Bal.\ acc. & $\D$ AUC vs RBF [90\% CI] & $p$ \\\midrule
@TABLE@
\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering
\includegraphics[width=0.56\textwidth]{../figures/e1_auc_paired.png}
\caption{E1. Left: ROC-AUC per outer fold; lines join the same fold. Right: mean ROC in the low-FPR region (shaded: the pAUC window).}\label{fig:e1}
\end{figure}

\subsection{E2 and controls: tuned quantum kernels match classical Gaussian controls}\label{sec:e2}
@E2TEXT@

\begin{table}[H]\centering\small\setlength{\tabcolsep}{3.5pt}
\caption{E2 ablations at tuned scale, 10 qubits, 15 paired folds. $\D$ vs tuned RBF with 90\% corrected CI; off-diag.\ is the mean off-diagonal Gram entry; depth and two-qubit gates per state preparation (\texttt{qml.specs}); circuits per training Gram for $N$ training rows.}\label{tab:e2}
\begin{tabular}{lccccccc}\toprule
Encoding and kernel & AUC & $\D$ vs RBF [90\% CI] & Off-diag. & Qubits & Depth & 2q gates & Circuits \\\midrule
@T2@
\bottomrule\end{tabular}\end{table}

\subsection{E3: default scale, not width, breaks the ZZ kernel}
@E3TEXT@

\begin{table}[H]\centering\small\setlength{\tabcolsep}{3.5pt}
\footnotesize\caption{E3 width sweep (first $n$ features, 15 paired folds). $\D$ is quantum minus tuned RBF on the same features; off-diagonal means of the ZZ Gram at $s=1$ and at the selected $s$. heis-proj needs $n\ge 3$ (ring).}\label{tab:e3}
\begin{tabular}{cccccc}\toprule
$n$ & RBF AUC & ZZ $s{=}1$: $\D$ [90\% CI] & ZZ tuned: $\D$ [90\% CI] & heis-proj: $\D$ [90\% CI] & Off-diag.\ $s{=}1$ / tuned \\\midrule
@T3@
\bottomrule\end{tabular}\end{table}

\subsection{E4: shots and a trained embedding}
@E4TEXT@
\begin{figure}[!tb]\centering
\begin{minipage}[c]{0.47\textwidth}\centering
\includegraphics[width=\linewidth]{../figures/e4_shots.png}
\captionof{figure}{ROC-AUC against shots per circuit (left) and total shots for the training Gram matrix (right), 15 folds. Dashed: exact RBF; dotted: each kernel's exact AUC; error bars $\pm1$ s.e. over folds.}\label{fig:shots}
\end{minipage}\hfill
\begin{minipage}[c]{0.5\textwidth}\centering\footnotesize\setlength{\tabcolsep}{3pt}
\captionof{table}{E4 shots, 10 qubits, 15 paired folds, each arm tuned under its own noise. $\D$ vs the same kernel's exact version; scale is the median selected $s$ or $t$. ``Equal total'' rows match the total shot budget of the other kernel at 1000 shots. Exact AUC: zz-fid @ZZEX@, heis-proj @HPEX@.}\label{tab:e4}
\begin{tabular}{llccc}\toprule
Kernel & Shots per circuit & AUC & $\D$ vs own exact [90\% CI] & Scale \\\midrule
@T4@
\bottomrule\end{tabular}
\end{minipage}
\end{figure}

\subsection{E6, stability and the prediction record}
@E6TEXT@

\begin{table}[!htb]\centering\small
\caption{Prediction scoreboard (\texttt{FINDINGS.md} \S4). Blind and pilot-informed sets follow the classification written in \texttt{PREDICTIONS.md} before E1; the other 46 predictions were written mid-study.}\label{tab:score}
\begin{tabular}{lcccc}\toprule
Set & Confirmed & Refuted & Inconclusive & Uninformative \\\midrule
@TS@
\bottomrule\end{tabular}\end{table}

\section{What we learned}
@LEARN@

\section{AI use and who did what}
@AI@

@WHO@

\begin{multicols}{2}\begin{thebibliography}{99}
\bibitem{bock2004} R.\,K.~Bock et al., Methods for multidimensional event classification, \emph{Nucl.\ Instr.\ Meth.\ A} 516, 511--528 (2004).
\bibitem{pmlb} J.\,D.~Romano et al., PMLB v1.0, \emph{Bioinformatics} 38, 878--880 (2021).
\bibitem{havlicek2019} V.~Havl\'{i}\v{c}ek et al., \emph{Nature} 567, 209--212 (2019).
\bibitem{huang2021} H.-Y.~Huang et al., Power of data in quantum machine learning, \emph{Nat.\ Commun.} 12, 2631 (2021).
\bibitem{bowles2024} J.~Bowles, S.~Ahmed, M.~Schuld, arXiv:2403.07059 (2024).
\bibitem{yu2026} Yu et al., arXiv:2607.01197 (2026).
\bibitem{hubregtsen2021} T.~Hubregtsen et al., arXiv:2105.02276 (2021).
\bibitem{schuld2017} M.~Schuld, M.~Fingerhuth, F.~Petruccione, \emph{EPL} 119, 60002 (2017).
\bibitem{nadeau2003} C.~Nadeau, Y.~Bengio, Inference for the generalization error, \emph{Mach.\ Learn.} 52, 239--281 (2003).
\bibitem{durch2023} Team Durchmusterung, QHack 2023 NVIDIA Challenge, 2nd place: QSVM vs classical baselines (2023).
\bibitem{tools} Tools: PennyLane 0.45.1 (V.~Bergholm et al., arXiv:1811.04968); scikit-learn 1.9.1 (F.~Pedregosa et al., \emph{JMLR} 12, 2011); NumPy, SciPy, pandas.
\end{thebibliography}\end{multicols}
\end{document}
"""

E1D = ci("e1.d.heisproj_vs_rbf")
E1TEXT = (
    f"Table~\\ref{{tab:e1}} and Fig.~\\ref{{fig:e1}}. The Heisenberg projected kernel (heis-proj) differs from RBF by {E1D}, which is equivalent at the $\\pm0.02$ margin "
    f"and at any margin down to $\\pm0.015$. It is not better where false alarms are rare: pAUC $\\D$ {ci('e1.d.pauc_heisproj_vs_rbf')}; "
    f"TPR at FPR 0.05 is {v('e1.tpr05.rbf'):.3f} for RBF and {v('e1.tpr05.heisproj'):.3f} for heis-proj, which tests the false-positive "
    f"claim of Yu et al.~\\cite{{yu2026}}. Two caveats bear on the estimate. The scale $t$ sat at the bottom grid edge in all 15 folds after the "
    f"one allowed shift, and on the first grid heis-proj was significantly worse ({ci('e1.d.heisproj_grid1_vs_rbf')}). Across two other fixed "
    f"rotation draws of the encoding, heis-proj moved by {ci('e2.d.heisproj_rot99_vs_default', 3)} and "
    f"{ci('e2.d.heisproj_rot7_vs_default', 3)} (5 folds each), about the size of the headline CI's half-width. "
    f"The VQC trails heis-proj by {abs(v('e1.d.vqc_vs_heisproj')):.3f} AUC at one fixed setting; this is descriptive, not budget-matched.")
E2TEXT = (
    f"With the scale tuned, no change of entanglement, 10-qubit encoding or kernel type moved AUC by more than 0.01 (point estimates; 4-qubit amplitude is lower); the unentangled "
    f"ZZ map was slightly ahead, {ci('e2.d.z-only_vs_zzfid')}. Two classical Gaussian kernels match the quantum kernels in AUC "
    f"(Table~\\ref{{tab:e2}}; per-fold scatter in \\texttt{{figures/controls\\_side\\_by\\_side.png}}). For ZZ, an RBF with the circuit's quantum Fisher metric, computed once from the statevector at the training "
    f"mean: control minus quantum {ci('ctl.d.fisher_vs_zzfid')}. For the Heisenberg kernel at $t \\le 0.05$, an RBF on a fixed linear "
    f"projection $Ax$, with $A$ the Jacobian of the circuit's Pauli features: {ci('ctl.d.heislin_vs_heisproj_t005')} at $t=0.05$. At the "
    f"headline $t=0.1$ the classical control does slightly better ({ci('ctl.d.heislin_vs_heisproj_t01')}). Gram matrices were compared for "
    f"the angle and ZZ kernels; for the Heisenberg kernel only AUC was compared. The amplitude kernel equals its degree-2 polynomial twin to "
    f"within 0.00011 AUC per fold. In the VQC, removing entanglement helped ({ci('e2.d.vqcnone_vs_vqc', 3)}, one seed) because the "
    f"entangled circuit underfits.")
E3TEXT = (
    f"At default scale $s=1$ the ZZ kernel concentrates as width grows: the mean off-diagonal value falls from "
    f"{v('e3.offdiag.zz-fid_s=1.n2'):.2f} at 2 qubits to {v('e3.offdiag.zz-fid_s=1.n10'):.4f} at 10. Yet the AUC shortfall against RBF "
    f"is already {abs(v('e3.d.zz-fid_s=1_vs_rbf.n2')):.2f} at 2 qubits, where the kernel is not concentrated. Concentration therefore does "
    f"not explain the failure: the default kernel is too narrow and its phase wraps around. With the scale tuned, ZZ stays within 0.01 of "
    f"RBF at every width from 2 to 10 qubits (Table~\\ref{{tab:e3}}).")
E4TEXT = (
    f"Tuned under shot noise and compared with its own exact version, the ZZ fidelity kernel changes by {ci('e4.zz-fid.1000.d_exact', 3)} "
    f"AUC at 1000 shots and heis-proj by {ci('e4.heis-proj.1000.d_exact', 3)} (Fig.~\\ref{{fig:shots}}; Table~\\ref{{tab:e4}}). In a post-hoc check, only about "
    f"16 of 800 Gram eigen-directions rise above the 1000-shot noise, so tuning retreats to a coarser kernel. Among quantum kernels, the "
    f"projected design needs about 133 times fewer training circuits than compute-uncompute fidelity estimation and is 0.03 to 0.04 AUC "
    f"better at equal total shots (simulated, independent Pauli estimates). Exact RBF needs no shots and beats both. Training the ZZ "
    f"embedding by kernel-target alignment~\\cite{{hubregtsen2021}} raised alignment from {v('e4.trained.align_before'):.4f} to {v('e4.trained.align_after'):.4f} "
    f"but changed AUC by {ci('e4.trained.d_fixed')} (5 folds, 30 steps).")
E6TEXT = (
    "Spectral clustering on the Gram matrix separated no class with any kernel (ARI $\\approx 0$, $k$-means too), so E6 is uninformative "
    "on MAGIC. A re-partition of the same rows with seed 2029 changed no conclusion (0 of 20, criteria fixed before the run). Table~\\ref{tab:score} "
    "scores all 74 pre-registered predictions; a \\emph{within} $\\pm X$ claim counts as confirmed only if its whole CI lies inside $\\pm X$.")
LEARN = (
    "\\textbf{Why quantum did not win.} At the tuned scale, the quantum kernels are matched by classical Gaussians with a circuit-set "
    "metric, so they can only tie a tuned RBF. Bandwidth decided accuracy: entanglement improved no kernel (all within 0.01, the "
    "unentangled map slightly ahead) and slowed VQC training. The one design gain, the projected kernel's cost, holds only among "
    "quantum kernels; exact RBF needs no shots.\n\n"
    "\\textbf{Limitations.} One dataset and 1000 rows, with no replication on new rows; simulation only, with no gate noise; several "
    "small-bandwidth results are bounded by a grid edge rather than optimised; with a few dozen 90\\% intervals, some exclude 0 by "
    "chance; the VQC and trained kernel are under-sized arms. Nothing here speaks for larger data, real hardware or other circuit families.")
AI = (
    "Two AI systems were used, both Claude (Anthropic). \\textbf{Build agent:} Claude (Opus 5.5 and Sonnet 5.5 during the build) in an "
    "agentic coding environment, under a written step protocol (\\texttt{inputs/QHORIZON\\_AGENT\\_KIT\\_v3.md}). It wrote all code, ran "
    "every experiment and drafted every document, including this report. By the protocol's authority rules it made the final build "
    "decisions; the dataset was a joint decision that waited for the team member's input. \\textbf{Outside reviewer:} Claude in a "
    "separate conversation. It reviewed every step, proposed controls "
    "and checks, and wrote predictions scored alongside the agent's. The build agent accepted or declined "
    "each comment with evidence; all comments and decisions are logged (\\texttt{reviews/}, \\texttt{REVIEWER\\_NOTES.md}, "
    "\\texttt{DECISIONS.md}).")
WHO = (
    "\\textbf{Who did what.} Kareem Abdellatif (sole team member, the only human involved): commissioned and approved the build protocol; set the "
    "direction of the headline comparison (one classical and one 10-qubit model); supplied the Bowles et al.~\\cite{bowles2024} and Yu et al.~\\cite{yu2026} papers that shaped the headline-model choice "
    "and the false-positive test; gave the dataset input; relayed the outside reviews; ran the setup and timing on the judging laptop; "
    "approves the final claims and wording and presents the work.")

def latex_to_plain(s):
    s = re.sub(r"\\(ref|cite|label)\{[^}]*\}", "", s); s = re.sub(r"\\textbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s); s = s.replace("\\_", "_").replace("\\%", "%")
    s = re.sub(r"\\includegraphics\[[^]]*\]\{[^}]*\}", "", s)
    s = re.sub(r"\\[a-zA-Z]+", " ", s); return s.replace("$", "").replace("~", " ").replace("{", "").replace("}", "")

body = {"@E1D@": E1D, "@TABLE@": TABLE, "@T2@": T2, "@T3@": T3, "@T4@": T4, "@TS@": TS, "@ZZEX@": f"{EX['zz-fid']:.4f}", "@HPEX@": f"{EX['heis-proj']:.4f}", "@E1TEXT@": E1TEXT, "@E2TEXT@": E2TEXT, "@E3TEXT@": E3TEXT, "@E4TEXT@": E4TEXT,
        "@E6TEXT@": E6TEXT, "@LEARN@": LEARN, "@AI@": AI, "@WHO@": WHO}
tex = TEX
for k, val in body.items(): tex = tex.replace(k, val)
open(os.path.join(REP, "report.tex"), "w", newline="\n").write(tex)
main = tex.split("\\begin{document}")[1].split("\\begin{thebibliography}")[0]
open(os.path.join(REP, "report_text.txt"), "w", newline="\n").write(latex_to_plain(main) + "\n")
r = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "report.tex"], cwd=REP, capture_output=True, text=True, errors="replace")
if r.returncode: print(r.stdout[-3000:]); raise SystemExit(1)
subprocess.run(["latexmk", "-c"], cwd=REP, capture_output=True)
print("wrote", os.path.join(REP, "report.pdf"))
