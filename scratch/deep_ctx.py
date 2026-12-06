"""Gaia DR4 context for the three leads: full gaia_source row, ap_xp, NSS tables, vari_summary,
vari_classifier_result, vari_yso. Output: scratch/deep_ctx.txt"""
import sys
sys.path.insert(0, "src")
import pandas as pd
from tap import query

ids = "6099341507268272384,5952026151942675328,5959498364248569088"
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 2000)
pd.set_option("display.max_colwidth", 80)
out = open("scratch/deep_ctx.txt", "w", encoding="utf-8")
for tag, tab in [("gsall", "gaia_source"), ("apxp", "ap_xp"), ("apxpsupp", "ap_xp_supp"), ("apclass", "ap_class"),
                 ("varisum", "vari_summary"), ("varicls", "vari_classifier_result"), ("yso", "vari_yso"),
                 ("nssmulti", "nss_multiple_orbits"), ("nssvim", "nss_vim_fl"), ("nssnls", "nss_non_linear_spectro"),
                 ("nssrp", "nss_resolved_pair"), ("nss2bsupp", "nss_two_body_orbit_supp"),
                 ("nssaccsupp", "nss_acceleration_astro_supp"), ("rvs2b", "rvs_two_body_orbit"),
                 ("radvel", "vari_rad_vel_statistics"), ("spur", "spurious_signal"), ("flags", "all_source_flags"),
                 ("alerts", "science_alerts"), ("rot", "vari_rotation_modulation"), ("flare", "vari_flaring_star")]:
    try:
        d = query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})", name=f"deep_{tag}_3leads", retries=2)
        out.write(f"\n--- {tab}: {len(d)} rows\n")
        if len(d):
            out.write(d.T.to_string() + "\n")
    except Exception as e:
        out.write(f"\n--- {tab}: ERROR {str(e)[-600:]}\n")
    out.flush()
out.close()
