"""AllWISE colours and NEOWISE visit medians for the census leads (IR excess? IR change during the event?)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import wise
from tap import query

L = {"Gaia19dpn": (6099341507268272384, 216.992252, -44.891537, 2019.0, 2020.0),
     "Gaia19bis": (5952026151942675328, 261.180478, -45.750697, 2018.0, 2021.5)}
for name, (sid, ra, dec, t0, t1) in L.items():
    print(f"===== {name}")
    a = wise.allwise(sid, ra, dec)
    print("AllWISE:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in a.items()})
    if a:
        print(f"  W1-W2 = {a['w1mpro'] - a['w2mpro']:.3f}  W2-W3 = {a['w2mpro'] - a['w3mpro']:.3f}  (W3 snr {a['w3snr']})")
    tm = query(f"SELECT j_m, h_m, k_m, ph_qual FROM fp_psc WHERE CONTAINS(POINT('ICRS', ra, dec), "
               f"CIRCLE('ICRS', {ra}, {dec}, {2/3600})) = 1", name=f"lead_2mass_{sid}", service=wise.IRSA)
    print("2MASS:", tm.to_dict("records"))
    if a and len(tm):
        print(f"  K-W1 = {tm.k_m.iloc[0] - a['w1mpro']:.3f}  J-K = {tm.j_m.iloc[0] - tm.k_m.iloc[0]:.3f}")
    nw = wise.neowise(sid, ra, dec)
    nw = nw[(nw.qual_frame > 0) & nw.w1mpro.notna()].copy() if len(nw) else nw
    print("NEOWISE rows:", len(nw))
    if len(nw):
        nw["visit"] = (nw.mjd // 60).astype(int)
        v = nw.groupby("visit").agg(mjd=("mjd", "median"), n=("mjd", "size"), w1=("w1mpro", "median"),
                                    w2=("w2mpro", "median"), w1sd=("w1mpro", "std"))
        v["yr"] = 1858.87 + v.mjd / 365.25
        v["in_event"] = (v.yr >= t0) & (v.yr <= t1)
        print(v.round(3).to_string())
print("DONE")
