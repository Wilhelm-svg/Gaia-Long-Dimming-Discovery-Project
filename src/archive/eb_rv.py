"""Track C: eclipsing binaries whose Gaia RVs are too flat for their orbit ("RV-deficit EBs").

Physics (Kepler): for an eclipsing binary (sin i ~ 1), the primary's RV semi-amplitude is
  K1 = 212.9 km/s * (M_tot/Msun)^(1/3) * (P/day)^(-1/3) * q/(1+q).
Conservative expectation: M_tot = 1.5 Msun, q = 0.5, so K1 ~= 81 km/s * P^(-1/3). A sinusoidal RV
curve has std = K/sqrt(2). If an EB with a DEEP eclipse shows RV std far below that, and its RV scatter is
consistent with noise, then the spectrum Gaia measures is NOT from the eclipsing pair: a
light-dominant third star (hierarchical triple) or an unresolved blend. Classic case: OGLE-TR-33;
He+2024 (arXiv:2412.02625) found 23 such triples with LAMOST. DR4's frequency_rv_consistency_flag
compares PERIODS only, not amplitudes, so this test is not in DPAC's products.
Data: vari_eclipsing_binary x vari_rad_vel_statistics x gaia_source, one indexed query per HEALPix-4 pixel.

Flag (all must hold):
  n_rv >= 10, rv_snr (std/err) < 2, derived_primary_ecl_depth > 0.15 mag,
  std_rv < 0.2 * K1_expected/sqrt(2), period < 30 d, global_ranking > 0.5 (good EB model)
PRE-REGISTERED SANITY CHECK (written before running):
  S1: among EBs that also have a DR4 combined eclipsing+spectroscopic orbit (NSS spectroscopic bit
      set), fewer than 5% are flagged. (Those have measured RV orbits, so flags there = false alarms.)
Usage: python src/eb_rv.py [n_pix] [seed]
"""
import sys

import numpy as np
import pandas as pd

from tap import DATA, RESULTS, query

N_PIX = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
SPAN = 2**35 * 4**8

ADQL = """
SELECT e.source_id, e.frequency, e.derived_primary_ecl_depth AS depth1, e.derived_secondary_ecl_depth AS depth2,
       e.global_ranking, e.model_type, e.frequency_rv_consistency_flag AS f_rv_flag,
       r.std_dev_rv, r.std_dev_over_rms_err_rv AS rv_snr, r.num_selected_rv AS n_rv, r.range_rv, r.median_rv,
       g.ra, g.dec, g.l, g.b, g.pmra, g.pmdec, g.phot_g_mean_mag AS gmag, g.bp_rp, g.grvs_mag, g.parallax,
       g.parallax_over_error AS plx_snr, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp, g.vbroad, g.teff,
       f.non_single_star AS nss_flag
FROM gaiadr4.vari_eclipsing_binary AS e
JOIN gaiadr4.vari_rad_vel_statistics AS r ON r.source_id = e.source_id
JOIN gaiadr4.gaia_source AS g ON g.source_id = e.source_id
LEFT OUTER JOIN gaiadr4.all_source_flags AS f ON f.source_id = e.source_id
WHERE e.source_id BETWEEN {lo} AND {hi}
"""


def main():
    pix = np.sort(np.random.default_rng(SEED).choice(3072, N_PIX, replace=False))
    parts = []
    for k, p in enumerate(pix):
        try:
            d = query(ADQL.format(lo=int(p) * SPAN, hi=(int(p) + 1) * SPAN - 1), name=f"ebrv_hpx4_{p}")
        except Exception as e:
            print(f"[{k + 1}/{N_PIX}] pixel {p}: FAILED {str(e)[:150]}", flush=True)
            continue
        parts.append(d.assign(hpx4=int(p)))
        print(f"[{k + 1}/{N_PIX}] pixel {p}: {len(d)} EBs with RV statistics", flush=True)
    df = pd.concat([d for d in parts if len(d)], ignore_index=True)
    df["period"] = 1.0 / df["frequency"]
    df["k1_exp"] = 81.0 * df["period"] ** (-1.0 / 3.0)
    df["std_exp"] = df["k1_exp"] / np.sqrt(2)
    df["rv_ratio"] = df["std_dev_rv"] / df["std_exp"]
    df["sb_orbit"] = (df["nss_flag"].fillna(0).astype(int).to_numpy() >> 1) & 1
    usable = (df["n_rv"] >= 10) & (df["period"] < 30) & (df["global_ranking"] > 0.5)
    df["flag"] = usable & (df["rv_snr"] < 2) & (df["depth1"] > 0.15) & (df["rv_ratio"] < 0.2)

    sb = df[usable & (df["sb_orbit"] == 1)]
    s1 = float(sb["flag"].mean()) if len(sb) else None
    print(f"\n{len(df)} EBs with RV stats; {int(usable.sum())} usable; {int(df['flag'].sum())} flagged RV-deficit")
    print(f"S1 sanity: flagged fraction among EBs with spectroscopic orbits = {s1} (n={len(sb)}); "
          f"PASS={s1 is not None and s1 < 0.05}")
    print("rv_ratio quantiles (usable, deep eclipses):",
          df.loc[usable & (df['depth1'] > 0.15), 'rv_ratio'].quantile([.05, .25, .5, .75, .95]).round(3).to_dict())
    out = DATA / f"ebrv_n{N_PIX}_s{SEED}.parquet"
    df.to_parquet(out, index=False)
    fl = df[df["flag"]].sort_values("depth1", ascending=False)
    fl.to_parquet(RESULTS / "ebrv_flagged.parquet", index=False)
    cols = ["source_id", "gmag", "grvs_mag", "bp_rp", "period", "depth1", "std_dev_rv", "std_exp", "rv_snr",
            "n_rv", "f_rv_flag", "ruwe", "ipd_mp", "teff", "vbroad"]
    print(fl[cols].head(40).to_string())


if __name__ == "__main__":
    main()
