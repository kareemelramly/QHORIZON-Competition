"""Report acceptance (Step 13): <= 4 pages, body text >= 10.5 pt, every number traced."""
import os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "report", "report.pdf")

def test_pages_and_body_size():
    pdfplumber = pytest.importorskip("pdfplumber")
    with pdfplumber.open(PDF) as pdf:
        assert len(pdf.pages) <= 4
        sizes = [round(c["size"], 1) for p in pdf.pages for c in p.chars]
    body = max(set(sizes), key=sizes.count)
    assert body >= 10.5

def test_numbers_traced():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "check_report_numbers.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
