"""Route to the online Galactic Wolf-Rayet catalogue (Rosslowe & Crowther; pacrowther.staff.shef.ac.uk/WRcat),
whose HTTPS certificate does not cover the host name. Try plain HTTP (public, read-only catalogue data) and
the Wayback Machine copy; save whatever answers to data/cache/wrcat_*.html for parsing."""
import requests

URLS = ["http://pacrowther.staff.shef.ac.uk/WRcat/index.php",
        "http://pacrowther.staff.shef.ac.uk/WRcat/",
        "https://web.archive.org/web/2026/http://pacrowther.staff.shef.ac.uk/WRcat/index.php",
        "https://web.archive.org/web/2025/http://pacrowther.staff.shef.ac.uk/WRcat/index.php"]
for i, u in enumerate(URLS):
    try:
        r = requests.get(u, timeout=90, allow_redirects=True)
        print(f"{u}: HTTP {r.status_code}, {len(r.text)} chars, final {r.url}")
        if r.status_code == 200 and len(r.text) > 5000:
            open(f"data/cache/wrcat_{i}.html", "w", encoding="utf-8").write(r.text)
            print("  saved; sample:", r.text[2000:2400].replace("\n", " "))
    except Exception as e:
        print(f"{u}: ERROR {str(e)[:120]}")
print("DONE")
