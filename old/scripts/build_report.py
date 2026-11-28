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
Do quantum kernels on 10 simulated qubits learn anything that a tuned classical model misses? On the MAGIC gamma-ray telescope data, with 15 paired train--test splits and corrected 90\% intervals, the best quantum model (a Heisenberg-encoded projected kernel) ties a tuned RBF support vector machine: $\D$ROC-AUC $=$ @E1D@. Classical Gaussian kernels built from each circuit's geometry reproduce the quantum kernels, which explains the tie. Quantum kernels lose at their default input scale and under finite shots; their one advantage is cost, among quantum kernels only.
\end{abstract}

\section{Question and dataset}
\textbf{Question.} Can a quantum model learn to classify real data as well as a tuned classical model, and when is it worth it? We build quantum kernels and a variational quantum classifier (VQC) on 10 simulated qubits, compare them with classical models under one shared protocol, and test \emph{why} the results come out as they do. Every experiment tests predictions written before its result and includes a classical control, adding the error bars and significance tests that earlier QSVM comparisons lacked~\cite{durch2023}. Table~\ref{tab:overview} lists the questions and answers. Throughout, the score is ROC-AUC (1 is perfect, 0.5 is chance) and $\D$ is a paired difference in ROC-AUC with its 90\% confidence interval in brackets.

\textbf{Dataset.} MAGIC Gamma Telescope (UCI 159)~\cite{bock2004}, obtained through PMLB~\cite{pmlb} with a hash check on every load: 19{,}020 simulated air-shower images, 10 numeric features, gamma rays (signal) against hadron background. \emph{Why this dataset:} its 10 features map onto 10 qubits with nothing compressed away, which also allows a width sweep from 2 to 10 qubits; and among seven screened public datasets it showed the largest quantum-versus-classical gap in a pre-registered test (score 93 against 81 for SAheart and 70 for Phoneme; $t=-5.31$). All experiments use one fixed sample of 1000 rows (seed 2026), kept apart from the 1000 development rows used for the choices in Section~2.

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{The study at a glance.}\label{tab:overview}
\begin{tabular}{p{0.07\textwidth}p{0.38\textwidth}p{0.49\textwidth}}\toprule
 & Question & Answer \\\midrule
E1 & Does the best 10-qubit kernel beat a tuned RBF SVM? & No. They are equivalent: $\D$ @E1D@. The VQC trails RBF by 0.125. \\
E2 & Do entanglement, encoding or kernel type matter once the input scale is tuned? & No. All 10-qubit variants lie within 0.01; classical Gaussian controls match the quantum kernels. \\
E3 & Does concentration in wider circuits explain why the default kernel fails? & No. The default ZZ kernel already loses 0.13 at 2 qubits; the cause is its bandwidth. \\
E4 & Do finite shots or a trained embedding change the picture? & Shots cost about 0.03 at 1000 per circuit; training gives no gain; the projected kernel needs 133$\times$ fewer circuits. \\
E6 & Do quantum kernel matrices separate the classes without labels? & Uninformative: no kernel, classical or quantum, clusters the classes. \\ \bottomrule
\end{tabular}\end{table}

