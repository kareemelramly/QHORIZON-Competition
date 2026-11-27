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

TEX = r"""\documentclass[10pt,letterpaper]{article}
\usepackage[margin=0.6in,top=0.5in,bottom=0.55in]{geometry}
\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage[utf8]{inputenc}
\usepackage{microtype,booktabs,graphicx,amsmath,amssymb,xcolor}
\usepackage[numbers,sort&compress]{natbib}
\usepackage[colorlinks=true,linkcolor=black,citecolor=black,urlcolor=black]{hyperref}
\usepackage{titlesec,float,caption,multicol,enumitem}\captionsetup{font=small,labelfont=bf}
\titleformat{\section}{\normalfont\large\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalfont\normalsize\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{1.0ex plus .3ex}{0.5ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex}{0.3ex}
\setlength{\parskip}{0.25ex}\setlength{\textfloatsep}{8pt}\setlength{\abovecaptionskip}{3pt}
\renewcommand{\bibfont}{\footnotesize}\setlength{\bibsep}{1pt}
\newcommand{\D}{\Delta}
\renewcommand{\topfraction}{0.95}\renewcommand{\bottomfraction}{0.8}\renewcommand{\textfraction}{0.05}\renewcommand{\floatpagefraction}{0.85}\setcounter{topnumber}{4}\setcounter{totalnumber}{6}\setcounter{bottomnumber}{3}
\title{\vspace{-1.2em}\Large\bfseries Do Quantum Kernels Beat a Tuned Classical Kernel?\\ A Controlled Study on the MAGIC Gamma-Telescope Data}
\author{Kareem Abdellatif\\ \small Q//Horizon 2026 \quad\textperiodcentered\quad The American University in Cairo \quad\textperiodcentered\quad Afretec}
\date{\vspace{-2.2em}}
\begin{document}\fontsize{10.5}{12.9}\selectfont\maketitle

\begin{abstract}\noindent
Do quantum kernels on 10 simulated qubits learn anything that a tuned classical model misses? On the MAGIC gamma-ray telescope data, with 15 paired train--test splits and corrected 90\% intervals, the best quantum model (a Heisenberg-encoded projected kernel) ties a tuned RBF support vector machine: $\D$ROC-AUC $=$ @E1D@. Classical Gaussian kernels built from each circuit's own geometry reproduce the quantum kernels, which explains the tie. Quantum kernels lose accuracy at their default input scale and under finite measurement shots. The one advantage is cost among quantum kernels: the projected kernel needs about 133 times fewer circuits than the fidelity kernel.
\end{abstract}

\section{Introduction}
\textbf{Question.} Does a quantum kernel, or a variational quantum classifier (VQC), on 10 simulated qubits learn anything on a real classification task that a tuned classical model does not? If not, why not? We answer with five experiments. Each one tests hypotheses written down before its result and includes a classical control, adding the error bars and significance tests that earlier QSVM-versus-classical comparisons lacked~\cite{durch2023}.

Table~\ref{tab:overview} gives each question and its answer; Section~4 gives the evidence. Throughout, the score is ROC-AUC (1 is perfect, 0.5 is chance), and $\D$ is a paired difference in ROC-AUC between two models with its 90\% confidence interval in brackets.

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{The study at a glance.}\label{tab:overview}
\begin{tabular}{p{0.07\textwidth}p{0.38\textwidth}p{0.49\textwidth}}\toprule
 & Question & Answer \\\midrule
E1 & Does the best 10-qubit kernel beat a tuned RBF SVM? & No. They are equivalent: $\D$ @E1D@. The VQC trails by 0.125. \\
E2 & Do entanglement, encoding or kernel type matter once the input scale is tuned? & No. All 10-qubit variants lie within 0.01; classical Gaussian controls match the quantum kernels. \\
E3 & Does concentration in wider circuits explain why the default kernel fails? & No. The default ZZ kernel already loses 0.13 at 2 qubits; the cause is its bandwidth. \\
E4 & Do finite shots or a trained embedding change the picture? & Shots cost about 0.03 at 1000 per circuit; training gives no gain; the projected kernel needs 133$\times$ fewer circuits. \\
E6 & Do quantum kernel matrices separate the classes without labels? & Uninformative: no kernel, classical or quantum, clusters the classes. \\
Re-split & Does re-partitioning the same rows (seed 2029) flip a conclusion? & No: 0 of 20 comparisons changed. \\\bottomrule
\end{tabular}\end{table}

\section{Dataset and approach}
\textbf{Data.} The MAGIC Gamma Telescope data (UCI 159)~\cite{bock2004}, obtained through PMLB~\cite{pmlb} with a hash check on every load, holds 19{,}020 simulated air-shower images described by 10 numeric features; the task is to separate gamma rays (signal) from hadron background. We chose it from seven screened datasets, with the team member's input, because its 10 features map onto 10 qubits with nothing compressed away, which also allows a width sweep from 2 to 10 qubits, and because it showed the largest quantum-versus-classical gap in a pre-registered screen (score 93 against 81 for SAheart and 70 for Phoneme; $t=-5.31$). All experiments use one fixed sample of 1000 rows (seed 2026), kept apart from the 1000 rows used to choose the dataset.

\textbf{Protocol.} The rules below apply to every model.
\begin{itemize}\setlength{\itemsep}{1pt}\setlength{\parskip}{0pt}
\item \emph{Same splits.} 5-fold stratified cross-validation repeated with seeds 2026--2028 gives 15 outer folds, identical for every model, so differences are paired fold by fold.
\item \emph{Tuning inside training only.} Hyperparameters, including each quantum kernel's input scale, are chosen by an inner 5-fold cross-validation on the training rows. Preprocessing (median imputation, quantile transform, rescaling to $[0,\pi]$) is also fitted on training rows only. A parameter chosen at the edge of its grid in more than half the folds triggers one recorded grid shift.
\item \emph{Statistics.} Folds share training rows, so a plain $t$-test is overconfident; we use 90\% Nadeau--Bengio corrected intervals~\cite{nadeau2003}. Two models are called \emph{equivalent} when the whole interval lies inside $\pm0.02$ AUC. That margin was set after a pilot, so we also report the smallest margin the data support. Partial AUC (false-positive rate $\le 0.1$) covers the low-false-alarm region a telescope cares about.
\item \emph{Predictions first.} 74 predictions were written, each before its result, and are scored as written, wrong ones included.
\end{itemize}

\section{Models}
\textbf{From circuit to classifier.} A circuit $U(x)$ writes a data point $x$ into a 10-qubit state $|\psi(x)\rangle$. A \emph{kernel} turns two such states into one similarity number, and a standard support vector machine (SVM) is trained on the matrix of these numbers, never on the qubits themselves. We use two kernels. The \emph{fidelity} kernel $K(x,x')=|\langle\psi(x)|\psi(x')\rangle|^2$ is the probability of reading all zeros after running $U(x)$ and then $U(x')^\dagger$; it needs one circuit for every pair of points, $N(N-1)/2$ for $N$ training points. The \emph{projected} kernel~\cite{huang2021} measures $\langle X\rangle$, $\langle Y\rangle$ and $\langle Z\rangle$ on each qubit, 30 numbers per point, and applies an ordinary Gaussian kernel to them; it needs only $3N$ circuits.

\textbf{Encodings.} The ZZ feature map~\cite{havlicek2019} (two repetitions, a linear chain of entangling gates) multiplies pairs of features. The Heisenberg-ring encoding~\cite{bowles2024} (three layers) couples neighbouring qubits in a ring; since $XX+YY+ZZ = 2\,\mathrm{SWAP}-I$, each of its data gates equals, up to a global phase, $\cos(2\theta)I - i\sin(2\theta)\,\mathrm{SWAP}$ with $\theta=(t/3)x_j$, so each feature sets how strongly two neighbouring qubits swap their states. Angle encoding rotates each qubit by one feature, and amplitude encoding~\cite{schuld2017} stores the data in the amplitudes of 4 qubits. Each encoding multiplies its inputs by a scale ($s$ or $t$) that is tuned like the RBF bandwidth $\gamma$. The headline model, \emph{heis-proj}, is the Heisenberg encoding with the projected kernel, chosen on the development rows before the experiments.

\textbf{Other models.} The VQC uses angle encoding, two layers of rotations and entangling gates, readout from every qubit and 71 trained parameters (Adam, 5 epochs, one fixed setting). The classical models are a tuned RBF SVM, logistic regression and $k$-nearest neighbours. All code is our own (PennyLane 0.45.1, scikit-learn 1.9.1, NumPy, SciPy, pandas); method sources are cited.

\section{Results}
\subsection{E1: the best quantum kernel ties a tuned RBF SVM}
@E1TEXT@

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{E1 on 15 paired outer folds. sd is over folds; $p$ is the corrected resampled $t$-test~\cite{nadeau2003}. Only heis-proj versus RBF is the pre-registered headline test; the other rows are for reference and their $p$-values are descriptive.}\label{tab:e1}
\begin{tabular}{lccccc}\toprule
Model & ROC-AUC mean $\pm$ sd & pAUC$_{\mathrm{FPR}\le0.1}$ & Bal.\ acc. & $\D$ AUC vs RBF [90\% CI] & $p$ \\\midrule
@TABLE@
\bottomrule\end{tabular}\end{table}

\subsection{E2: tuned quantum kernels match classical Gaussian controls}\label{sec:e2}
@E2TEXT@

\begin{table}[!htb]\centering\small\setlength{\tabcolsep}{3.5pt}
\caption{E2: every encoding at tuned scale, 10 qubits unless stated, 15 paired folds. Off-diag.\ is the mean off-diagonal entry of the kernel matrix (near 0 or near 1 means it carries little information). Gate counts are per state preparation; Circuits is the count for one training kernel matrix with $N$ rows.}\label{tab:e2}
\begin{tabular}{lccccccc}\toprule
Encoding and kernel & AUC & $\D$ vs RBF [90\% CI] & Off-diag. & Qubits & Depth & 2q gates & Circuits \\\midrule
@T2@
\bottomrule\end{tabular}\end{table}

\subsection{E3: bandwidth, not concentration, breaks the default kernel}
@E3TEXT@

\begin{table}[H]\centering\footnotesize\setlength{\tabcolsep}{3.5pt}
\caption{E3: width sweep on the first $n$ features, 15 paired folds. $\D$ is the quantum kernel minus a tuned RBF on the same features. Last column: mean off-diagonal ZZ kernel entry at $s=1$ and at the tuned $s$. heis-proj needs 3 qubits to form a ring.}\label{tab:e3}
\begin{tabular}{cccccc}\toprule
$n$ & RBF AUC & ZZ, $s{=}1$: $\D$ [90\% CI] & ZZ tuned: $\D$ [90\% CI] & heis-proj: $\D$ [90\% CI] & Off-diag.\ $s{=}1$ / tuned \\\midrule
@T3@
\bottomrule\end{tabular}\end{table}

\subsection{E4: shots cost accuracy; the projected kernel costs far fewer circuits}
@E4TEXT@
\begin{figure}[!tb]\centering
\begin{minipage}[c]{0.47\textwidth}\centering
\includegraphics[width=\linewidth]{../figures/e4_shots.png}
\captionof{figure}{ROC-AUC against shots per circuit (left) and total shots for one training kernel matrix (right), 15 folds. Dashed: exact RBF; dotted: each kernel's exact AUC; error bars $\pm1$ s.e. over folds.}\label{fig:shots}
\end{minipage}\hfill
\begin{minipage}[c]{0.5\textwidth}\centering\footnotesize\setlength{\tabcolsep}{3pt}
\captionof{table}{E4: finite shots, 10 qubits, 15 paired folds, each arm tuned under its own noise. $\D$ is against the same kernel computed exactly (zz-fid @ZZEX@, heis-proj @HPEX@). ``Equal total'' rows match the total shot budget of the other kernel at 1000 shots.}\label{tab:e4}
\begin{tabular}{llccc}\toprule
Kernel & Shots per circuit & AUC & $\D$ vs own exact [90\% CI] & Scale \\\midrule
@T4@
\bottomrule\end{tabular}
\end{minipage}
\end{figure}

\subsection{E6, robustness and the prediction record}
@E6TEXT@


\section{What we learned}
@LEARN@

\section{AI use and who did what}
@AI@

@WHO@

\begin{multicols}{2}\begin{thebibliography}{99}
\bibitem{bock2004} R.\,K.~Bock et al., \emph{Nucl.\ Instr.\ Meth.\ A} 516, 511--528 (2004).
\bibitem{pmlb} J.\,D.~Romano et al., PMLB v1.0, \emph{Bioinformatics} 38, 878--880 (2021).
\bibitem{havlicek2019} V.~Havl\'{i}\v{c}ek et al., \emph{Nature} 567, 209--212 (2019).
\bibitem{huang2021} H.-Y.~Huang et al., \emph{Nat.\ Commun.} 12, 2631 (2021).
\bibitem{bowles2024} J.~Bowles, S.~Ahmed, M.~Schuld, arXiv:2403.07059 (2024).
\bibitem{yu2026} Yu et al., arXiv:2607.01197 (2026).
\bibitem{hubregtsen2021} T.~Hubregtsen et al., arXiv:2105.02276 (2021).
\bibitem{schuld2017} M.~Schuld, M.~Fingerhuth, F.~Petruccione, \emph{EPL} 119, 60002 (2017).
\bibitem{nadeau2003} C.~Nadeau, Y.~Bengio, \emph{Mach.\ Learn.} 52, 239--281 (2003).
\bibitem{durch2023} Team Durchmusterung, QHack 2023, 2nd place.
\end{thebibliography}\end{multicols}
\end{document}
"""

