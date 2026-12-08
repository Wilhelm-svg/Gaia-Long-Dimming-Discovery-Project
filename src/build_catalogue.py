"""One master candidate table for vetting and reporting: unique source_id, every channel it belongs to, and the
status/validation tier of each channel (the recap audit found lists that overlapped and known stars still inside
files). Only rows each channel counts as NEW are included; channels and their selection are listed below.
Output: results/master_candidates.csv, printed counts per channel and unique total. Usage: python src/build_catalogue.py"""
from pathlib import Path
import pandas as pd

R = Path("results")
CH = [  # (channel, file, row filter, tier note)
    ("wd_amrf_fgk", "amrf_dr4_novelty.csv", "status == 'NEW'", "A: recall 84%, specificity 96%, WD-like e (#78)"),
    ("wd_amrf_mdwarf", "amrf_dr4_mdw_novelty.csv", "status == 'NEW'", "A: 40/40 recall, 0/19 false, e 0.08 (#78d)"),
    ("wd_amrf_loose", "amrf_dr4_looseonly_novelty.csv", "status == 'NEW'", "B: loose quality (#78f)"),
    ("ns_amrf", "ns_amrf.csv", "status == 'NEW'", "A: El-Badry 17 recovered, NS-like e (#83)"),
    ("ns_amrf_loose", "ns_amrf_loose.csv", None, "B: loose quality (#83b)"),
    ("triple", "triples_dr4_vet.csv", "status in ['NEW', 'IN_SIMBAD'] and not in_nss_multiple_orbits", "A: coplanarity signature (#79c)"),
    ("lp_eclipser", "lpeb_dr4.csv", None, "B: edge-on test 9/14 (#81), novelty not checked"),
    ("giant_dark", "giants_dark_final.csv", "status == 'NEW'", "B (#67c)"),
    ("massive_dark", "massive_dark_final.csv", "status == 'NEW'", "B (#67c)"),
    ("sdb_variability", "sdb_new_candidates.csv", None, "B (#49)"),
    ("sdb_wide_orbit", "sdb_wide_orbits.csv", "simbad_otype not in ['SB*', 'EB*']", "B: new orbits of hot subdwarfs, circular like post-RLOF (#89b)"),
    ("wd_host_orbit", "wd_orbits_vet.csv", "status != 'IN_PAPER_OR_BH_TABLE' and not artefact_suspect",
     "B: new orbit around a GF21 white dwarf, circular like post-interaction (#88c)"),
    ("wd_massive_dark", "wd_orbits_vet.csv", "status != 'IN_PAPER_OR_BH_TABLE' and M2_dark_M1_0p6 > 1 and significance >= 10",
     "B: WD + dark companion >= 1 Msun (massive WD or NS), lower limit (#88c)"),
    ("wd_substellar", "wd_orbits_vet.csv", "status != 'IN_PAPER_OR_BH_TABLE' and M2_dark_M1_0p6 < 0.08 and significance >= 10",
     "C: WD + M2 < 0.08 if dark; a luminous WD companion also fits (#88c)"),
    ("wd_eclipsing", "wd_eclipsing.csv", None, "C: DR4 EclipsingBinary solution on a GF21 WD, SIMBAD <= 4 refs (#88f)"),
    ("pulsator_orbit", "puls_binaries_v2.csv", "not in_arxiv and simbad_nbref < 50",
     "B: orbit of a Cepheid/RR Lyr, little-studied star; 8 known Cepheid orbits recovered (#90b)"),
    ("sb1_new_orbit", "sb1_new.csv", None, "C: catalogue check weak (#44j)"),
    ("fading_AB", "candidates.csv", "tier in ['A', 'B']", "C: tiers predate ATLAS stability re-score"),
]
rows = []
for ch, f, q, tier in CH:
    p = R / f
    if not p.exists():
        print(f"  {ch}: file {f} missing (skipped)")
        continue
    d = pd.read_csv(p, low_memory=False)
    if q:
        d = d.query(q)
    if ch == "ns_amrf_loose":  # built before the loose novelty check: keep only stars that check calls NEW
        nov = pd.read_csv(R / "amrf_dr4_looseonly_novelty.csv", usecols=["source_id", "status"])
        d = d[d.source_id.isin(nov[nov.status == "NEW"].source_id)]
    if "source_id" not in d:
        print(f"  {ch}: no source_id column (skipped)")
        continue
    d = d.drop_duplicates("source_id")
    rows.append(pd.DataFrame({"source_id": d.source_id.astype("int64"), "channel": ch, "tier": tier}))
    print(f"  {ch}: {len(d)}")
t = pd.concat(rows, ignore_index=True)
m = t.groupby("source_id").agg(channels=("channel", lambda s: ";".join(sorted(set(s)))), n_channels=("channel", "nunique"),
                               tiers=("tier", lambda s: " | ".join(sorted(set(s))))).reset_index()
m.to_csv(R / "master_candidates.csv", index=False)
print(f"unique candidates {len(m)}; in >= 2 channels {int((m.n_channels >= 2).sum())}")
print("DONE")
