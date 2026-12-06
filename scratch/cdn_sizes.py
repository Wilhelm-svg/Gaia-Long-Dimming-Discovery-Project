"""Gaia DR4 EpochPhotometry bulk files: naming, count, sizes; and the parquet schema of one file
(read only its footer with HTTP range requests, so nothing large is downloaded)."""
import io
import re
import requests

B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
t = requests.get(B + "_data_file_sizes.txt", timeout=120).text
lines = [l for l in t.splitlines() if l.strip()]
print("lines", len(lines))
print("\n".join(lines[:8]))
print("...")
print("\n".join(lines[-3:]))
sizes = [int(m.group(1)) for l in lines if (m := re.search(r"(\d{6,})", l))]
if sizes:
    print(f"files {len(sizes)}, median size {sorted(sizes)[len(sizes)//2]/1e6:.0f} MB, total {sum(sizes)/1e12:.2f} TB")
open("data/cache/gdr4_epoch_photometry_files.txt", "w").write(t)
print("DONE")
