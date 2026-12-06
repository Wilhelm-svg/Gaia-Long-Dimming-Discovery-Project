"""Download arXiv PDFs and grep for identifiers. Usage: python grep_pdf.py <arxiv_id> <term> [term...]"""
import io, sys, requests
sys.stdout.reconfigure(encoding="utf-8")
from pypdf import PdfReader
aid, terms = sys.argv[1], sys.argv[2:]
r = requests.get(f"https://arxiv.org/pdf/{aid}", timeout=120); r.raise_for_status()
txt = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(r.content)).pages)
for t in terms:
    i = txt.find(t)
    print(f"{aid} {t}: {'FOUND' if i >= 0 else 'not found'}")
    while i >= 0:
        print("   ...", " ".join(txt[max(0, i - 150):i + 250].split()))
        i = txt.find(t, i + 1)
print("DONE")
