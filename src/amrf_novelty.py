"""Trial #78b: novelty of the #78 robust class-III (MS host) AMRF candidates. An ERROR is never "not known".
  (1) DR3 orbit: does the star have ANY Gaia DR3 NSS two-body solution? Every published DR3 WD/NS-companion list
      (Shahaf+2023/2024, El-Badry+2024, Yamaguchi+2024) was drawn from DR3 orbits, so a star with no DR3 orbit cannot
      be in them. This closes the blind spot that Shahaf+2024's catalogue is not on VizieR.
  (2) Shahaf+2023 class III (already flagged in #78), DR3 compact lists (results/dr3_cc_ids.csv).
  (3) DPAC DR4 BH table; Gaia ids in the cached arXiv full texts (#71 sweep, incl. Zhao+2026).
  (4) SIMBAD 2" at J2000 (sts_channel.simbad).
Positive control: the robust class-III stars that ARE in Shahaf+2023 must all have a DR3 orbit (they were found in
DR3); if fewer than 95% do, the DR3 query is broken.
Output: results/amrf_dr4_novelty.csv. Usage: python src/amrf_novelty.py"""
import re
from pathlib import Path
import pandas as pd
from sts_channel import simbad
from tap import RESULTS, query, save_csv


def main(tag=""):
    t = pd.read_csv(RESULTS / f"amrf_dr4{tag}.csv", dtype={"source_id": "int64"})
    t = t[t.robust_III].copy()
    if "ra" not in t:  # amrf_dr4.csv merged two position sources (NSS table and gaia_source): ra_x/ra_y
        t["ra"], t["dec"] = t.ra_y.fillna(t.ra_x), t.dec_y.fillna(t.dec_x)
    ids = t.source_id.tolist()
    d3 = pd.concat([query("SELECT source_id, nss_solution_type FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ("
                          + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"amrf_dr3nss_{i}_{len(ids)}")
                    for i in range(0, len(ids), 1999)], ignore_index=True)
    t["dr3_orbit"] = t.source_id.isin(d3.source_id)
    ctl = t[t.in_shahaf]
    print(f"CONTROL: Shahaf class III with a DR3 orbit: {ctl.dr3_orbit.mean():.3f} of {len(ctl)} (must be >= 0.95)", flush=True)
    dr3 = pd.read_csv(RESULTS / "dr3_cc_ids.csv", dtype={"source_id": "int64"})
    bh = set(query("SELECT source_id FROM gaiadr4.bh_two_body_orbit", name="bh_table_ids").source_id)
    ax = set()
    for f in Path("data/cache/arxiv").glob("*.txt"):
        ax |= set(map(int, re.findall(r"(?<!\d)(\d{17,19})(?!\d)", f.read_text(encoding="utf-8", errors="ignore"))))
    t["dr3_lists"], t["in_bh_table"], t["in_arxiv"] = t.source_id.isin(dr3.source_id), t.source_id.isin(bh), t.source_id.isin(ax)
    t = simbad(t)
    known = t.in_shahaf | t.dr3_lists | t.in_bh_table | t.in_arxiv
    t["status"] = "NEW"
    t.loc[t.simbad_id.notna() & ~t.simbad_id.eq("ERROR"), "status"] = "IN_SIMBAD"
    t.loc[t.simbad_id.eq("ERROR"), "status"] = "UNCHECKED"
    t.loc[known, "status"] = "KNOWN_COMPACT_LIST"
    t["new_in_dr4_orbit"] = ~t.dr3_orbit
    print("status:", t.status.value_counts().to_dict())
    print(f"no DR3 orbit at all (cannot be in any DR3 list): {int(t.new_in_dr4_orbit.sum())} of {len(t)}; "
          f"NEW and no DR3 orbit: {int(((t.status == 'NEW') & t.new_in_dr4_orbit).sum())}")
    print("SIMBAD otypes of IN_SIMBAD:", t[t.status == "IN_SIMBAD"].simbad_otype.value_counts().head(10).to_dict())
    save_csv(t, RESULTS / f"amrf_dr4{tag}_novelty.csv")
    print("DONE")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "")
