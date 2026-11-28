"""Every number in the report body traces to FINDINGS.md / DATASET_SELECTION.md / README.md text or to a value in results/.
    python scripts/check_report_numbers.py      (exit 1 and list on failure)"""
import glob, json, os, re, sys
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
txt = open(os.path.join(ROOT, "report", "report_text.txt"), encoding="utf8").read().split("References")[0]
corpus = " ".join(open(os.path.join(ROOT, f), encoding="utf8").read() for f in ("FINDINGS.md", "DATASET_SELECTION.md", "README.md", "PROJECT_BRIEF.md", "requirements.txt", "results/step02_dev_summary.csv"))
corpus = corpus.replace("−", "-")
vals = []
SUMMARY = ["findings_numbers", "e1_summary", "e2_summary", "e3_summary", "e3_concentration", "e4_shots_summary", "e6_summary", "s11_stability"]
for f in [os.path.join(ROOT, "results", n + ".csv") for n in SUMMARY]:
    try: vals += [float(x) for x in pd.read_csv(f).select_dtypes("number").to_numpy().ravel() if x == x]
    except Exception: pass
def walk(o):
    if isinstance(o, dict): [walk(x) for x in o.values()]
    elif isinstance(o, list): [walk(x) for x in o]
    elif isinstance(o, (int, float)): vals.append(float(o))
for f in [os.path.join(ROOT, "results", n) for n in ("e1_paired.json", "e4_accounting.json", "e4_trainable_summary.json")]: walk(json.load(open(f)))
bad = []
for tok in set(re.findall(r"\d[\d,]*\.?\d*", txt.replace("−", "-"))):
    t = tok.rstrip(".,")
    if not t or re.fullmatch(r"(19|20)\d\d", t) or (t.isdigit() and int(t) <= 12): continue
    if re.search(r"(?<![\d.])" + re.escape(t) + r"(?![\d])", corpus): continue
    x = float(t.replace(",", "")); dec = len(t.split(".")[1]) if "." in t else 0
    if any(round(abs(v), dec) == x for v in vals): continue
    bad.append(t)
print("untraced:", sorted(bad) if bad else "none"); sys.exit(1 if bad else 0)
