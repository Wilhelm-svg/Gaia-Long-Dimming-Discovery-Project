"""KB-07 third pass. Usage: python scratch/kb07_gather4.py <step>; output scratch/kb07_g4_<step>.txt"""
import io, os, sys, re
sys.path.insert(0, "src")
import numpy as np, pandas as pd, requests
from tap import query, CACHE
import wise

L = {"Gaia17akq": (5959498364248569088, 260.52216, -42.45834),
     "Gaia19apf": (6129723521808742656, 181.04791, -49.82992),
     "Gaia19dss": (4268452092069152000, 286.03471, 2.14247)}
step = sys.argv[1]
out = open(f"scratch/kb07_g4_{step}.txt", "w", encoding="utf-8")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
def P(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
if step == "allwise":
    for sid in [v[0] for v in L.values()]:
        p = CACHE / f"kb07_allwise8_{sid}.parquet"
        if p.exists(): p.unlink()  # remove the cached IRSA error document from the previous pass
CATS = {"IPHAS2": "II/321/iphas2", "VPHAS2": "II/341/vphasp", "eRASS1": "J/A+A/682/A34/erass1-m",
        "2SXPS": "IX/58/2sxps", "4XMMdr13": "IX/69/xmm4d13s", "2RXS": "J/A+A/588/A103/cat2rxs",
        "RKcv": "B/cb/cbdata", "VSX": "B/vsx/vsx", "GaiaDR3vari": "I/358/vclassre", "VVVDR2": "II/348/vvv2",
        "GLIMPSE": "II/293/glimpse", "unWISE": "II/363/unwise", "CatWISE": "II/365/catwise", "Chandra CSC2": "IX/57/csc2master"}
for name, (sid, ra, dec) in L.items():
    P(f"## {name}")
    try:
        if step == "allwise":
            q = (f"SELECT designation, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, w3mpro, w3sigmpro, w3snr, w4mpro, w4snr, cc_flags, ext_flg, ph_qual "
                 f"FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {8/3600})) = 1")
            d = query(q, name=f"kb07_allwise8b_{sid}", service=wise.IRSA, retries=2, timeout=180)
            if len(d) and "w1mpro" in d:
                d["sep"] = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
                d["w1w2"] = d.w1mpro - d.w2mpro; d["w2w3"] = d.w2mpro - d.w3mpro; d["w3w4"] = d.w3mpro - d.w4mpro
                P(d.round(3).to_string())
            else:
                P("no AllWISE row:", d.head().to_string() if len(d) else "empty")
        elif step == "dust":
            r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust", timeout=60,
                             params={"locstr": f"{ra} {dec} equ j2000", "regSize": "2.0"})
            for tag in ["refPixelValueSFD", "refPixelValueSandF", "meanValueSandF"]:
                m = re.findall(rf"<{tag}>\s*([^<]+)</{tag}>", r.text)
                P(tag, [x.strip() for x in m])
        elif step == "vizier":
            from astroquery.vizier import Vizier
            import astropy.units as u
            from astropy.coordinates import SkyCoord
            c = SkyCoord(ra, dec, unit="deg")
            for label, cat in CATS.items():
                rad = 15 if label in ("eRASS1", "2RXS", "2SXPS", "4XMMdr13", "Chandra CSC2") else 4
                got = None
                for server in ("vizier.cfa.harvard.edu", "vizier.cds.unistra.fr"):
                    try:
                        v = Vizier(columns=["**", "+_r"], row_limit=5, timeout=90, vizier_server=server)
                        got = v.query_region(c, radius=rad * u.arcsec, catalog=cat)
                        break
                    except Exception as e:
                        got = f"ERR {server}: {str(e)[:80]}"
                if isinstance(got, str):
                    P(f"[{label} {cat} r={rad}\"] {got}")
                elif got is None or len(got) == 0:
                    P(f"[{label} {cat} r={rad}\"] no match")
                else:
                    for t in got:
                        P(f"[{label} {cat} r={rad}\"] {len(t)} rows")
                        P(t.to_pandas().head(3).T.to_string()[:2500])
    except Exception as e:
        P("ERROR", repr(e)[:500])
out.close()
print("DONE")
