"""#51d: independent checks on the 8 WR candidates not in the Galactic WR catalogue (#51c).
(a) DR3 ESP-ELS label (ARI, primary key): was the star already flagged as WR in DR3 (public since 2022)?
(b) LAMOST DR6 low-res spectra (GAVO SSA): a WR spectrum has broad He II 4686 (WN) or C III 5696/C IV 5808 (WC).
(c) AllWISE + 2MASS colours (IRSA TAP) against known WR controls (catalogue-matched, ESP-ELS WR) (Mauerhan+2011
    and Faherty+2014 selected WR stars by their near/mid-IR free-free excess).
Output: results/wr_verify.csv, results/wr_lamost.csv, data/cache/wr_lamost_*.fits."""
import io
import time
import pandas as pd
import requests

def tap(url, q):
    for _ in range(4):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {' '.join(r.text.split())[:300]}")
            return pd.read_csv(io.StringIO(r.text))
        except Exception as e:
            last = e
            time.sleep(15)
    raise RuntimeError(str(last)[:400])

a = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})
m = pd.read_csv("results/wrcat_match.csv", dtype={"source_id": "int64"})[["source_id", "match"]]
a = a.merge(m, on="source_id", how="left")
w = a[(a.cls == "WR") & a.wr_els]
cand = w[(w.role == "candidate") & ~w.match.astype(bool)]
ctrl = w[(w.role == "control") & w.match.astype(bool)].sample(30, random_state=1)
t = pd.concat([cand.assign(set="candidate"), ctrl.assign(set="control")])
print(len(cand), "candidates,", len(ctrl), "controls")

ids = ",".join(str(s) for s in cand.source_id)
try:
  dr3 = tap("https://gaia.ari.uni-heidelberg.de/tap/sync",
          f"SELECT source_id, classlabel_espels AS dr3_els, classprob_espels_wcstar AS dr3_pwc, "
          f"classprob_espels_wnstar AS dr3_pwn FROM gaiadr3.astrophysical_parameters WHERE source_id IN ({ids})")
  print(dr3.to_string(index=False))
except RuntimeError as e:  # an ERROR, not "no DR3 label"
  print("DR3 lookup ERROR:", e)
  dr3 = pd.DataFrame({"source_id": cand.source_id, "dr3_els": "ERROR"})

ir, lam = [], []
for r in t.itertuples():
    try:
        x = tap("https://irsa.ipac.caltech.edu/TAP/sync",
                "SELECT ra, dec, w1mpro, w2mpro, w3mpro, w4mpro, j_m_2mass, h_m_2mass, k_m_2mass FROM allwise_p3as_psd "
                f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {3/3600}))")
        ir.append({"source_id": r.source_id, **(x.iloc[0].drop(["ra", "dec"]).to_dict() if len(x) else {}), "irsa": len(x)})
    except Exception as e:
        ir.append({"source_id": r.source_id, "irsa": -1})
    if r.set == "candidate" or r.dec > -10:
        try:
            x = tap("https://dc.g-vo.org/tap/sync",
                    f"SELECT * FROM lamost6.ssa_lrs WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {r.ra}, {r.dec}, {3/3600}))")
            for s in x.itertuples():
                lam.append({"source_id": r.source_id, "set": r.set, **s._asdict()})
        except Exception as e:
            lam.append({"source_id": r.source_id, "set": r.set, "error": str(e)[:100]})
ir = pd.DataFrame(ir)
d = t[["source_id", "set", "gmag", "bp_rp", "l", "b", "classlabel_espels"]].merge(ir, on="source_id").merge(dr3, on="source_id", how="left")
d["j_k"] = d.j_m_2mass - d.k_m_2mass
d["k_w2"] = d.k_m_2mass - d.w2mpro
d["w1_w2"] = d.w1mpro - d.w2mpro
d["w2_w3"] = d.w2mpro - d.w3mpro
d.to_csv("results/wr_verify.csv", index=False)
lam = pd.DataFrame(lam)
lam.to_csv("results/wr_lamost.csv", index=False)
pd.set_option("display.width", 250)
cols = ["source_id", "set", "gmag", "classlabel_espels", "dr3_els", "j_k", "k_w2", "w1_w2", "w2_w3", "irsa"]
print(d[d.set == "candidate"][cols].round(2).to_string(index=False))
print("controls (median, 10%, 90%):")
q = d[d.set == "control"][["j_k", "k_w2", "w1_w2", "w2_w3"]]
print(pd.concat([q.median(), q.quantile(0.1), q.quantile(0.9)], axis=1).round(2).to_string())
print("LAMOST rows:", len(lam))
if len(lam):
    print(lam.drop(columns=[c for c in lam.columns if c.startswith("Index")]).iloc[:, :12].to_string(index=False))
print("DONE")
