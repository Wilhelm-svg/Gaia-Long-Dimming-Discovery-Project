"""Print the parquet schema and row count of the first file of a DR4 bulk product:
python scratch/schema.py Non-single_stars/NssTwoBodyOrbit"""
import sys
sys.path.insert(0, "src")
import pyarrow.parquet as pq
import requests
from gaia_bulk import HTTPRange

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
for p in sys.argv[1:]:
    txt = requests.get(BASE + p + "/_data_file_sizes.txt", timeout=120).text
    path, size = [l for l in txt.splitlines() if "\t" in l][0].split("\t")
    pf = pq.ParquetFile(HTTPRange(BASE + p + "/" + path[2:], int(size)))
    print(f"== {p}: {pf.metadata.num_rows} rows in first file")
    print(", ".join(f"{f.name}:{f.physical_type}" for f in pf.schema))
print("DONE")
