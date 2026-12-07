"""Trial #51: independent DR4 astrophysical modules as a check on the rare-class candidates (#48, #49).
The variability classifier works from light curves; these work from the XP spectra, so they are a second,
largely independent Gaia opinion:
  - ESP-HS (ap_hot): Teff and log g for hot stars. A hot subdwarf has Teff > ~20,000 K and log g ~5-6;
    a BLAP Teff ~25,000-35,000 K and log g ~4-5.
  - ESP-ELS (ap_emission): emission-line class probabilities, incl. Wolf-Rayet WC and WN.
Read column-wise from the bulk CDN (ARI does not serve them). Controls: the SIMBAD-known members of each
class, checked the same way.
Output: results/ap_check.csv. Usage: python src/ap_check.py
"""
import pandas as pd

import gaia_bulk
from tap import RESULTS, save_csv

HOT = ["source_id", "teff_esphs", "logg_esphs", "flags_esphs", "ebpminrp_esphs"]
ELS = ["source_id", "classlabel_espels", "classprob_espels_wcstar", "classprob_espels_wnstar", "classprob_espels_bestar",
       "classprob_espels_pne", "classprob_espels_ttauristar"]


def main():
    d = pd.read_csv(RESULTS / "rare_dr4_unique.csv", dtype={"source_id": "int64"})
    d = d[d.cls.isin(["SDB", "BLAP", "WR", "RCB"])].copy()
    d["role"] = d.simbad_id.isna().map({True: "candidate", False: "control"})
    ids = set(d.source_id)
    print(f"{len(d)} sources: {d.groupby(['cls', 'role']).size().to_dict()}", flush=True)
    h = gaia_bulk.scan("ap_hot", HOT, lambda t: t.source_id.isin(ids), "ap_hot_rare")
    e = gaia_bulk.scan("ap_emission", ELS, lambda t: t.source_id.isin(ids), "ap_els_rare")
    r = d.merge(h.drop_duplicates("source_id"), on="source_id", how="left").merge(e.drop_duplicates("source_id"), on="source_id", how="left")
    r["hot_sd"] = (r.teff_esphs > 20000) & (r.logg_esphs > 4.8)
    r["wr_els"] = (r.classprob_espels_wcstar.fillna(0) + r.classprob_espels_wnstar.fillna(0)) > 0.5
    save_csv(r, RESULTS / "ap_check.csv")
    for cls in ["SDB", "BLAP", "WR", "RCB"]:
        for role in ["control", "candidate"]:
            x = r[(r.cls == cls) & (r.role == role)]
            if x.empty:
                continue
            print(f"{cls} {role}: n {len(x)}; ESP-HS rows {int(x.teff_esphs.notna().sum())}, Teff median "
                  f"{x.teff_esphs.median():.0f}, hot subdwarf-like {int(x.hot_sd.sum())}; ESP-ELS rows "
                  f"{int(x.classlabel_espels.notna().sum())}, WR-like {int(x.wr_els.sum())}; ELS labels "
                  f"{x.classlabel_espels.value_counts().head(4).to_dict()}")
    print("DONE")


if __name__ == "__main__":
    main()
