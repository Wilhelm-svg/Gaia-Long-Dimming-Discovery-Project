"""Trial #79b: C2 (MSC recall) and C3 (novelty) for the #79 triple candidates, as pre-registered in triples_dr4.py.
MSC = Tokovinin Multiple Star Catalogue (VizieR J/ApJS/235/6/catalog, Dec 2023 version), components table; a system
with Nc >= 3 is a known triple or higher. Positions are moved to J2000 with DR4 proper motions and matched within 3".
Novelty also: SIMBAD 2" (J2000), Gaia ids in cached arXiv texts. Output: results/triples_dr4_vet.csv"""
import io
import re
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from sts_channel import _to_j2000, simbad
from tap import RESULTS, query, save_csv


def msc():
    for m in ("https://vizier.idia.ac.za", "https://vizier.cfa.harvard.edu"):
        r = requests.get(f"{m}/viz-bin/asu-tsv", timeout=600, params={"-source": "J/ApJS/235/6/catalog", "-out": "ID,RAJ2000,DEJ2000,Nc",
                                                                       "-out.max": "unlimited", "-oc.form": "dec"})
        if r.ok and "Error=" not in r.text:
            lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
            d = pd.read_csv(io.StringIO("\n".join([lines[0]] + [x for x in lines[3:] if not x.startswith("---")])), sep="\t")
            for c in ("RAJ2000", "DEJ2000", "Nc"):
                d[c] = pd.to_numeric(d[c], errors="coerce")
            sysnc = d.groupby("ID").Nc.max()
            d["sys_nc"] = d.ID.map(sysnc)
            return d.dropna(subset=["RAJ2000", "DEJ2000"])
    raise RuntimeError("MSC not reachable (C2/C3 not done, never 'no match')")


def match(t, cat, r_as=3.0):
    """nearest catalogue row within r_as of each (J2000) position; simple grid search on dec bands."""
    cat = cat.sort_values("DEJ2000").reset_index(drop=True)
    dec = cat.DEJ2000.values
    out = []
    for r in t.itertuples():
        lo, hi = np.searchsorted(dec, r.dec - r_as / 3600), np.searchsorted(dec, r.dec + r_as / 3600)
        s = cat.iloc[lo:hi]
        if len(s):
            sep = np.hypot((s.RAJ2000 - r.ra) * np.cos(np.radians(r.dec)), s.DEJ2000 - r.dec) * 3600
            k = sep.idxmin()
            if sep[k] < r_as:
                out.append((r.source_id, s.ID[k], s.sys_nc[k], sep[k]))
    return pd.DataFrame(out, columns=["source_id", "msc_id", "msc_nc", "msc_sep"])


def main():
    c = pd.read_csv(RESULTS / "triples_dr4.csv", dtype={"source_id": "int64"})
    pairs_ids = c.source_id.unique().tolist()
    pos = pd.concat([query("SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, bp_rp, parallax FROM gaiadr4.gaia_source WHERE source_id IN ("
                           + ",".join(map(str, pairs_ids[i:i + 1999])) + ")", name=f"trip79_{i}_{len(pairs_ids)}")
                     for i in range(0, len(pairs_ids), 1999)], ignore_index=True)
    M = msc()
    print(f"MSC components {len(M)}; in systems with >= 3 components {int((M.sys_nc >= 3).sum())}", flush=True)
    j2 = _to_j2000(pos[["source_id", "ra", "dec", "pmra", "pmdec"]])
    mm = match(j2, M)
    c = c.merge(pos, on="source_id", how="left").merge(mm, on="source_id", how="left")
    print(f"C2/C3: candidates matched to MSC {c.msc_id.notna().sum()} ({int((c.msc_nc >= 3).sum())} in MSC systems with >= 3 components)")
    ax = set()
    for f in Path("data/cache/arxiv").glob("*.txt"):
        ax |= set(map(int, re.findall(r"(?<!\d)(\d{17,19})(?!\d)", f.read_text(encoding="utf-8", errors="ignore"))))
    c["in_arxiv"] = c.source_id.isin(ax)
    s = simbad(c.drop_duplicates("source_id")[["source_id", "ra", "dec"]])
    c = c.merge(s[["source_id", "simbad_id", "simbad_otype"]], on="source_id", how="left")
    c["status"] = "NEW"
    c.loc[c.simbad_id.notna() & ~c.simbad_id.eq("ERROR"), "status"] = "IN_SIMBAD"
    c.loc[c.simbad_id.eq("ERROR"), "status"] = "UNCHECKED"
    c.loc[c.msc_nc.fillna(0) >= 3, "status"] = "KNOWN_MULTIPLE"
    c.loc[c.in_arxiv, "status"] = "IN_PAPER"
    print("status:", c.status.value_counts().to_dict(), "| by inner:", pd.crosstab(c.inner_type, c.status).to_dict())
    print("SIMBAD otypes:", c[c.status == "IN_SIMBAD"].simbad_otype.value_counts().head(10).to_dict())
    save_csv(c, RESULTS / "triples_dr4_vet.csv")
    print("DONE")


if __name__ == "__main__":
    main()