E1D = ci("e1.d.heisproj_vs_rbf")
E1TEXT = (
    f"Table~\\ref{{tab:e1}} compares the five models on the same 15 folds. heis-proj and the tuned RBF SVM differ "
    f"by {E1D}: the whole interval lies inside $\\pm0.02$, so the two are equivalent, and the data support that verdict down to a margin "
    f"of $\\pm0.015$. The quantum kernel is not better where false alarms are rare either. Its partial AUC differs by "
    f"{ci('e1.d.pauc_heisproj_vs_rbf')}, and at a false-positive rate of 0.05 it detects {v('e1.tpr05.heisproj'):.3f} of gamma "
    f"events against {v('e1.tpr05.rbf'):.3f} for RBF. This tests, and does not support on MAGIC, the claim of Yu et al.~\\cite{{yu2026}} "
    f"that quantum kernels reduce false positives. The VQC trails heis-proj by {abs(v('e1.d.vqc_vs_heisproj')):.3f} at one fixed "
    f"setting; it was not given the kernels' tuning budget, so this gap is descriptive.\n\n"
    f"\\textbf{{Caveats on the estimate.}} heis-proj's scale $t$ sat at the bottom edge of its grid in all 15 folds after the one allowed "
    f"shift, so it may be slightly under-tuned; on the first grid it was significantly worse ({ci('e1.d.heisproj_grid1_vs_rbf')}). Two "
    f"other fixed random rotation draws of the encoding moved its AUC by {ci('e2.d.heisproj_rot99_vs_default', 3)} and "
    f"{ci('e2.d.heisproj_rot7_vs_default', 3)} (5 folds each), about the size of the headline interval's half-width.")
