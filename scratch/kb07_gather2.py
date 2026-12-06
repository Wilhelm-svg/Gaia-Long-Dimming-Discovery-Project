"""KB-07 per-service gathering. Usage: python scratch/kb07_gather2.py <step>. Output scratch/kb07_g2_<step>.txt"""
import io, json, os, sys
sys.path.insert(0, "src")
import numpy as np, pandas as pd, requests
from tap import query
import wise

L = {"Gaia17akq": (5959498364248569088, 260.52216, -42.45834),
     "Gaia19apf": (6129723521808742656, 181.04791, -49.82992),
     "Gaia19dss": (4268452092069152000, 286.03471, 2.14247)}
step = sys.argv[1]
out = open(f"scratch/kb07_g2_{step}.txt", "w", encoding="utf-8")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
def P(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
for name, (sid, ra, dec) in L.items():
    P(f"## {name}")
    try:
        if step == "nb":
            d = query(f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
                      f"DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM gaiadr4.gaia_source "
                      f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{6/3600}))", name=f"kb07_nb6_{sid}", retries=2, timeout=120)
            P(d.sort_values("sep").round(3).to_string())
        elif step == "wise":
            P(json.dumps(wise.allwise(sid, ra, dec), default=str))
            d = query(f"SELECT designation, j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual, cc_flg, jdate FROM fp_psc "
                      f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {3/3600})) = 1",
                      name=f"kb07_2mass_{sid}", service=wise.IRSA, retries=2, timeout=120)
            P(d.to_string())
        elif step == "neowise":
            d = wise.neowise(sid, ra, dec)
            d = d[(d.qual_frame > 0) & d.w1mpro.notna()].copy()
            d["visit"] = (d.mjd // 60).astype(int)
            g = d.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), w1=("w1mpro", "median"),
                                       w1sd=("w1mpro", "std"), w2=("w2mpro", "median"), w2sd=("w2mpro", "std"))
            g["w1w2"] = g.w1 - g.w2
            g["date"] = pd.to_datetime(g.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
            P(g.round(3).to_string())
        elif step == "vsx":
            r = requests.get("https://vsx.aavso.org/index.php", timeout=60, params={"view": "api.list", "ra": ra, "dec": dec, "radius": 0.0083, "format": "json"})
            P(r.text[:2000])
            q = (f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep "
                 f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))")
            r = requests.post("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", timeout=60,
                              data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
            P("SIMBAD:", r.status_code, r.text[:1500])
        elif step == "alert":
            r = requests.get(f"https://gsaweb.ast.cam.ac.uk/alerts/alert/{name}/lightcurve.csv", timeout=60)
            P("status", r.status_code)
            open(f"data/kb07_{name}_alert_lc.csv", "w", encoding="utf-8").write(r.text)
            lines = [l for l in r.text.splitlines() if l.strip() and not l.startswith("#")]
            P("\n".join(lines[:3]))
            df = pd.read_csv(io.StringIO("\n".join(lines[1:])), header=None) if len(lines) > 2 else None
            if df is not None:
                df.columns = ["date", "jd", "mag"][:df.shape[1]] + list(df.columns[3:])
                df = df[pd.to_numeric(df.mag, errors="coerce").notna()]
                df["mag"] = df.mag.astype(float)
                df["yrq"] = df.date.str[:7]
                P(df.groupby("yrq").mag.agg(["size", "median", "min", "max"]).round(2).to_string())
        elif step == "ztf" and dec > -30:
            f = f"data/ztf/{sid}.csv"
            if not os.path.exists(f):
                r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves", timeout=400,
                                 params={"POS": f"CIRCLE {ra} {dec} {1.5/3600}", "FORMAT": "csv"})
                r.raise_for_status(); open(f, "w").write(r.text)
            d = pd.read_csv(f)
            P("rows", len(d))
            d = d[d.catflags == 0].copy()
            d["ym"] = pd.to_datetime(d.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
            P(d.groupby(["filtercode", "ym"]).mag.agg(["size", "median", "min", "max"]).round(2).to_string())
            zg = d[d.filtercode == "zg"].assign(n=lambda x: x.mjd.round()).groupby("n").mag.median()
            zr = d[d.filtercode == "zr"].assign(n=lambda x: x.mjd.round()).groupby("n").mag.median()
            p = pd.concat([zg.rename("g"), zr.rename("r")], axis=1).dropna()
            if len(p) > 5:
                P("paired nights", len(p), "slope dg/dr", np.polyfit(p.r, p.g, 1)[0].round(3),
                  "g-r median", (p.g - p.r).median().round(3), "r range", p.r.min().round(2), p.r.max().round(2))
                p["gr"] = p.g - p.r
                P(p.assign(rbin=(p.r * 4).round() / 4).groupby("rbin").gr.agg(["size", "median"]).round(3).to_string())
        elif step == "asassn" and name == "Gaia19apf":
            import asassn
            d = asassn.fetch(sid, ra, dec, -7.05, 1.38)
            P("cols", list(d.columns), "n", len(d))
            if len(d):
                tcol = "jd" if "jd" in d else d.columns[0]
                d["ym"] = pd.to_datetime(d[tcol] - 2440587.5, unit="D").dt.strftime("%Y-%m")
                fcol = "phot_filter" if "phot_filter" in d else ("filter" if "filter" in d else None)
                P(d.groupby([fcol, "ym"] if fcol else ["ym"]).mag.agg(["size", "median", "min", "max"]).round(2).to_string())
    except Exception as e:
        P("ERROR", repr(e)[:500])
out.close()
print("DONE")
