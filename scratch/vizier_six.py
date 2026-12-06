"""Targeted VizieR cone searches (3 arcsec) for the six alerts on the CfA mirror, one catalogue at a time.
The all-catalogue cone timed out and the Strasbourg endpoints returned 404 on 2026-12-06.
Usage: python -u scratch/vizier_six.py > scratch/vizier_six_out.txt"""
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "gaia-dimming-research/0.1"}
BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
TARGETS = [
    ("Gaia17akq", 260.52216, -42.45834), ("Gaia19apf", 181.04791, -49.82992),
    ("Gaia19dss", 286.03471, 2.14247), ("Gaia19cvt", 193.35731, -66.34838),
    ("Gaia18dhi", 199.35980, -62.67686), ("Gaia19axx", 266.82742, -20.59192),
]
CATS = {
    "B/vsx/vsx": "AAVSO VSX",
    "I/358/vclassre": "Gaia DR3 vari_classifier_result",
    "I/358/vyso": "Gaia DR3 vari_yso",
    "I/358/vlpv": "Gaia DR3 LPV",
    "I/358/varisum": "Gaia DR3 vari_summary",
    "J/MNRAS/487/2522": "Marton+2019 DR2xAllWISE YSO probabilities",
    "J/ApJS/254/33": "Kuhn+2021 SPICY Spitzer YSOs",
    "J/A+A/674/A21": "Marton+2023 Gaia DR3 YSO candidates",
    "B/cb": "Ritter & Kolb CVs",
    "J/A+A/635/A14": "Tisserand+2020 R CrB candidates",
    "J/ApJS/240/21": "Akras+2019 symbiotic stars",
    "J/MNRAS/465/3011": "Contreras Pena+2017 VVV high-amplitude variables",
    "II/376": "VVV variables / VIVA (if available)",
    "J/AJ/158/241": "Heinze+2018 ATLAS variables",
    "II/366": "ASAS-SN variable stars",
    "J/ApJS/249/18": "Chen+2020 ZTF periodic variables",
}
for name, ra, dec in TARGETS:
    print("=" * 90)
    print(name, ra, dec)
    for cat, label in CATS.items():
        q = urllib.parse.urlencode({"-source": cat, "-c": f"{ra} {dec}", "-c.rs": 3, "-out.max": 5, "-out.add": "_r"})
        try:
            raw = urllib.request.urlopen(urllib.request.Request(BASE + q, headers=UA), timeout=90).read().decode("utf-8", "replace")
            rows = [l for l in raw.splitlines() if l and not l.startswith("#") and not l.startswith("-")]
            err = [l for l in raw.splitlines() if "#++++" in l or "Error" in l or "not found" in l.lower()]
            n = max(0, len(rows) - 2)  # header + units lines
            print(f"   {cat:20s} {label:45s} rows={n} {'ERR: ' + err[0][:80] if err else ''}")
            for l in rows[2:2 + n]:
                print("      ", l[:250])
        except Exception as exc:
            print(f"   {cat:20s} {label:45s} FAIL {str(exc)[:80]}")
        time.sleep(1)
print("finished")