E2TEXT = (
    f"\\textbf{{Ablations.}} Table~\\ref{{tab:e2}} changes one design choice at a time, each with its own tuned scale. No change of "
    f"entanglement, 10-qubit encoding or kernel type moves AUC by more than 0.01 (point estimates). Removing the entangling gates never "
    f"hurt: the unentangled ZZ map was slightly ahead of the entangled one, {ci('e2.d.z-only_vs_zzfid')}, not claimed as significant. The "
    f"4-qubit amplitude kernel is lower and is exactly a degree-2 polynomial kernel: the two agree to within 0.00011 AUC on every fold."
    f"\n\n"
    f"\\textbf{{Classical controls.}} Why does tuning erase every difference? Close to any data point, a fidelity kernel decays like a "
    f"Gaussian whose shape is set by how fast the quantum state turns as each feature moves. For angle encoding this is exact: "
    f"$K=\\prod_i\\cos^2(s\\,d_i/2)\\approx\\exp(-s^2\\lVert d\\rVert^2/4)$ for small differences $d=x-x'$, an RBF kernel with "
    f"$\\gamma=s^2/4$. For the entangled circuits we read that shape once from the circuit and gave it to an ordinary RBF kernel, "
    f"which then needs no circuit. For ZZ, an RBF with the circuit's quantum Fisher metric matches the quantum kernel: control minus "
    f"quantum {ci('ctl.d.fisher_vs_zzfid')}. For the Heisenberg kernel at small scale ($t\\le0.05$), an RBF on a fixed linear projection "
    f"$Ax$, with $A$ the Jacobian of the circuit's 30 Pauli features, matches it: {ci('ctl.d.heislin_vs_heisproj_t005')} at $t=0.05$. "
    f"At the headline $t=0.1$ the classical control is slightly better ({ci('ctl.d.heislin_vs_heisproj_t01')}). Kernel matrices "
    f"were compared directly for the angle and ZZ kernels; for the Heisenberg kernel only AUC was compared. In the VQC, removing "
    f"entanglement helped ({ci('e2.d.vqcnone_vs_vqc', 3)}, one seed): the entangled circuit underfits.")
