import sys
sys.path.insert(0, "src")
from tap import query

SPAN = 2**35 * 4**8
p = 84  # a pixel we already sampled for track A
lo, hi = p * SPAN, (p + 1) * SPAN - 1
q = f"""SELECT a.source_id, a.classlabel_oa, a.neuron_oa_id, a.neuron_oa_dist, a.neuron_oa_dist_percentile_rank AS oa_rank,
       a.flags_oa, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax_over_error AS plx_snr, g.ruwe,
       g.phot_variable_flag, g.classprob_dsc_combmod_star AS p_star
FROM gaiadr4.ap_class AS a JOIN gaiadr4.gaia_source AS g ON g.source_id = a.source_id
WHERE a.source_id BETWEEN {lo} AND {hi} AND a.neuron_oa_id IS NOT NULL"""
d = query(q, name=f"probe_oa_hpx4_{p}")
print(len(d), "OA sources in pixel", p)
print(d.describe().T.to_string())
print(d["classlabel_oa"].value_counts().head(20).to_string())
print(d["phot_variable_flag"].value_counts().to_string())
print(d.nlargest(15, "neuron_oa_dist").to_string())
