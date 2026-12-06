"""Compute Gaia (E)DR3 extinction coefficients k_m = A_m/A0 from the official DPAC/Babusiaux
coefficient file (https://www.cosmos.esa.int/web/gaia/edr3-extinction-law), then derive
A_BP/A_RP and E(BP-RP)/A_G for small A0 at a few intrinsic colours/Teff. Output scratch/kb07_ext_out.txt."""
import io, re, zipfile, requests, pandas as pd, numpy as np
out = open("scratch/kb07_ext_out.txt", "w")
riello = open(r"C:/Users/wmull/.kiro/sessions/0b87d9f6c1f037e0/sess_c579cce7-fd7c-4a22-94ed-a4849fd77f07/tool-outputs/web_fetch-toolu_bdrk_01GuFdMzJtcaT6oKBWE6QXsD.txt", encoding="utf-8").read()
for m in re.finditer(r"[^.]{0,250}(3\.5\s*×\s*2\.1|3\.5×2\.1|3\.5 x 2\.1|2\.1\s*arcsec|3\.5\s*arcsec)[^.]{0,250}", riello):
    out.write("RIELLO: " + m.group(0).replace("\n", " ") + "\n")
html = requests.get("https://www.cosmos.esa.int/web/gaia/edr3-extinction-law", timeout=60).text
links = re.findall(r'href="([^"]+\.(?:zip|csv|ecsv|txt))"', html)
out.write(f"links {links}\n")
for l in links:
    url = l if l.startswith("http") else "https://www.cosmos.esa.int" + l
    r = requests.get(url, timeout=120)
    out.write(f"{url} {r.status_code} {len(r.content)}\n")
    if url.endswith(".zip"):
        z = zipfile.ZipFile(io.BytesIO(r.content))
        for n in z.namelist():
            out.write(f"  member {n}\n")
            if n.endswith((".csv", ".txt", ".ecsv", ".dat")):
                txt = z.read(n).decode(errors="ignore")
                out.write(txt[:3000] + "\n")
                open("data/kb07_" + n.split("/")[-1], "w").write(txt)
out.close()
print("DONE")
