import pathlib, re
out = open("scratch/kb07_find2_out.txt", "w")
for p in sorted(pathlib.Path("src").rglob("*.py")):
    txt = p.read_text(errors="ignore")
    defs = re.findall(r"^def ([a-zA-Z_0-9]+)\(", txt, re.M)
    out.write(f"{p} {len(txt)} defs={defs[:25]}\n")
import pandas as pd
s = pd.read_parquet("data/cache/schema_tables4.parquet")
out.write(s.to_string()[:6000])
out.close()
