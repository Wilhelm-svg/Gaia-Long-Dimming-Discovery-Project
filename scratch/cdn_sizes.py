"""Size and file count of DR4 bulk products: python scratch/cdn_sizes.py Folder/Product ..."""
import sys
import requests
BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
for p in sys.argv[1:]:
    try:
        r = requests.get(BASE + p + "/_data_file_sizes.txt", timeout=120)
        lines = [l for l in r.text.splitlines() if "\t" in l]
        tot = sum(int(l.split("\t")[1]) for l in lines)
        print(f"{p}: HTTP {r.status_code}, {len(lines)} files, {tot / 1e9:.3f} GB; first {lines[:1]}", flush=True)
        open(f"data/cache/gdr4_{p.split('/')[-1]}_files.txt", "w").write(r.text)
    except Exception as e:
        print(p, "ERROR", str(e)[:100])
print("DONE")
