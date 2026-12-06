"""Dump PDF text to a UTF-8 .txt file next to it."""
import sys

import pypdf

src = sys.argv[1]
text = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(src).pages)
with open(src[:-4] + ".txt", "w", encoding="utf-8") as f:
    f.write(text)
