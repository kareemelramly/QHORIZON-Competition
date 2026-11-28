"""Write results/MANIFEST.sha256 (sha256 of every results/ file except logs and the manifest), for RECOMPUTE = off.
    python scripts/make_manifest.py [--check]"""
import os, sys, hashlib, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES = os.path.join(ROOT, "results"); MAN = os.path.join(RES, "MANIFEST.sha256")
def files(): return sorted(f for f in glob.glob(os.path.join(RES, "*")) if os.path.isfile(f) and not f.endswith((".log", "MANIFEST.sha256")))
def sha(f): return hashlib.sha256(open(f, "rb").read().replace(b"\r\n", b"\n")).hexdigest()   # LF-normalised (git on Windows)
if "--check" in sys.argv:
    bad = [ln.split("  ")[1] for ln in open(MAN).read().splitlines() if sha(os.path.join(RES, ln.split("  ")[1])) != ln.split("  ")[0]]
    print("manifest OK" if not bad else f"changed: {bad}"); sys.exit(1 if bad else 0)
open(MAN, "w", newline="\n").write("".join(f"{sha(f)}  {os.path.basename(f)}\n" for f in files())); print(len(files()), "files in manifest")
