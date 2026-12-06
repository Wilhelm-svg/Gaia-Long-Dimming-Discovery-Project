"""(1) NEOWISE sanity check: does the IRSA query that returned 0 rows today return rows for a source that was cached
earlier? (2) Gaia17akq NEOWISE at the CatWISE position with 8" radius. (3) Lomb-Scargle of ZTF r high-state data of
Gaia19dss for an orbital signal (0.05-2 d). Output scratch/kb07_final_out.txt"""
import io, glob
import numpy as np, pandas as pd, requests
from astropy.timeseries import LombScargle
out = open("scratch/kb07_final_out.txt", "w")
cached = sorted(glob.glob("data/cache/neowise_*.parquet"))
out.write(f"cached neowise files: {len(cached)}; rows in first five: {[len(pd.read_parquet(f)) for f in cached[:5]]}\n")
adql0 = open(cached[0].replace('.parquet', '.adql')).read().splitlines()[-1]
out.write(f"re-running cached query: {adql0[:200]}\n")
def run(q):
    r = requests.post("https://irsa.ipac.caltech.edu/TAP/sync", timeout=600, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    return r.status_code, pd.read_csv(io.StringIO(r.text)) if r.status_code == 200 else r.text[:300]
st, d = run(adql0); out.write(f"  status {st} rows {len(d) if hasattr(d, '__len__') else d}\n"); out.flush()
q = ("SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame FROM neowiser_p1bs_psd "
     "WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 260.523103, -42.458353, 0.0022222)) = 1")
st, d = run(q); out.write(f"Gaia17akq 8in at CatWISE pos: status {st} rows {len(d) if hasattr(d, '__len__') else d}\n")
if st == 200 and len(d):
    d.to_csv("data/kb07_neowise8_Gaia17akq.csv", index=False)
    d["visit"] = (d.mjd // 60).astype(int)
    g = d.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), w1=("w1mpro", "median"), w2=("w2mpro", "median"))
    g["date"] = pd.to_datetime(g.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
    out.write(g.round(3).to_string() + "\n")
out.flush()
z = pd.read_csv("data/ztf/4268452092069152000.csv")
z = z[(z.catflags == 0) & (z.filtercode == "zr")]
hi = z[(z.mjd < 58640) | (z.mjd > 60700)].copy()
hi["season"] = (hi.mjd // 365).astype(int)
hi["res"] = hi.mag - hi.groupby("season").mag.transform("median")
ls = LombScargle(hi.mjd, hi.res, hi.magerr)
f, p = ls.autopower(minimum_frequency=0.5, maximum_frequency=20, samples_per_peak=10)
i = np.argsort(p)[::-1][:5]
out.write(f"ZTF r high-state N={len(hi)}; top LS peaks (period d, power): {[(round(1/f[k], 5), round(p[k], 3)) for k in i]}; FAP(best)={ls.false_alarm_probability(p[i[0]]):.3g}\n")
out.write(f"rms of detrended high-state r: {hi.res.std():.3f} mag; median err {hi.magerr.median():.3f}\n")
out.close()
print("DONE")
