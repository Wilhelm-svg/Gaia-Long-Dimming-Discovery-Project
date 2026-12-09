"""Machine-readable tables accompanying the paper, built read-only from the committed result files.
Writes paper/tables/*.csv and paper/table_numbers.txt (numbers quoted in the paper's tables).
Usage (repository root): .venv/Scripts/python.exe paper/make_tables.py"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R, T = ROOT / "results", ROOT / "paper" / "tables"
T.mkdir(parents=True, exist_ok=True)
NUM = []

L3 = [5190216502588253568, 3091265538355830144, 3482386700806834304, 4544483906394740864,
      3296421282678681344, 4481997904678998912, 6175206194670145024, 6125227275168177792]
L2 = [4283361611482115968, 4480850598662749440, 5838328476310299264, 2061293691732075264, 6055933406723457024]
f = pd.read_csv(R / "verify_l3_final.csv", dtype={"source_id": "int64"})
cols = ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "period", "eccentricity", "m1_used", "M2_dark",
        "snr", "ratio", "n_epochs", "p_null_best", "fluxratio", "chi2_red", "list"]
l3 = f[f.source_id.isin(L3)][cols].set_index("source_id").loc[L3].reset_index()
assert len(l3) == 8 and l3.list.eq("dark28").all()
l3.to_csv(T / "table_l3.csv", index=False, float_format="%.6g")
l2 = f[f.source_id.isin(L2)][cols].set_index("source_id").loc[L2].reset_index()
assert len(l2) == 5
l2.to_csv(T / "table_l2.csv", index=False, float_format="%.6g")
NUM.append("L3 coordinates:\n" + l3[["source_id", "ra", "dec"]].round(5).to_string(index=False))

m = pd.read_csv(R / "master_candidates.csv", dtype={"source_id": "int64"})
v = pd.read_csv(R / "verify_amrf_tiers.csv", dtype={"source_id": "int64"})
va = v[(v.verified_tier == "A") & v.source_id.isin(m.source_id)].copy()
pos = pd.concat([pd.read_csv(R / x, usecols=["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax"],
                             dtype={"source_id": "int64"})
                 for x in ("amrf_dr4_novelty.csv", "amrf_dr4_mdw_novelty.csv", "amrf_dr4_looseonly_novelty.csv")]
                ).drop_duplicates("source_id")
va = va.merge(pos, on="source_id", how="left")
assert va.ra.notna().all(), "tier-A star without a position"
vt = pd.read_csv(R / "amrf_vtan.csv", usecols=["source_id", "vtan"], dtype={"source_id": "int64"})
va = va.merge(vt, on="source_id", how="left")
va["flag"] = np.where(va.vtan > 200, "halo_vtan_gt_200", "")
# Cluster IFMR violator (trial #92): cluster age requires a WD >= 0.95 Msun, AMRF companion mass 0.45 Msun
va.loc[va.source_id == 2102553037344560768, "flag"] = "IFMR_violation_HSC570"
assert (va.flag == "IFMR_violation_HSC570").sum() == 1
NUM.append(f"tier A flags: {va.flag.value_counts().to_dict()}")
va[["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "period", "eccentricity", "m1", "channel",
    "m1_bin", "bin_purity", "vtan", "flag"]].to_csv(T / "table_tierA.csv", index=False, float_format="%.6g")
g = va.groupby(["channel", "m1_bin"]).agg(n=("source_id", "size"), purity=("bin_purity", "first"),
                                          med_e=("eccentricity", "median")).reset_index()
g["expected"] = (g.n * g.purity.clip(0, 1)).round(0)
NUM.append("Tier A by channel and host-mass bin:\n" + g.to_string(index=False))
NUM.append(f"Tier A total {len(va)}, expected real {g.expected.sum():.0f}")

tr = pd.read_csv(R / "triples_dr4_vet.csv", dtype={"source_id": "int64"})
mt = set(m[m.channels.str.contains("triple")].source_id)
tr = tr[tr.source_id.isin(mt)]
tr[["source_id", "ra", "dec", "phot_g_mean_mag", "p_in", "inner_type", "p_out", "e_out", "sig_out"]].drop_duplicates(
    "source_id").to_csv(T / "table_triples.csv", index=False, float_format="%.6g")
NUM.append(f"triples in master {len(mt)}; inner types {tr.drop_duplicates('source_id').inner_type.value_counts().to_dict()}")

sd = pd.read_csv(R / "sdb_wide_orbits.csv", dtype={"source_id": "int64"})
ms = set(m[m.channels.str.contains("sdb_wide_orbit")].source_id)
sd = sd[sd.source_id.isin(ms)]
sd[["source_id", "ra", "dec", "solution_type", "period", "eccentricity", "significance", "simbad_id", "simbad_otype"]
   ].to_csv(T / "table_sdb_orbits.csv", index=False, float_format="%.6g")
NUM.append(f"sdB orbits in master {len(ms)}; median e {sd.eccentricity.median():.3f}; P range {sd.period.min():.0f}-{sd.period.max():.0f}")

# Combined table with a claim level per star (highest level of any list it belongs to; Section 3.1 of the paper).
gof = pd.read_csv(R / "verify_gof.csv", dtype={"source_id": "int64"})
gof_bad = set(gof[gof.gof_fail].source_id)
# RV-confirmed new tier-A orbits: gof-clean and still in the master table (2 more were removed there as #78c LUMINOUS)
rvA = f[f.list.str.startswith("phase_amrf") & f.status.eq("NEW") & ~f.source_id.isin(gof_bad)
        & f.source_id.isin(m.source_id)].source_id
assert len(rvA) == 20, len(rvA)
uv = pd.read_csv(R / "verify_uv_mdwarf_stars.csv", dtype={"source_id": "int64"})
wm = set(pd.read_csv(R / "verify_wdms_matches.csv").source_id)
li = set(pd.read_csv(R / "li2025_wdms_ids.csv").source_id)
uv = uv[(uv.nuv_g < 4) & ~uv.source_id.isin(wm | li) & uv.source_id.isin(m.source_id)].source_id
assert len(uv) == 12, len(uv)
L1_CH = {"wd_amrf_fgk", "wd_amrf_mdwarf", "wd_amrf_loose", "sdb_wide_orbit"}
eb = set(pd.read_csv(R / "triples_dr4_vet.csv", dtype={"source_id": "int64"}).query("inner_type == 'EB'").source_id)


def level(r):
    if r.source_id in L3:
        return "L3"
    if r.source_id in set(L2) | set(rvA) | set(uv):
        return "L2"
    ch = set(str(r.channels).split(";"))
    if ch & L1_CH or ("triple" in ch and r.source_id in eb):
        return "L1"
    return "L0"


extra = pd.DataFrame({"source_id": [s for s in L3 + L2 if s not in set(m.source_id)]})
extra["channels"], extra["n_channels"], extra["tiers"] = "dark_phase_locked", 1, "per-object (Section 4.1)"
allc = pd.concat([m, extra], ignore_index=True)
allc.loc[allc.source_id.isin(L3 + L2) & ~allc.channels.str.contains("dark_phase_locked"), "channels"] += ";dark_phase_locked"
allc["claim_level"] = [level(r) for r in allc.itertuples()]
assert allc.source_id.is_unique
l2set = set(L2) | set(rvA) | set(uv)
assert len(l2set) == 36 and len(set(L2) & set(rvA)) == 1 and not (set(uv) & (set(L2) | set(rvA))), "L2 accounting changed"
assert (allc.claim_level == "L2").sum() == 36
allc.to_csv(T / "table_all_candidates.csv", index=False)
(T / "trial_log.md").write_text((ROOT / "docs" / "trial_log.md").read_text(encoding="utf-8"), encoding="utf-8")
NUM.append(f"all candidates {len(allc)} (master {len(m)} + {len(extra)} L3/L2 not in master); multi-list in master "
           f"{int((m.n_channels > 1).sum())}; L3/L2 already in master {len(set(L3 + L2) & set(m.source_id))}")
NUM.append("claim levels: " + str(allc.claim_level.value_counts().sort_index().to_dict()))
pd.read_csv(R / "zenodo_records.csv").to_csv(T / "table_zenodo_records.csv", index=False)
NUM.append("zenodo records shipped: " + str(len(pd.read_csv(R / "zenodo_records.csv"))))
(ROOT / "paper" / "table_numbers.txt").write_text("\n\n".join(NUM) + "\n", encoding="utf-8")
print("\n\n".join(NUM))
print("DONE")
