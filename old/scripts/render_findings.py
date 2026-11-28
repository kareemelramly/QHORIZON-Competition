"""Render FINDINGS.md from report/FINDINGS.tmpl.md and results/findings_numbers.csv.
Placeholders: {{key:fmt}} value; {{key|ci:fmt}} "[lo, hi]"; {{key|full:fmt}} "value [lo, hi]"; {{TALLY}} verdict counts
of the scoreboard (rows of the table under '## 4.' whose last-but-one column is the verdict).
    python scripts/render_findings.py [--check]   (--check: fail if FINDINGS.md differs from a fresh render)"""
import os, re, sys
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = pd.read_csv(os.path.join(ROOT, "results", "findings_numbers.csv")).set_index("key")
def num(v, fmt):
    s = format(v, fmt)
    return s.replace("-", "−")
def sub(m):
    key, mode, fmt = m.group(1), m.group(2), m.group(3) or ".4f"
    if key not in N.index: raise KeyError(f"FINDINGS placeholder {key} not in results/findings_numbers.csv")
    r = N.loc[key]
    if mode == "ci": return f"[{num(r.lo, fmt)}, {num(r.hi, fmt)}]"
    if mode == "full": return f"{num(r.value, fmt)} [{num(r.lo, fmt)}, {num(r.hi, fmt)}]"
    return num(r.value, fmt)
def render():
    t = open(os.path.join(ROOT, "report", "FINDINGS.tmpl.md"), encoding="utf-8").read()
    sp = os.path.join(ROOT, "results", "s11_stability.csv")
    if "{{STABILITY_TABLE}}" in t:
        S = pd.read_csv(sp)
        lines = ["| Check | Kind | Δ, 15 folds [90% CI] | Δ, seed 2029, 5 folds [90% CI] | Flip? |", "|---|---|---|---|---|"]
        for _, r in S.iterrows():
            lines.append(f"| {r.check} | {r.kind} | {num(r.d15, '+.4f')} [{num(r.lo15, '+.4f')}, {num(r.hi15, '+.4f')}] | {num(r.d2029, '+.4f')} [{num(r.lo2029, '+.4f')}, {num(r.hi2029, '+.4f')}] | {'**yes**' if r.flip else 'no'} |")
        t = t.replace("{{STABILITY_TABLE}}", "\n".join(lines)).replace("{{N_FLIPS}}", str(int(S.flip.sum()))).replace("{{STABILITY_VERDICT}}", "Confirmed" if S.flip.sum() == 0 else "Refuted").replace("{{N_CHECKS}}", str(len(S)))
    t = t.replace("{{TALLY}}", "@@TALLY@@")
    t = re.sub(r"\{\{([A-Za-z0-9_.()=\-]+)(?:\|(ci|full))?(?::([^}]+))?\}\}", sub, t)
    sec = t.split("## 4.")[1].split("\n## ")[0]
    verdicts = [ln.split("|")[-3].strip().split(" ")[0].strip("*") for ln in sec.splitlines() if ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---")]
    tally = pd.Series(verdicts).value_counts()
    t = t.replace("@@TALLY@@", ", ".join(f"{k} {v}" for k, v in tally.items()) + f" (total {len(verdicts)})")
    return t
if __name__ == "__main__":
    out = render(); fp = os.path.join(ROOT, "FINDINGS.md")
    if "--check" in sys.argv:
        sys.exit(0 if open(fp, encoding="utf-8").read() == out else 1)
    open(fp, "w", encoding="utf-8").write(out); print("FINDINGS.md rendered")
