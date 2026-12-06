"""KB-07 second pass. Usage: python scratch/kb07_gather3.py <step>; output scratch/kb07_g3_<step>.txt"""
import io, json, os, sys
sys.path.insert(0, "src")
import numpy as np, pandas as pd, requests
from tap import query
import wise

L = {"Gaia17akq": (5959498364248569088, 260.52216, -42.45834),
     "Gaia19apf": (6129723521808742656, 181.04791, -49.82992),
     "Gaia19dss": (4268452092069152000, 286.03471, 2.14247)}
step = sys.argv[1]
out = open(f"scratch/kb07_g3_{step}.txt", "w", encoding="utf-8")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
def P(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
for name, (sid, ra, dec) in L.items():
    P(f"## {name}")
    try:
        if step == "allwise8":
            q = (f"SELECT designation, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, w3mpro, w3sigmpro, w3snr, w4mpro, w4snr, cc_flags, ext_flg, ph_qual, "
                 f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM allwise_p3as_psd "
                 f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {8/3600})) = 1")
            d = query(q, name=f"kb07_allwise8_{sid}", service=wise.IRSA, retries=2, timeout=180)
            P(d.to_string() if len(d) else "no AllWISE source within 8 arcsec")
        elif step == "neowise6":
            q = (f"SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame, cc_flags FROM neowiser_p1bs_psd "
                 f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {4/3600})) = 1")
            d = query(q, name=f"kb07_neowise4_{sid}", service=wise.IRSA, retries=2, timeout=600, mode="async")
            P("rows", len(d))
            if len(d):
                d = d[(d.qual_frame > 0) & d.w1mpro.notna()].copy()
                d["visit"] = (d.mjd // 60).astype(int)
                g = d.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), w1=("w1mpro", "median"),
                                           w1sd=("w1mpro", "std"), w2=("w2mpro", "median"), w2sd=("w2mpro", "std"))
                g["w1w2"] = g.w1 - g.w2
                g["date"] = pd.to_datetime(g.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
                P(g.round(3).to_string())
        elif step == "nb20":
            d = query(f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
                      f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM gaiadr4.gaia_source "
                      f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{20/3600})) AND phot_g_mean_mag < 19",
                      name=f"kb07_nb20_{sid}", retries=2, timeout=120)
            P(d.sort_values("sep").round(3).to_string())
        elif step == "vizier":
            from deep_vet import vizier_tables
            t = vizier_tables(ra, dec, radius=4)
            for x in t:
                P(("   " if x["survey"] else "** ") + f"{x['table']} n={x['n']} {x['desc']}")
        elif step == "asassn2" and name == "Gaia19apf":
            d = pd.read_csv(f"data/asassn/{sid}.csv")
            P("sep", d.v3_sep_arcsec.iloc[0], "v3_mag", d.v3_mag.iloc[0], "bands", d.band.value_counts().to_dict(), "aperture", d.aperture.unique()[:5])
            d["ym"] = pd.to_datetime(d.bjd - 2440587.5, unit="D").dt.strftime("%Y-%m")
            P(d.groupby(["band", "ym"]).agg(n=("mag", "size"), med=("mag", "median"), lim=("limit", "median")).round(2).to_string())
    except Exception as e:
        P("ERROR", repr(e)[:500])
out.close()
print("DONE")
