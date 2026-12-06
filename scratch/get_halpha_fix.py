import zipfile, requests
from pathlib import Path
out = Path("data/known_issue/APValuesHalpha.zip"); out.parent.mkdir(parents=True, exist_ok=True)
P = "/pub/GAIA_PUBLIC_DATA/Gaia_DR4/gaia-dr4-known-issue-APValuesHalpha.zip"
for URL in ["https://anonftp.cosmos.esa.int" + P, "https://cdn.gea.esac.esa.int/Gaia/gdr4/known_issues/gaia-dr4-known-issue-APValuesHalpha.zip",
            "http://anonftp.cosmos.esa.int" + P]:
    try:
        h = requests.head(URL, timeout=30, allow_redirects=True)
        print(URL, h.status_code, h.headers.get("Content-Length"))
        if h.status_code == 200:
            break
    except Exception as e:
        print(URL, "ERR", str(e)[:100])
print("status", h.status_code, "size MB", int(h.headers.get("Content-Length", 0)) / 1e6)
if int(h.headers.get("Content-Length", 0)) < 2e9 and not out.exists():
    with requests.get(URL, stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(out, "wb") as f:
            for c in r.iter_content(1 << 20):
                f.write(c)
z = zipfile.ZipFile(out)
for i in z.infolist():
    print(i.filename, i.file_size / 1e6, "MB")
first = [i for i in z.infolist() if not i.is_dir()][0]
with z.open(first) as f:
    for _ in range(8):
        print(f.readline()[:300])
print("DONE")
