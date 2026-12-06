"""Gather archival data for KB-07 leads (Gaia17akq, Gaia19apf, Gaia19dss). Writes scratch/kb07_gather_out.txt."""
import io, json, sys, traceback
sys.path.insert(0, "src")
import numpy as np, pandas as pd, requests
from tap import query, VIZIER_TAP
import wise, asassn

L = {"Gaia17akq": (5959498364248569088, 260.52216, -42.45834),
     "Gaia19apf": (6129723521808742656, 181.04791, -49.82992),
     "Gaia19dss": (4268452092069152000, 286.03471, 2.14247)}
ids = ",".join(str(v[0]) for v in L.values())
out = open("scratch/kb07_gather_out.txt", "w", encoding="utf-8")
def P(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
def step(label, fn):
    try:
        r = fn()
        P(f"## {label}"); P(r if isinstance(r, str) else (r.T.to_string() if isinstance(r, pd.DataFrame) else json.dumps(r, default=str, indent=1)))
    except Exception as e:
        P(f"## {label} ERROR {str(e)[:400]}")

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 60)
step("gaia_source", lambda: query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", name="kb07_gs"))
for t in ["ap_class", "ap_xp", "ap_emission", "vari_summary", "vari_classifier_result", "all_source_flags", "science_alerts"]:
    step(t, lambda t=t: query(f"SELECT * FROM gaiadr4.{t} WHERE source_id IN ({ids})", name=f"kb07_{t}"))
for name, (sid, ra, dec) in L.items():
    step(f"{name} neighbours 6as", lambda sid=sid, ra=ra, dec=dec: query(
        f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
        f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM gaiadr4.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{6/3600}))", name=f"kb07_nb6_{sid}"))
    step(f"{name} allwise", lambda sid=sid, ra=ra, dec=dec: wise.allwise(sid, ra, dec))
    step(f"{name} 2mass", lambda sid=sid, ra=ra, dec=dec: query(
        f"SELECT designation, j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual, cc_flg FROM fp_psc "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {3/3600})) = 1",
        name=f"kb07_2mass_{sid}", service=wise.IRSA))
    def nw(sid=sid, ra=ra, dec=dec):
        d = wise.neowise(sid, ra, dec)
        d = d[(d.qual_frame > 0) & d.w1mpro.notna()].copy()
        d["visit"] = (d.mjd // 60).astype(int)
        g = d.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), w1=("w1mpro", "median"),
                                   w1sd=("w1mpro", "std"), w2=("w2mpro", "median"))
        g["w1w2"] = g.w1 - g.w2
        g["date"] = pd.to_datetime(g.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
        return g.round(3).to_string()
    step(f"{name} neowise visits", nw)
    def vsx(ra=ra, dec=dec):
        r = requests.get("https://vsx.aavso.org/index.php", timeout=60, params={"view": "api.list", "ra": ra, "dec": dec, "radius": 0.0083, "format": "json"})
        return r.text[:1500]
    step(f"{name} vsx", vsx)
    def alert(name=name):
        r = requests.get(f"https://gsaweb.ast.cam.ac.uk/alerts/alert/{name}/lightcurve.csv", timeout=60)
        r.raise_for_status()
        txt = r.text
        open(f"data/kb07_{name}_alert_lc.csv", "w", encoding="utf-8").write(txt)
        df = pd.read_csv(io.StringIO("\n".join(l for l in txt.splitlines() if not l.startswith("#") and "," in l)))
        return f"rows={len(df)} cols={list(df.columns)}"
    step(f"{name} alert lc", alert)
    def simbad(ra=ra, dec=dec):
        q = (f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep "
             f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))")
        r = requests.post("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", timeout=60,
                          data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
        return r.text[:1500]
    step(f"{name} simbad 10as", simbad)

# ASAS-SN for the bright one, ZTF for the northern one
def asn():
    d = asassn.fetch(6129723521808742656, 181.04791, -49.82992)
    if d.empty: return "no ASAS-SN match"
    d["yr"] = pd.to_datetime(d.jd - 2440587.5, unit="D").dt.year if "jd" in d else None
    cols = [c for c in d.columns]
    s = d.groupby(["phot_filter", "yr"]).mag.agg(["size", "median", "min", "max"]).round(2) if "phot_filter" in d else d.head()
    return f"cols={cols}\n" + s.to_string()
step("Gaia19apf ASAS-SN", asn)
def ztf():
    f = "data/ztf/4268452092069152000.csv"
    import os
    os.makedirs("data/ztf", exist_ok=True)
    if not os.path.exists(f):
        r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves", timeout=400,
                         params={"POS": f"CIRCLE 286.03471 2.14247 {1.5/3600}", "FORMAT": "csv"})
        r.raise_for_status(); open(f, "w").write(r.text)
    d = pd.read_csv(f)
    d = d[d.catflags == 0]
    d["yr"] = pd.to_datetime(d.mjd + 2400000.5 - 2440587.5, unit="D").dt.year
    return d.groupby(["oid", "filtercode", "yr"]).mag.agg(["size", "median", "min", "max"]).round(2).to_string()
step("Gaia19dss ZTF", ztf)
out.close()
print("DONE")
