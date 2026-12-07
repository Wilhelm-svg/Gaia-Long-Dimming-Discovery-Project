"""APOGEE DR17 (SDSS SkyServer) and LAMOST DR6 (GAVO) look-up for the other open candidates: 5 SB1 orbits (#44h),
the f(M) = 3.4 Msun giant (#53b), 8 WR candidates (#51d), the BLAP. For the SB1s, compare external RVs with the
DR4-based Keplerian prediction (results/rv_kepler.csv) at the APOGEE/LAMOST epochs."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from ext_rv import R, gavo, sky

k = pd.read_csv("results/rv_kepler.csv", dtype={"source_id": "int64"})
sb1 = k[k.name.isin(["TYC 6191-151-1", "BD-06  5173", "TYC 4797-1158-1", "TYC 2363-1395-1", "HD 314256"])]
c = pd.read_csv("results/rv_candidates_checked.csv", dtype={"source_id": "int64"})[["source_id", "ra", "dec"]]
w = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})[["source_id", "ra", "dec"]]
ids = {**{s: "SB1" for s in sb1.source_id}, 3401898906303342848: "fM_giant", 4124383293997895552: "BLAP"}
wr = pd.read_csv("results/wrcat_match.csv", dtype={"source_id": "int64"})
for s in wr[(wr.role == "candidate") & wr.wr_els & ~wr.match].source_id:
    ids[s] = "WR"
pos = pd.concat([c, w]).drop_duplicates("source_id").set_index("source_id")
cc = pd.read_csv("results/cc_rv.csv", dtype={"source_id": "int64"}).set_index("source_id")
rows = []
for s, ch in ids.items():
    ra, dec = (pos.loc[s, "ra"], pos.loc[s, "dec"]) if s in pos.index else (cc.loc[s, "ra"], cc.loc[s, "dec"])
    wd = R / max(np.cos(np.radians(dec)), 0.05)
    a = sky(f"SELECT apogee_id, nvisits, vhelio_avg, vscatter, verr FROM apogeeStar WHERE ra BETWEEN {ra - wd} AND {ra + wd} "
            f"AND dec BETWEEN {dec - R} AND {dec + R}")
    ep = []
    if len(a):
        a = a.sort_values("nvisits", ascending=False).iloc[0]
        v = sky(f"SELECT mjd, vhelio, vrelerr FROM apogeeVisit WHERE apogee_id = '{a.apogee_id}'")
        ep += [("APOGEE", x.mjd, x.vhelio, x.vrelerr) for x in v.itertuples()]
    l = gavo(f"SELECT ssa_dateobs AS mjd, rv_br1, rv_br1_err FROM lamost6.ssa_mrs WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {ra}, {dec}, {R}))")
    ep += [("LAMOST_MRS", x.mjd, x.rv_br1, x.rv_br1_err) for x in l.itertuples()]
    l = gavo(f"SELECT ssa_dateobs AS mjd, ssa_redshift * 299792.458 AS rv, z_err * 299792.458 AS e FROM lamost6.ssa_lrs "
             f"WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {ra}, {dec}, {R}))")
    ep += [("LAMOST_LRS", x.mjd, x.rv, x.e) for x in l.itertuples()]
    # rv_kepler.csv does not store the periastron time, so for the SB1s compare the external RV range and mean
    # with the DR4 orbit's 2K and gamma rather than predicting each epoch
    for sv, mjd, rv, e in ep:
        rows.append({"source_id": s, "channel": ch, "survey": sv, "mjd": mjd, "rv": rv, "e_rv": e})
    print(s, ch, f"APOGEE {'yes nvisits=' + str(int(a.nvisits)) + ' vscatter=' + str(round(a.vscatter, 2)) if len(a) else 'no'}; "
          f"external epochs {len(ep)}", flush=True)
d = pd.DataFrame(rows)
d.to_csv("results/ext_misc_epochs.csv", index=False)
pd.set_option("display.width", 200)
if len(d):
    print(d.round(2).to_string(index=False))
    g = d[d.rv.abs() < 1000].groupby("source_id").rv.agg(["size", "min", "max", "mean"])
    print(g.join(sb1.set_index("source_id")[["name", "K", "gamma"]], how="left").round(1).to_string())
print("DONE")
