"""Sky Patrol V3: which text formats does the star light-curve endpoint serve?"""
import requests

B = "https://asassn-v3.ifa.hawaii.edu"
LC = ("/v3/stars/134067267/lc?aperture=default&band=all&cols=lean&coverage=available&error_model=legacy"
      "&exclude_quality=0&fields=all&rows=all&format=")
for f in ["csv", "json", "tsv", "ecsv", "votable"]:
    x = requests.get(B + LC + f, timeout=120)
    print(f, x.status_code, x.headers.get("content-type"), len(x.content))
    print(x.text[:700].replace("\n", " | "))
print("DONE")