E3TEXT = (
    f"The common explanation for failing quantum kernels is \\emph{{concentration}}: as circuits widen, all kernel values crowd "
    f"together and the SVM sees almost no structure. At the default scale $s=1$ the ZZ kernel does concentrate (Table~\\ref{{tab:e3}}): "
    f"its mean off-diagonal value falls from {v('e3.offdiag.zz-fid_s=1.n2'):.2f} at 2 qubits to {v('e3.offdiag.zz-fid_s=1.n10'):.4f} at 10. "
    f"But it already loses {abs(v('e3.d.zz-fid_s=1_vs_rbf.n2')):.2f} AUC at 2 qubits, where it is not concentrated, so concentration "
    f"cannot be the cause. The cause is bandwidth: at $s=1$ the pair phase $2(\\pi-x_p)(\\pi-x_q)$ reaches $2\\pi^2$ on inputs in "
    f"$[0,\\pi]$, so similarity wraps around and the kernel is far too narrow. With $s$ tuned, ZZ stays within 0.01 of RBF at every "
    f"width from 2 to 10 qubits.")
E4TEXT = (
    f"On hardware, each kernel value is estimated from a finite number of measurement shots. Tuned under that noise and compared with "
    f"its own exact version (Table~\\ref{{tab:e4}}, Fig.~\\ref{{fig:shots}}), the ZZ fidelity kernel loses "
    f"{ci('e4.zz-fid.1000.d_exact', 3)} AUC at 1000 shots per circuit and heis-proj loses {ci('e4.heis-proj.1000.d_exact', 3)}. A "
    f"post-hoc check shows why: at 1000 shots only about 16 of the 800 directions of the kernel matrix rise above the noise, so tuning "
    f"retreats to a coarser kernel.\n\n"
    f"\\textbf{{Cost.}} One training kernel matrix for $N=800$ rows needs 319{{,}}600 fidelity circuits but only 2{{,}}400 projected "
    f"circuits, about 133 times fewer. At equal total shots the projected kernel is 0.03 to 0.04 AUC better (simulated, assuming "
    f"independent Pauli estimates). This gain holds only among quantum kernels: exact RBF needs no shots and beats both.\n\n"
    f"\\textbf{{A trained embedding.}} Training the rotation angles of the ZZ map to maximise kernel-target alignment~"
    f"\\cite{{hubregtsen2021}} raised alignment from {v('e4.trained.align_before'):.4f} to {v('e4.trained.align_after'):.4f} but "
    f"changed AUC by only {ci('e4.trained.d_fixed')} (5 folds, 30 steps).")
