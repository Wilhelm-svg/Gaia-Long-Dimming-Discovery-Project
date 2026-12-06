"""Trial #37 R0 diagnosis: which cut removed Gaia20emj (139780157325418240)?"""
import sys
sys.path.insert(0, "src")
from tap import query

SID = 139780157325418240
q1 = f"""SELECT source_id, num_selected_g_fov AS n_g, range_mag_g_fov AS g_range, skewness_mag_g_fov AS skew,
 abbe_mag_g_fov AS abbe, in_vari_agn FROM gaiadr4.vari_summary WHERE source_id = {SID}"""
q2 = f"""SELECT source_id, ruwe, ipd_frac_multi_peak AS ipd, phot_g_mean_mag AS gmag, bp_rp, parallax,
 parallax_over_error AS plx_snr, b, classprob_dsc_combmod_quasar AS pq, classprob_dsc_combmod_galaxy AS pg
 FROM gaiadr4.gaia_source WHERE source_id = {SID}"""
print(query(q2, name="rd_r0_emj_gs").T.to_string())
v = query(q1, name="rd_r0_emj_vs")
print(v.T.to_string() if len(v) else "NOT IN vari_summary")
print("DONE")
