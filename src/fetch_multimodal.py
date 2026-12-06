"""Track A+: multimodal feature table for bright DR4 variables (one indexed query per HEALPix-4 pixel).

Modalities (all server-side source-level columns, so no epoch data is downloaded):
- light curve + XP + RVS : vari_unsupervised latent coordinates (VADE_BRIGHT, Huijse+2026)
- photometric/chromatic  : vari_summary (amplitude, skew, Abbe, BP/RP range, band correlations)
- spectroscopic time series: vari_rad_vel_statistics (RV scatter / error, RV range, Abbe) - new in DR4
- astrometric            : RUWE, excess noise, IPD harmonic amplitude (gaia_source), scan-angle
                           astrometric signal and circular-orbit periodogram FAP (spurious_signal)
- XP classification outlier distance: ap_class OA neuron distance percentile
Huijse+2026 Sect. 5 list RV/astrometry/epoch data as NOT used in vari_unsupervised; combining
them is the "underexamined data combination" (Principle 2).
Usage: python src/fetch_multimodal.py [n_pix] [seed]
"""
import sys

import numpy as np
import pandas as pd

from tap import DATA, query

N_PIX = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
SPAN = 2**35 * 4**8

ADQL = """
SELECT u.source_id, u.latent_coordinates AS z, u.latent_coordinates_error AS ze,
       g.ra, g.dec, g.l, g.b, g.pmra, g.pmdec, g.phot_g_mean_mag AS gmag, g.bp_rp, g.grvs_mag, g.rv_nb_transits,
       g.parallax, g.parallax_over_error AS plx_snr,
       g.ruwe, g.astrometric_excess_noise AS aen, g.ipd_gof_harmonic_amplitude AS ipd_harm,
       g.ipd_frac_multi_peak AS ipd_mp, g.rv_renormalised_gof AS rv_gof, g.vbroad,
       g.phot_variable_best_class AS best_class,
       v.std_dev_mag_g_fov AS g_std, v.range_mag_g_fov AS g_range, v.skewness_mag_g_fov AS g_skew,
       v.abbe_mag_g_fov AS g_abbe, v.range_mag_bp AS bp_range, v.range_mag_rp AS rp_range,
       v.pearson_mag_bp_rp AS r_bprp, v.spearman_g_rp AS r_grp, v.kurtosis_mag_g_fov AS g_kurt,
       r.std_dev_over_rms_err_rv AS rv_snr, r.range_rv, r.abbe_rv, r.num_selected_rv AS n_rv,
       s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35, s.astro_circ_freq_fap AS astro_fap,
       a.neuron_oa_dist_percentile_rank AS oa_rank, a.classlabel_oa, f.non_single_star AS nss_flag
FROM gaiadr4.vari_unsupervised AS u
JOIN gaiadr4.gaia_source AS g ON g.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.all_source_flags AS f ON f.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.vari_summary AS v ON v.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.vari_rad_vel_statistics AS r ON r.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.ap_class AS a ON a.source_id = u.source_id
WHERE u.model_name = 'VADE_BRIGHT' AND u.source_id BETWEEN {lo} AND {hi}
"""


def parse_vec(col):
    return np.array([np.array(s.strip("()").split(","), dtype=np.float32) for s in col])


def main():
    pix = np.sort(np.random.default_rng(SEED).choice(3072, N_PIX, replace=False))
    parts = []
    for k, p in enumerate(pix):
        q = ADQL.format(lo=int(p) * SPAN, hi=(int(p) + 1) * SPAN - 1)
        try:
            d = query(q, name=f"mm3_bright_hpx4_{p}")
        except Exception as e:
            print(f"[{k + 1}/{N_PIX}] pixel {p}: FAILED {str(e)[:150]}", flush=True)
            continue
        parts.append(d.assign(hpx4=int(p)))
        print(f"[{k + 1}/{N_PIX}] pixel {p}: {len(d)} rows", flush=True)
    df = pd.concat([d for d in parts if len(d)], ignore_index=True)
    z, ze = parse_vec(df.pop("z")), parse_vec(df.pop("ze"))
    for i in range(z.shape[1]):
        df[f"z{i}"], df[f"ze{i}"] = z[:, i], ze[:, i]
    out = DATA / f"mm_bright_n{N_PIX}_s{SEED}.parquet"
    df.to_parquet(out, index=False)
    cov = {c: round(float(df[c].notna().mean()), 3) for c in ["rv_snr", "g_std", "sig35", "oa_rank", "ruwe"]}
    print(f"{len(df)} rows -> {out}; coverage {cov}")


if __name__ == "__main__":
    main()
