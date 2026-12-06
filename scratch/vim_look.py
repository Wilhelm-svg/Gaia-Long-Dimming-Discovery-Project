"""First look at variability-induced movers (gaiadr4.nss_vim_fl, ~4.1k rows; kb/03 §3.3) on ARI:
solution types, offset sizes and significance, joined to gaia_source and DR4 variability class.
Exploration only (no candidate selection yet): prints distributions to design trial #45."""
import sys
sys.path.insert(0, "src")
import numpy as np
from tap import query

d = query("""SELECT v.source_id, v.solution_type, v.vim_d_ra, v.vim_d_ra_error, v.vim_d_dec, v.vim_d_dec_error,
       v.derivative_vim_d_ra, v.derivative_vim_d_dec, v.significance, v.parallax, v.parallax_error, v.ref_flux_g,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, f.phot_variable_best_class AS vclass, f.non_single_star AS nss
FROM gaiadr4.nss_vim_fl AS v JOIN gaiadr4.gaia_source AS g ON g.source_id = v.source_id
JOIN gaiadr4.all_source_flags AS f ON f.source_id = v.source_id""", name="vim_all")
d["off_mas"] = np.hypot(d.vim_d_ra, d.vim_d_dec)
d["off_sig"] = d.off_mas / np.hypot(d.vim_d_ra_error, d.vim_d_dec_error)
d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=0.01) / 100)
print(len(d), "VIM solutions")
print(d.solution_type.value_counts().to_string())
print(d.vclass.fillna("NONE").value_counts().head(15).to_string())
print(d[["off_mas", "off_sig", "significance", "gmag", "parallax"]].describe().round(2).to_string())
print(d.sort_values("off_sig", ascending=False)[["source_id", "solution_type", "off_mas", "off_sig", "gmag", "bp_rp",
                                                 "parallax", "vclass", "b"]].head(25).round(2).to_string(index=False))
print("DONE")
