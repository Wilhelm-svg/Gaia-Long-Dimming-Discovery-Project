"""One master candidate table for vetting and reporting: unique source_id, every channel it belongs to, and the
status/validation tier of each channel (the recap audit found lists that overlapped and known stars still inside
files). Only rows each channel counts as NEW are included; channels and their selection are listed below.
Output: results/master_candidates.csv, printed counts per channel and unique total. Usage: python src/build_catalogue.py"""
from pathlib import Path
import pandas as pd

R = Path("results")
CH = [  # (channel, file, row filter, tier note)
    # AMRF lists take their tiers from the host-mass verification (V7, scratch/_audit_amrf7.py): only host-mass bins
    # whose class III are WD-like in eccentricity keep tier A; m1 >= 0.8 bins failed (purity ~0) and are tier C;
    # DPAC flux ratio >= 0.2 (V3/V6) and #78c LUMINOUS stars are removed below.
    ("wd_amrf_fgk", "verify_amrf_tiers.csv", "channel == 'wd_amrf_fgk' and verified_tier == 'A'",
     "A: WD-like e in its host-mass bin, m1 < 0.8 (#78, V7)"),
    ("wd_amrf_mdwarf", "verify_amrf_tiers.csv", "channel == 'wd_amrf_mdwarf' and verified_tier == 'A'",
     "A: 40/40 recall, 0/19 false, e 0.08 (#78d, V7)"),
    ("wd_amrf_loose", "verify_amrf_tiers.csv", "channel == 'wd_amrf_loose' and verified_tier == 'A'",
     "B: loose quality, WD-like e in its host-mass bin (#78f, V7)"),
    ("wd_amrf_solar_host", "verify_amrf_tiers.csv", "verified_tier == 'C'",
     "C: AMRF class III with m1 >= 0.8: eccentricities of ordinary binaries, no WD signal (V7)"),
    ("ns_amrf", "ns_amrf.csv", "status == 'NEW'", "B: El-Badry 17 recovered; e check uninformative at m1 >= 0.8 (#83, V8)"),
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
    if ch == "fading_AB":  # verification: a VSX type means a catalogued variable; brightenings are not fading events
        n0 = len(d)
        bright = d.get("Comment", pd.Series("", index=d.index)).fillna("").str.contains("rightening")
        d = d[d.get("vsx_type", pd.Series(index=d.index, dtype=object)).isna() & ~bright]
        print(f"  {ch}: removed {n0 - len(d)} with a VSX type or a brightening")
    if ch == "ns_amrf_loose":  # built before the loose novelty check: keep only stars that check calls NEW
        nov = pd.read_csv(R / "amrf_dr4_looseonly_novelty.csv", usecols=["source_id", "status"])
        d = d[d.source_id.isin(nov[nov.status == "NEW"].source_id)]
    if "source_id" not in d:
        print(f"  {ch}: no source_id column (skipped)")
        continue
    if ch.startswith("wd_amrf"):  # companion light measured independently: not a dark companion (V3, V6, #78c)
        sb = pd.read_csv(R / "amrf_sb1_check.csv", usecols=["source_id", "v"])
        n0 = len(d)
        d = d[~d.source_id.isin(sb[sb.v == "LUMINOUS"].source_id)]
        print(f"  {ch}: removed {n0 - len(d)} #78c LUMINOUS")
        # already published: DPAC's DR4 white_dwarf_candidate flag (arXiv 2612.06171, table
        # nss_orbital_alternative_validation_criteria_k1_a0; V12b)
        n0 = len(d)
        d = d[~d.source_id.isin(pd.read_csv(R / "dpac_dr4_wd_candidates.csv").source_id)]
        print(f"  {ch}: removed {n0 - len(d)} in DPAC's DR4 WD-companion flag")
        art = pd.read_csv(R / "verify_amrf_artefacts.csv")  # #54b artefact signature, P 80-110 d at |beta| > 70 (V14)
        n0 = len(d)
        d = d[~d.source_id.isin(art[art.sig54b].source_id)]
        print(f"  {ch}: removed {n0 - len(d)} with the #54b artefact signature")
    if ch == "triple":  # DPAC's two-Keplerian astrometric solutions (k2_a0, 2612.06171) are published multiples (V12b)
        n0 = len(d)
        d = d[~d.source_id.isin(pd.read_csv(R / "dpac_dr4_k2a0.csv").source_id)]
        print(f"  {ch}: removed {n0 - len(d)} in DPAC's k2_a0 two-Keplerian table")
    d = d.drop_duplicates("source_id")
    rows.append(pd.DataFrame({"source_id": d.source_id.astype("int64"), "channel": ch, "tier": tier}))
    print(f"  {ch}: {len(d)}")
t = pd.concat(rows, ignore_index=True)
# Any Gaia id named in a cached paper full text (arXiv HTML sweeps #71, V13, V13b) is not new, whatever the channel
# (V13b: El-Badry+2026, 2608.06453, names one lp_eclipser and one sdb_wide_orbit star; neither channel had checked papers).
import re
papers = set()
for f in list(Path("data/cache/arxiv").glob("*.txt")) + list(Path("scratch/dr4_fulltext").glob("*.txt")):
    papers |= set(map(int, re.findall(r"(?<!\d)(\d{17,19})(?!\d)", f.read_text(encoding="utf-8", errors="ignore"))))
print("  named in a cached paper, removed:", t[t.source_id.isin(papers)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(papers)]
# Published WD+MS binaries (Rebassa-Mansergas+2013 SDSS, +2016, +2025 Gaia DR3; Ren+2018 LAMOST), matched in V16d.
# Shahaf+2023 table1 lists every DR3 orbit (all AMRF classes). Its 3 matches are by position only, i.e. stars whose
# DR3 id differs from the DR4 id: they had a DR3 orbit, so the "no DR3 orbit" novelty argument fails for them and
# they may be in Shahaf+2024's WD list. Removed as well (conservative).
wm = pd.read_csv(R / "verify_wdms_matches.csv")
print("  in a published WD+MS catalogue, removed:", t[t.source_id.isin(wm.source_id)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(wm.source_id)]
li = set(pd.read_csv(R / "li2025_wdms_ids.csv").source_id)  # Li+2025 Gaia XP WD+MS candidates (Zenodo 14411003; V26)
print("  in Li+2025 XP WD+MS catalogue, removed:", t[t.source_id.isin(li)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(li)]
zp = R / "zenodo_ids_small.csv"  # ids named in Zenodo research notes posted since DR4 (V27c: records <= 5,000 ids)
if not zp.exists():
    zp = R / "zenodo_ids.csv"
if zp.exists():
    z = pd.read_csv(zp, dtype={"source_id": "int64"})
    n_per = z.groupby("recid").source_id.nunique()
    # records listing > 5,000 ids are catalogue dumps (V27b: 637k ids in 65 records), not candidate claims; matches there
    # are reported by V27, not treated as prior claims
    zi = set(z[z.recid.isin(n_per[n_per <= 5000].index)].source_id)
    print("  named in a Zenodo record, removed:", t[t.source_id.isin(zi)].groupby("channel").source_id.nunique().to_dict())
    t = t[~t.source_id.isin(zi)]
# Spurious-orbit screen from El-Badry+2026 (2608.06453): most DR3 astrometric orbits with goodness_of_fit F2 > 6 (G < 13)
# or > 4 (G >= 13) failed RV follow-up. Population tests survive on screen-passing orbits (V20b), so the flag only
# removes individual stars from the per-star candidate list (V20).
# Blend / image-shape screen (V21): ipd_frac_multi_peak > 2 or ipd_gof_harmonic_amplitude > 0.1. The DR4 orbit
# pipeline already excludes multi-peak sources (V21b: 0 of ~14,000 orbit-channel stars and of 3,000 baseline orbits),
# so this bites only on channels built from photometry or our own RV fits (SB1 orbits 75%, fading 39%, sdB 31%).
bl = pd.read_csv(R / "verify_blend.csv")
bad_bl = set(bl[(bl.ipd_frac_multi_peak.fillna(0) > 2) | (bl.ipd_gof_harmonic_amplitude.fillna(0) > 0.1)].source_id)
print("  blend / image-shape flag, removed:", t[t.source_id.isin(bad_bl)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(bad_bl)]
# NS loose tier: enriched 34x in the #54b artefact signature (V23b); remove its per-star P 80-130 d, sig < 25 members
nsa = pd.read_csv(R / "verify_ns_artefact.csv")
bad_ns = set(nsa[nsa.artefact_suspect].source_id)
print("  NS #54b artefact suspects, removed:", t[t.source_id.isin(bad_ns)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(bad_ns)]
# Same per-star rule for the other channels V23c flagged as enriched at P 80-130 d (M-dwarf tier A, WD hosts strict,
# solar-host loose): P 80-130 d and significance < 25 is the #54b spurious-orbit regime.
aa = pd.read_csv(R / "verify_artefact_all.csv")
fl = {("wd_amrf_mdwarf", True), ("wd_host_orbit", True), ("wd_amrf_solar_host", False)}
aa = aa[[(c, s >= 20) in fl for c, s in zip(aa.channel, aa.significance)]]
bad_aa = set(aa[aa.f1 & (aa.significance < 25)].source_id)
print("  P 80-130 d, sig < 25 in V23c-flagged channels, removed:", t[t.source_id.isin(bad_aa)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(bad_aa)]
# Fading stars that are catalogued variables (V22): a Gaia DR3 variability class (RS, YSO, CV) means the object is known.
# ATLAS 'dubious' entries are kept: ATLAS itself marks the variability as doubtful.
fv = pd.read_csv(R / "verify_fading_varcats.csv")
known_var = set(fv[fv["Gaia DR3 vari classes"] > 0].source_id) | set(fv[fv.get("ASAS-SN variables", 0) > 0].source_id) \
    | set(fv[fv.get("Gaia DR3 YSO (Marton+2023)", 0) > 0].source_id) | set(fv[fv.get("ZTF periodic (Chen+2020)", 0) > 0].source_id)
print("  fading stars in a variable-star catalogue, removed:", t[t.source_id.isin(known_var)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(known_var)]
gf = pd.read_csv(R / "verify_gof.csv")
bad = set(gf[gf.gof_fail].source_id)
print("  failing the El-Badry gof screen, removed:", t[t.source_id.isin(bad)].groupby("channel").source_id.nunique().to_dict())
t = t[~t.source_id.isin(bad)]
m = t.groupby("source_id").agg(channels=("channel", lambda s: ";".join(sorted(set(s)))), n_channels=("channel", "nunique"),
                               tiers=("tier", lambda s: " | ".join(sorted(set(s))))).reset_index()
m.to_csv(R / "master_candidates.csv", index=False)
print(f"unique candidates {len(m)}; in >= 2 channels {int((m.n_channels >= 2).sum())}")
print("DONE")