E6TEXT = (
    "\\textbf{E6.} Spectral clustering on each kernel matrix gave an adjusted Rand index near 0 for every kernel, quantum or classical, "
    "and for $k$-means: on MAGIC the classes do not form clusters, so this experiment is uninformative. \\textbf{Re-split.} Before "
    "freezing the results we re-partitioned the same 1000 rows with a new seed (2029, 5 folds); 0 of 20 conclusions changed under "
    "criteria fixed beforehand. This guards against a lucky split but does not replicate on new rows. \\textbf{Predictions.} Of the 74 "
    "predictions, scored strictly (a ``within $\\pm X$'' claim counts only if its whole interval lies inside $\\pm X$), 36 were "
    "confirmed, 21 refuted, 13 inconclusive and 4 uninformative (45, 21, 4 and 4 under a looser point-estimate rule). Predictions "
    "classified as blind before E1 were confirmed less often (8 of 19) than those already informed by pilot data (6 of 9).")
LEARN = (
    "\\begin{itemize}\\setlength{\\itemsep}{2pt}\\setlength{\\parskip}{0pt}\n"
    "\\item \\textbf{Where quantum helps:} not in accuracy. Among quantum kernels, the projected design needs about 133 times fewer "
    "training circuits than the fidelity kernel and does better at equal total shots; exact RBF still needs none.\n"
    "\\item \\textbf{Where it struggles:} at the default input scale (ZZ at $s=1$ is 0.168 below tuned ZZ) and under finite shots "
    "(about 0.03 at 1000 shots per circuit). A small VQC at one fixed setting is 0.12 behind.\n"
    "\\item \\textbf{Why:} at the tuned scale each quantum kernel is matched by a classical Gaussian kernel whose shape is read from the "
    "circuit. Bandwidth decided accuracy; entanglement improved no kernel and slowed VQC training.\n"
    "\\item \\textbf{Limits:} one dataset and 1000 rows, with no replication on new rows; simulation only, with no gate noise; some "
    "small-scale results are bounded by a grid edge; with a few dozen 90\\% intervals, some exclude 0 by chance; the VQC and the "
    "trained kernel are small arms. Nothing here speaks for larger data, real hardware or other circuit families.\n"
    "\\end{itemize}")
