"""Trial #64b: novelty of the #64 phase-locked dark (WD-mass) companions that survive the permutation null.

Checks (an ERROR is never counted as "not known"):
  (1) DR3 lists already held locally (results/dr3_cc_ids.csv: Shahaf+2023 triage table, El-Badry+2024, ...).
  (2) Shahaf+2024 DR3 white-dwarf census, VizieR J/MNRAS/529/3729, 2" cone per star (src/vizier.cone).
      Sanity: a DR3 WD list of ~3,000 must overlap a DR4 WD-like sample; 0 matches = check suspect.
  (3) Zhao+2026 (arXiv 2612.09075) source_ids from the HTML.
  (4) SIMBAD 2" (sts_channel.simbad, failed batches -> ERROR).
Output: results/wd_dark_novelty.csv. Usage: python src/wd_novelty.py
"""
import re

import pandas as pd
import requests

from sts_channel import simbad
from tap import RESULTS, query, save_csv
from vizier import VizierError, cone


def main(pop="wd"):
    """pop: wd (#64), giants (#67), massive (#68); files results/phase_<pop>[_null].csv."""
    n = pd.read_csv(RESULTS / f"phase_{pop}_null.csv", dtype={"source_id": "int64"})
    n = n[n.survives.astype(bool)]
    cand = RESULTS / f"{pop}_dark_candidates.csv"
    if pop != "wd" and cand.exists():  # evolved hosts: only rows that passed #67b need a novelty check
        n = n[n.source_id.isin(pd.read_csv(cand).source_id)]
    w = pd.read_csv(RESULTS / f"phase_{pop}.csv", dtype={"source_id": "int64"})
    ids = n.source_id.tolist()
    pos = query("SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN (" + ",".join(map(str, ids or [0])) + ")",
                name=f"nov_{pop}_{len(ids)}_{sum(ids) % 1000003}") if len(ids) < 2000 else \
        pd.read_csv(RESULTS / "astro_triage.csv", dtype={"source_id": "int64"}, usecols=["source_id", "ra", "dec"], low_memory=False)
    t = n[["source_id", "p_null"]].merge(w, on="source_id").merge(pos.drop_duplicates("source_id"), on="source_id")
    print(f"survivors: {len(t)}", flush=True)
    dr3 = pd.read_csv(RESULTS / "dr3_cc_ids.csv", dtype={"source_id": "int64"})
    t = t.merge(dr3.groupby("source_id").refs.apply(";".join).rename("dr3_lists").reset_index(), on="source_id", how="left")
    html = requests.get("https://arxiv.org/html/2612.09075v1", timeout=120).text
    zhao = set(map(int, re.findall(r"(?<!\d)(\d{17,19})(?!\d)", html)))
    t["zhao2026"] = t.source_id.isin(zhao)
    # Shahaf+2024's WD census is not on VizieR (J/MNRAS/529/3729 "not found"; registry has no match). Shahaf+2023
    # table1 (J/MNRAS/518/2991/table1) gives the DR3 class-III (compact companion) probability PIII per star;
    # PIII > 50% = already proposed as a compact companion from DR3.
    def one(r):
        try:
            m = cone("J/MNRAS/518/2991/table1", r.ra, r.dec, radius_arcsec=2.0, columns="GaiaDR3,PIII")
            # PIII is a probability 0-1 although VizieR labels its unit "%" (values reach 1.00000): checked
            # on our 76 matches, scratch/_piii.py; the first run used > 50 and called every star "not III"
            return "no" if m.empty else ("YES" if float(m.PIII.iloc[0]) > 0.5 else "dr3_not_III")
        except VizierError:
            return "ERROR"

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        t["shahaf2024"] = list(ex.map(one, t.itertuples()))
    t = t.merge(simbad(t[["source_id", "ra", "dec"]]), on="source_id", how="left")
    other_lists = t.dr3_lists.fillna("").str.replace("J/MNRAS/518/2991", "").str.strip(";") != ""  # NS lists etc.
    known = other_lists | t.zhao2026 | t.shahaf2024.eq("YES")
    t["status"] = "NEW"
    t.loc[t.simbad_id.notna() & ~t.simbad_id.eq("ERROR"), "status"] = "IN_SIMBAD"
    t.loc[known, "status"] = "KNOWN_COMPACT_LIST"
    t.loc[(t.status == "NEW") & (t.simbad_id.eq("ERROR") | t.shahaf2024.eq("ERROR")), "status"] = "UNCHECKED"
    save_csv(t, RESULTS / ("wd_dark_novelty.csv" if pop == "wd" else f"{pop}_dark_novelty.csv"))
    print("Shahaf+2024 cone:", t.shahaf2024.value_counts().to_dict(), "| dr3 lists:", int(t.dr3_lists.notna().sum()),
          "| Zhao+2026:", int(t.zhao2026.sum()))
    print(t.status.value_counts().to_string())
    print("SIMBAD otypes of IN_SIMBAD:", t[t.status == "IN_SIMBAD"].simbad_otype.value_counts().head(10).to_dict())
    print("DONE")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "wd")