\section{Approach: the quantum model and why it is built this way}
\textbf{How a quantum kernel classifies.} A circuit $U(x)$ writes a data point $x$ into a 10-qubit state $|\psi(x)\rangle$. A kernel turns two states into a similarity, and a standard support vector machine (SVM) learns from the matrix of similarities. The \emph{fidelity} kernel $K(x,x')=|\langle\psi(x)|\psi(x')\rangle|^2$ is the probability of reading all zeros after running $U(x)$ and then $U(x')^\dagger$ (``compute-uncompute''). The \emph{projected} kernel~\cite{huang2021} instead measures $\langle X\rangle,\langle Y\rangle,\langle Z\rangle$ on each qubit, 30 numbers per point, and applies an ordinary Gaussian kernel to them.

\textbf{Design choices and the reasons for them.}
\begin{itemize}\setlength{\itemsep}{1pt}\setlength{\parskip}{0pt}
\item \emph{Encoding: Heisenberg ring}~\cite{bowles2024}, 10 qubits, 3 layers. Neighbouring qubits are coupled in a ring by gates $\exp(-i\theta(XX+YY+ZZ))$ with $\theta=(t/3)x_j$. Because $XX+YY+ZZ=2\,\mathrm{SWAP}-I$, each gate is, up to a phase, $\cos(2\theta)I-i\sin(2\theta)\,\mathrm{SWAP}$: \emph{each feature sets how strongly two neighbours swap their states}. The ring gives every one of the 10 features its own coupling and entangles all qubits. We chose it because it was the best of five candidates (angle, ZZ and Heisenberg encodings with fidelity or projected kernels) on the development rows, under a selection rule written in advance, and because it is the encoding the main benchmark study found strongest~\cite{bowles2024}.
\item \emph{Readout: projected kernel.} It needs $3N$ circuits for $N$ training points instead of $N(N-1)/2$, and it avoids comparing whole 10-qubit states, whose overlaps shrink as circuits widen. For fidelity kernels we use compute-uncompute, the only overlap circuit that fits 10 features on 10 qubits (a swap test would need $2n+1$ qubits).
\item \emph{Input scale tuned like a bandwidth.} Features are rescaled to $[0,\pi]$ so they act as rotation angles, then multiplied by a scale ($t$ or $s$) chosen by cross-validation, exactly as the RBF bandwidth $\gamma$ is. Without this, a quantum kernel is far too narrow (Section~3.3).
\item \emph{Training: a convex SVM.} The SVM on a fixed kernel reaches the global optimum, so every model is judged on its kernel, not on optimiser luck. Its $C$ and the scale are tuned by an inner 5-fold cross-validation on the training rows only.
\item \emph{VQC, for comparison:} angle encoding, two layers of rotations and entangling gates, readout from every qubit, 71 trained parameters, Adam (learning rate 0.01, batch 32, 5 epochs), one fixed setting because each training run is costly.
\end{itemize}
\textbf{Also tested:} the ZZ feature map~\cite{havlicek2019} (multiplies pairs of features), angle encoding (one rotation per qubit) and amplitude encoding~\cite{schuld2017} (4 qubits); classically, a tuned RBF SVM, logistic regression and $k$-nearest neighbours.

\textbf{Fair comparison.}
\begin{itemize}\setlength{\itemsep}{1pt}\setlength{\parskip}{0pt}
\item \emph{Same data, same splits:} 5-fold stratified cross-validation repeated with seeds 2026--2028 gives 15 outer folds, identical for every model, so differences are paired fold by fold.
\item \emph{Same tuning rules:} every hyperparameter is chosen on training rows only; preprocessing (median imputation, quantile transform, rescaling) is also fitted on training rows only. A parameter chosen at its grid edge in most folds triggers one recorded grid shift.
\item \emph{Honest statistics:} folds share training rows, so a plain $t$-test is overconfident; we use 90\% Nadeau--Bengio corrected intervals~\cite{nadeau2003}. Two models are \emph{equivalent} when the whole interval lies inside $\pm0.02$ AUC (a margin set after a pilot, so we also report the smallest margin the data support).
\end{itemize}

\section{Results}
\subsection{E1: the best quantum kernel ties a tuned RBF SVM}
@E1TEXT@

\begin{table}[H]\centering\small\setlength{\tabcolsep}{4pt}
\caption{E1 on 15 paired outer folds. sd is over folds; $p$ is the corrected resampled $t$-test~\cite{nadeau2003}. Only heis-proj versus RBF is the pre-registered headline test; the other rows are for reference and their $p$-values are descriptive.}\label{tab:e1}
\begin{tabular}{lccccc}\toprule
Model & ROC-AUC mean $\pm$ sd & pAUC$_{\mathrm{FPR}\le0.1}$ & Bal.\ acc. & $\D$ AUC vs RBF [90\% CI] & $p$ \\\midrule
@TABLE@
\bottomrule\end{tabular}\end{table}

\subsection{E2: once tuned, the design does not matter, and classical twins match}\label{sec:e2}
@E2TEXT@

\begin{table}[!htb]\centering\small\setlength{\tabcolsep}{3.5pt}
\caption{E2: every encoding at tuned scale, 10 qubits unless stated, 15 paired folds. Off-diag.\ is the mean off-diagonal entry of the kernel matrix (near 0 or near 1 means it carries little information). Gate counts are per state preparation; Circuits is the count for one training kernel matrix with $N$ rows.}\label{tab:e2}
\begin{tabular}{lccccccc}\toprule
Encoding and kernel & AUC & $\D$ vs RBF [90\% CI] & Off-diag. & Qubits & Depth & 2q gates & Circuits \\\midrule
@T2@
\bottomrule\end{tabular}\end{table}

\subsection{E3: bandwidth, not concentration, breaks the default kernel}
@E3TEXT@


\subsection{E4: shots cost accuracy; the projected kernel costs far fewer circuits}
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
@E4TEXT@

\subsection{E6, robustness and the prediction record}
@E6TEXT@

\section{What we learned}
@LEARN@

\section{How we used AI tools, and who did what}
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
def B(items): return "\\begin{itemize}\\setlength{\\itemsep}{1pt}\\setlength{\\parskip}{0pt}\n" + "\n".join("\\item " + x for x in items) + "\n\\end{itemize}"
E1TEXT = (
    "\\textbf{Finding.} The 10-qubit quantum kernel is statistically indistinguishable from the tuned classical RBF SVM (Table~\\ref{tab:e1}).\n" + B([
    f"\\emph{{Headline:}} heis-proj minus RBF is {E1D} ($p=0.50$): the whole interval lies inside $\\pm0.02$, so the two are equivalent, and the data support that verdict down to a margin of $\\pm0.015$.",
    f"\\emph{{Rare false alarms:}} partial AUC differs by {ci('e1.d.pauc_heisproj_vs_rbf')}; at a false-positive rate of 0.05 the quantum kernel detects {v('e1.tpr05.heisproj'):.3f} of gamma events against {v('e1.tpr05.rbf'):.3f} for RBF. On MAGIC this does not support the claim that quantum kernels reduce false positives~\\cite{{yu2026}}.",
    f"\\emph{{VQC:}} it trails heis-proj by {abs(v('e1.d.vqc_vs_heisproj')):.3f} at one fixed setting; it did not get the kernels' tuning budget, so this gap is descriptive.",
    f"\\emph{{Caveats:}} heis-proj's scale $t$ sat at the bottom edge of its grid in all 15 folds after the one allowed shift (on the first grid it was worse, {ci('e1.d.heisproj_grid1_vs_rbf')}); two other random rotation draws of the encoding moved its AUC by {ci('e2.d.heisproj_rot99_vs_default', 3)} and {ci('e2.d.heisproj_rot7_vs_default', 3)} (5 folds each), about the headline interval's half-width."]))
E2TEXT = (
    "\\textbf{Finding.} With the scale tuned, changing entanglement, encoding or kernel type changes almost nothing, because each quantum kernel behaves like a classical Gaussian kernel.\n" + B([
    f"\\emph{{Ablations}} (Table~\\ref{{tab:e2}}, one change at a time): no 10-qubit variant moves AUC by more than 0.01 (point estimates). Removing all entangling gates never hurt: the unentangled ZZ map was slightly ahead, {ci('e2.d.z-only_vs_zzfid')}, not claimed as significant. The 4-qubit amplitude kernel is lower and equals a degree-2 polynomial kernel to within 0.00011 AUC on every fold.",
    "\\emph{Why:} close to any point, a fidelity kernel decays like a Gaussian whose shape is set by how fast the state turns as each feature moves. For angle encoding this is exact at small differences $d=x-x'$: $K=\\prod_i\\cos^2(s\\,d_i/2)\\approx\\exp(-s^2\\lVert d\\rVert^2/4)$, an RBF kernel with $\\gamma=s^2/4$.",
    f"\\emph{{Classical twins:}} for the entangled circuits we read that shape once from the circuit and gave it to an ordinary RBF kernel, which then needs no circuit. ZZ is matched by an RBF with its quantum Fisher metric (twin minus quantum {ci('ctl.d.fisher_vs_zzfid')}); the Heisenberg kernel at small scale by an RBF on a fixed linear projection $Ax$, $A$ the Jacobian of its 30 Pauli features ({ci('ctl.d.heislin_vs_heisproj_t005')} at $t=0.05$). At the headline $t=0.1$ the twin is slightly better ({ci('ctl.d.heislin_vs_heisproj_t01')}). Kernel matrices were compared directly for the angle and ZZ kernels; for the Heisenberg kernel, only AUC.",
    f"\\emph{{VQC:}} removing its entanglement helped ({ci('e2.d.vqcnone_vs_vqc', 3)}, one seed): the entangled circuit underfits."]))
E3TEXT = (
    "\\textbf{Finding.} The default ZZ kernel fails because its bandwidth is wrong, not because wide circuits concentrate. We repeated E1 on the first $n$ features, for $n$ = 2, 4, 6, 8 and 10.\n" + B([
    f"\\emph{{The usual story:}} wider circuits make kernel values crowd together (\\emph{{concentration}}). At $s=1$ ZZ does concentrate: its mean off-diagonal value falls from {v('e3.offdiag.zz-fid_s=1.n2'):.2f} at 2 qubits to {v('e3.offdiag.zz-fid_s=1.n10'):.4f} at 10.",
    f"\\emph{{The test:}} it already loses {abs(v('e3.d.zz-fid_s=1_vs_rbf.n2')):.2f} AUC at 2 qubits, where it is not concentrated, so concentration cannot be the cause. At $s=1$ the pair phase $2(\\pi-x_p)(\\pi-x_q)$ reaches $2\\pi^2$ on inputs in $[0,\\pi]$: similarity wraps around and the kernel is far too narrow.",
    "\\emph{The fix:} with $s$ tuned, ZZ stays within 0.01 of RBF at every width from 2 to 10 qubits, and heis-proj does too from 4 to 10 qubits (it needs at least 3 to form a ring)."]))
E4TEXT = (
    "\\textbf{Finding.} Estimating kernels from finite measurement shots, as hardware must, costs about 0.03 AUC; the projected kernel is far cheaper to run (Table~\\ref{tab:e4}, Fig.~\\ref{fig:shots}).\n" + B([
    f"\\emph{{Shots:}} tuned under shot noise and compared with its own exact version, ZZ fidelity loses {ci('e4.zz-fid.1000.d_exact', 3)} at 1000 shots per circuit and heis-proj {ci('e4.heis-proj.1000.d_exact', 3)}. A post-hoc check shows why: only about 16 of the 800 directions of the kernel matrix rise above the noise, so tuning retreats to a coarser kernel.",
    "\\emph{Cost:} one training kernel matrix for $N=800$ rows needs 319{,}600 fidelity circuits but 2{,}400 projected circuits, about 133 times fewer; at equal total shots the projected kernel is 0.03 to 0.04 AUC better (simulated, independent Pauli estimates). This gain holds only among quantum kernels: exact RBF needs no shots and beats both.",
    f"\\emph{{Trained embedding:}} training the ZZ map's rotation angles for kernel-target alignment~\\cite{{hubregtsen2021}} raised alignment from {v('e4.trained.align_before'):.4f} to {v('e4.trained.align_after'):.4f} but changed AUC by only {ci('e4.trained.d_fixed')} (5 folds, 30 steps)."]))
E6TEXT = B([
    "\\emph{E6, clustering:} spectral clustering on each kernel matrix gave an adjusted Rand index near 0 for every kernel, quantum or classical, and for $k$-means: the classes do not form clusters, so this test is uninformative on MAGIC.",
    "\\emph{Re-split:} before freezing the results we re-partitioned the same rows with a new seed (2029, 5 folds); 0 of 20 conclusions changed under criteria fixed beforehand. This guards against a lucky split but is not a replication on new rows.",
    "\\emph{Predictions:} of 74, scored strictly (a ``within $\\pm X$'' claim counts only if its whole interval lies inside $\\pm X$), 36 were confirmed, 21 refuted, 13 inconclusive and 4 uninformative. Blind predictions were confirmed less often (8 of 19) than those informed by pilot data (6 of 9)."])
LEARN = B([
    "\\textbf{Where quantum helps:} not in accuracy. Among quantum kernels, the projected design needs about 133 times fewer training circuits than the fidelity kernel and does better at equal total shots; exact RBF still needs none.",
    "\\textbf{Where it struggles:} at the default input scale (ZZ at $s=1$ is 0.168 below tuned ZZ) and under finite shots (about 0.03 at 1000 shots per circuit). A small VQC at one fixed setting is 0.12 behind.",
    "\\textbf{Why:} at the tuned scale each quantum kernel is matched by a classical Gaussian kernel whose shape is read from the circuit. Bandwidth decided accuracy; entanglement improved no kernel and slowed VQC training.",
    "\\textbf{Limits:} one dataset and 1000 rows, with no replication on new rows; simulation only, with no gate noise; some small-scale results are bounded by a grid edge; with dozens of 90\\% intervals, some exclude 0 by chance; the VQC and trained kernel are small arms."])
AI = B([
    "\\textbf{Build agent:} an AI agent (Claude Opus 5.5 and Sonnet 5.5, Anthropic) under a written step-by-step protocol. It wrote all the code, ran every experiment and drafted every document, including this report, and made the final build decisions; the dataset was chosen jointly with the team member.",
    "\\textbf{Outside reviewer:} a second AI agent (Claude) in a separate conversation, not a human expert. It reviewed every step, proposed controls and checks, and wrote predictions scored alongside the build agent's. Each comment was accepted or declined with evidence, and all are logged in the project's development record. An independent AI audit of a fresh copy of the code before submission found no blocking problems.",
    "\\textbf{Code and sources:} all code was written for this project (no third-party code copied); methods are cited; libraries: PennyLane 0.45.1, scikit-learn 1.9.1, NumPy, SciPy, pandas."])
WHO = (
    "\\textbf{Who did what.} Kareem Abdellatif, the sole team member and only human involved, commissioned and approved the protocol, set the headline comparison (one classical and one 10-qubit model), supplied the papers behind the headline model and the false-positive test~\\cite{bowles2024,yu2026}, gave the dataset input, relayed reviews between the agents, ran the judging-laptop checks, approves the final wording and presents the work.")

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
