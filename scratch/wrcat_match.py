"""#51c: cross-match the DR4 WR-class stars (ap_check.csv: candidates + SIMBAD-known controls) against the
online Galactic WR catalogue (Rosslowe & Crowther 2015, continuously updated; fetched over plain HTTP because
the HTTPS certificate does not cover the host; see scratch/wrcat_fetch.py). Match by DR3 source_id listed in
the catalogue aliases, or by position within 3 arcsec. Controls measure completeness of the match."""
import re
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u

t = open("data/cache/wrcat_0.html", encoding="utf-8").read()
hdr = [re.sub("<[^>]+>", "", h).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
rows = []
for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)[1:]:
    c = [re.sub("<[^>]+>", "", x).replace("&nbsp", "").strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
    if len(c) == len(hdr):
        rows.append(c)
cat = pd.DataFrame(rows, columns=hdr)
cat = cat[cat["Right Ascension J2000"].str.len() > 5]
print("WR catalogue rows:", len(cat))
cat["dr3"] = cat[["Alias1", "Alias2", "Alias3"]].agg(" ".join, axis=1).str.extract(r"DR3 (\d+)")[0]
cc = SkyCoord(cat["Right Ascension J2000"].values, cat["Declination J2000"].values, unit=(u.hourangle, u.deg))
cat.to_csv("data/cache/wrcat.csv", index=False)

a = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})
w = a[a.cls == "WR"].copy()
sc = SkyCoord(w.ra.values * u.deg, w.dec.values * u.deg)
idx, sep, _ = sc.match_to_catalog_sky(cc)
w["sep_arcsec"] = sep.arcsec
w["wr_name"] = cat["WR#"].values[idx]
w["wr_sptype"] = cat["Spectral Type"].values[idx]
ids = set(cat.dr3.dropna())
w["id_match"] = w.source_id.astype(str).isin(ids)
w["match"] = w.id_match | (w.sep_arcsec < 3)
cols = ["source_id", "role", "wr_els", "gmag", "classlabel_espels", "sep_arcsec", "wr_name", "wr_sptype", "id_match", "match"]
w[cols].to_csv("results/wrcat_match.csv", index=False)
pd.set_option("display.width", 220)
print(w.groupby(["role", "wr_els"])["match"].agg(["sum", "count"]).to_string())
print(w[w.wr_els & (w.role == "candidate")][cols].round(1).to_string(index=False))
print("nearest matches among all candidates:")
print(w[(w.role == "candidate") & (w.sep_arcsec < 30)][cols].round(1).to_string(index=False))
print("DONE")
