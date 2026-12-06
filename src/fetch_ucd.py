"""Track D: download all Gaia DR4 epoch RP-spectrum results for ultracool dwarfs (ap_xp_epoch).

The whole table is small (355,690 rows, 8,796 sources; counted 2026-12-06), so we take it all,
in chunks of 400 sources because anonymous async jobs are capped at 50,000 rows (found by test).
Also the mean ESP-UCD parameters (ap_xp) and basic astrometry/photometry per source.
DPAC doc 16.3.9.7: the epoch product exists so users can study the UCD variability seen in
Sarro+2023; EWs are reliable for G_RP < 15.5, fainter ones still detect significant variations.
Outputs: data/ucd_epoch_all.parquet, data/cache/ucd_src.parquet
"""
import pandas as pd

from tap import DATA, query

src = query("SELECT g.source_id, g.ra, g.dec, g.l, g.b, g.parallax, g.parallax_over_error, g.pmra, g.pmdec, g.ruwe, "
            "g.phot_g_mean_mag, g.phot_rp_mean_mag, g.bp_rp, x.teff_espucd, x.youthindex_espucd, x.flags_espucd, "
            "x.ew_espels_halpha, x.ew_espels_halpha_probability "
            "FROM gaiadr4.gaia_source AS g JOIN gaiadr4.ap_xp AS x USING (source_id) "
            "WHERE g.source_id IN (SELECT DISTINCT source_id FROM gaiadr4.ap_xp_epoch)",
            name="ucd_src", mode="async", timeout=1800)
ids = sorted(src.source_id.astype("int64"))
print("sources", len(ids))
parts = []
for i in range(0, len(ids), 400):
    chunk = ",".join(str(s) for s in ids[i:i + 400])
    parts.append(query("SELECT source_id, transit_id, observation_time, teff_espucd, teff_espucd_uncertainty, "
                       "ew_espucd_halpha, ew_espucd_halpha_uncertainty, flags_espucd FROM gaiadr4.ap_xp_epoch "
                       f"WHERE source_id IN ({chunk})", name=f"ucd_epoch_{i // 400:03d}", mode="async", timeout=900))
    print(i, len(parts[-1]), flush=True)
ep = pd.concat(parts, ignore_index=True)
ep.to_parquet(DATA / "ucd_epoch_all.parquet", index=False)
print("epoch rows", len(ep), "sources", ep.source_id.nunique(), "(expected 355690 / 8796)")
print("DONE")
