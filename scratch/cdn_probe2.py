"""Bulk-CDN products that ARI lacks or that replace dead services: file layout, size and columns (footer only)."""
import sys
sys.path.insert(0, "src")
import pyarrow.parquet as pq
import requests
from gaia_bulk import HTTPRange

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
for p in ["Astrophysical_parameters/ApHot/", "Astrophysical_parameters/ApXp/", "Astrophysical_parameters/ApEmission/",
          "Science_Alerts/ScienceAlerts/", "Cross_match/"]:
    r = requests.get(BASE + p + "_data_file_sizes.txt", timeout=120)
    print(f"\n== {p}: HTTP {r.status_code}")
    if r.status_code != 200:
        print(requests.get(BASE + p, timeout=60).text[:600])
        continue
    lines = [l for l in r.text.splitlines() if "\t" in l]
    tot = sum(int(l.split("\t")[1]) for l in lines)
    print(f"  {len(lines)} files, {tot / 1e9:.2f} GB; first: {lines[0]}")
    path, size = lines[0].split("\t")
    path = path[2:] if path.startswith("./") else path
    pf = pq.ParquetFile(HTTPRange(BASE + p + path, int(size)))
    print(f"  rows in first file {pf.metadata.num_rows}, row groups {pf.metadata.num_row_groups}")
    print("  columns:", [f.name for f in pf.schema_arrow][:60])
print("DONE")
