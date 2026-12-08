"""Trial #75b: novelty and twin-triple test for the #75 ASB1 DARK candidates (results/asb1_dark.csv), same rules
as #64b/#64c/#71 (an ERROR is never "not known"):
  novelty: SIMBAD 2" at J2000 (sts_channel.simbad); DR3 compact-companion lists (results/dr3_cc_ids.csv,
  Shahaf+2023 class III via PIII > 0.5 cone, El-Badry+2024, ...); DPAC DR4 BH table; every Gaia id in the cached
  full texts of the #71 arXiv sweep (data/cache/arxiv, incl. Zhao+2026). Positive control: the 2 BH-table ASB1 rows
  (#75 control 1) must come out known.
  twin: wd_triple's astrometric twin-pair exclusion (triple_test.r_pred) with alpha - 2 sigma, full dust column and
  M1 = m1_upper (#74).
Output: results/asb1_dark_vet.csv. Usage: python src/asb1_vet.py"""
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from progress import Progress
from sts_channel import simbad
from tap import RESULTS, query, save_csv
from triple_test import ebv, r_pred
from vizier import VizierError, cone


def main():
    s = pd.read_csv(RESULTS / "asb1_dark.csv", dtype={"source_id": "int64"})
    bh = set(query("SELECT source_id FROM gaiadr4.bh_two_body_orbit", name="bh_table_ids").source_id)
    ctl = s[s.source_id.isin(bh)]
    t = s[(s.verdict == "DARK") | s.source_id.isin(bh)].copy()
    ids = t.source_id.tolist()
    pos = query("SELECT source_id, ra AS ra_g, dec AS dec_g FROM gaiadr4.gaia_source WHERE source_id IN ("
                + ",".join(map(str, ids)) + ")", name=f"asb1vet_pos_{len(ids)}_{sum(ids) % 1000003}")
    t = t.merge(pos, on="source_id")
    t["ra"], t["dec"] = t.ra_g, t.dec_g
    print(f"DARK candidates {int((t.verdict == 'DARK').sum())}; BH-table controls in selection {len(ctl)}", flush=True)
    dr3 = pd.read_csv(RESULTS / "dr3_cc_ids.csv", dtype={"source_id": "int64"})
    t["dr3_lists"] = t.source_id.isin(dr3.source_id)
    ax = set()
    for f in Path("data/cache/arxiv").glob("*.txt"):
        ax |= set(map(int, re.findall(r"(?<!\d)(\d{17,19})(?!\d)", f.read_text(encoding="utf-8", errors="ignore"))))
    t["in_arxiv"] = t.source_id.isin(ax)
    t["in_bh_table"] = t.source_id.isin(bh)
    print(f"arXiv cached ids {len(ax)}; Zhao control 3798169910636154368 present: {3798169910636154368 in ax}", flush=True)

    def piii(r):
        try:
            m = cone("J/MNRAS/518/2991/table1", r.ra, r.dec, radius_arcsec=2.0, columns="GaiaDR3,PIII")
            return "no" if m.empty else ("YES" if float(m.PIII.iloc[0]) > 0.5 else "dr3_not_III")
        except VizierError:
            return "ERROR"
    with ThreadPoolExecutor(4) as ex:
        t["shahaf_iii"] = list(ex.map(piii, t.itertuples()))
    t = simbad(t[[c for c in t.columns if c not in ("ra_g", "dec_g")]])
    p = Progress(len(t), "E(B-V) lookups")
    def eb(r):
        p.tick()
        return ebv(r.ra, r.dec)
    with ThreadPoolExecutor(6) as ex:
        t["ebv"] = list(ex.map(eb, t.itertuples()))
    tw = []
    for r in t.itertuples():
        if r.ebv is None or pd.isna(r.ebv):
            tw.append("ERROR")
            continue
        Rp, _, _ = r_pred(r.semi_major_axis - 2 * r.semi_major_axis_error, r.parallax, r.period, r.m1_upper,
                          r.abs_g - 2.6 * r.ebv, True)
        tw.append("TWIN_EXCLUDED" if np.isnan(Rp) else "TWIN_ALLOWED")
    t["twin"] = tw
    known = t.dr3_lists | t.in_arxiv | t.in_bh_table | t.shahaf_iii.eq("YES")
    t["status"] = "NEW"
    t.loc[t.simbad_id.notna() & ~t.simbad_id.eq("ERROR"), "status"] = "IN_SIMBAD"
    t.loc[known, "status"] = "KNOWN_COMPACT_LIST"
    t.loc[(t.status == "NEW") & (t.simbad_id.eq("ERROR") | t.shahaf_iii.eq("ERROR")), "status"] = "UNCHECKED"
    c = t[t.in_bh_table]
    print(f"CONTROL: BH-table rows -> {c.status.value_counts().to_dict()} (must all be KNOWN_COMPACT_LIST)")
    d = t[t.verdict == "DARK"]
    print("status:", d.status.value_counts().to_dict(), "| shahaf:", d.shahaf_iii.value_counts().to_dict())
    print("twin:", pd.crosstab(d.status, d.twin).to_string())
    n = d[d.status == "NEW"]
    print(f"NEW {len(n)}: M2_dark_up median {n.M2_dark_up.median():.2f}; >= 1.3: {int((n.M2_dark_up >= 1.3).sum())}; "
          f"twin-excluded: {int((n.twin == 'TWIN_EXCLUDED').sum())}; SIMBAD otypes of IN_SIMBAD "
          f"{d[d.status == 'IN_SIMBAD'].simbad_otype.value_counts().head(8).to_dict()}")
    save_csv(t, RESULTS / "asb1_dark_vet.csv")
    print("DONE")


if __name__ == "__main__":
    main()