AI = (
    "Two AI systems were used, both Claude by Anthropic. \\textbf{Build agent:} an AI agent (Claude Opus 5.5 and Sonnet 5.5) working in "
    "an agentic coding environment under a written step-by-step protocol. It wrote all the code, ran every experiment and drafted "
    "every document, including this report. Under the protocol it made the final build decisions; the dataset was a joint decision "
    "that waited for the team member's input. \\textbf{Outside reviewer:} a second AI agent (Claude) in a separate conversation, not a "
    "human expert. It reviewed every step, proposed controls and checks, and wrote predictions that were scored alongside the build "
    "agent's. The build agent accepted or declined each comment with evidence, and every comment and decision is logged in the "
    "project repository. An independent AI audit of a fresh copy of the repository before submission found no blocking problems.")
WHO = (
    "\\textbf{Who did what.} Kareem Abdellatif, the sole team member and only human involved, commissioned and approved the "
    "build protocol, set the direction of the headline comparison (one classical and one 10-qubit model), supplied the papers that shaped the headline model and the "
    "false-positive test~\\cite{bowles2024,yu2026}, gave the "
    "dataset input, relayed the reviews between the two agents, ran the setup and timing on the judging laptop, approves the final "
    "claims and wording, and presents the work.")

def latex_to_plain(s):
    s = re.sub(r"\\fontsize\{[^}]*\}\{[^}]*\}", "", s)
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
