"""NEOWISE-R single-exposure photometry within 6 arcsec, sync TAP, no quality filter in the query.
Per-visit medians of the detection nearest to the Gaia position. Output scratch/kb07_neowise_retry_out.txt"""
import io, sys
sys.path.insert(0, "src")
import numpy as np, pandas as pd, requests
L = {"Gaia17akq": (260.52216, -42.45834), "Gaia19apf": (181.04791, -49.82992), "Gaia19dss": (286.03471, 2.14247)}
out = open("scratch/kb07_neowise_retry_out.txt", "w")
for name, (ra, dec) in L.items():
    q = (f"SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame, cc_flags, nb FROM neowiser_p1bs_psd "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {6/3600})) = 1")
    try:
        r = requests.post("https://irsa.ipac.caltech.edu/TAP/sync", timeout=600,
                          data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
        out.write(f"## {name} status {r.status_code} bytes {len(r.text)}\n")
        d = pd.read_csv(io.StringIO(r.text))
        d.to_csv(f"data/kb07_neowise6_{name}.csv", index=False)
        out.write(f"rows {len(d)}\n")
        if len(d):
            d["sep"] = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
            d = d[d.w1mpro.notna()]
            d["visit"] = (d.mjd // 60).astype(int)
            g = d.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), sep=("sep", "median"), w1=("w1mpro", "median"),
                                       w1sd=("w1mpro", "std"), w2=("w2mpro", "median"), w2sd=("w2mpro", "std"))
            g["w1w2"] = g.w1 - g.w2
            g["date"] = pd.to_datetime(g.mjd + 2400000.5 - 2440587.5, unit="D").dt.strftime("%Y-%m")
            out.write(g.round(3).to_string() + "\n")
    except Exception as e:
        out.write(f"## {name} ERROR {str(e)[:300]}\n")
    out.flush()
out.close()
print("DONE")
