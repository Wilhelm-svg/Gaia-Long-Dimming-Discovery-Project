"""Track B5: directional one-off dimming events in Gaia DR4 summary statistics.

Frozen all-sky rule (trial #26, fresh-seed injection validation):
- n_G >= 40, range > 0.45 mag
- skewness > 1.2 (faint tail: direction matters)
- Abbe < 0.65 (temporally correlated event)
- RUWE < 1.4 or null, IPD multi-peak <= 5, G < 19.5, non-extragalactic
- Huijse+2026 scan-angle filter

Validation on real Gaia cadence: recall 0.762 for >=1 mag, 100-700 d injected events; measured
brightening/null false-positive rate 0.0096. The former low-Abbe/range branch was removed because it
was sign-invariant: long brightenings passed as "dimming" 27% of the time (trial #25).

LIMIT: events occupying most of Gaia's 66-month baseline (Gaia17bpp-like) cannot be identified as
fading from range/Abbe alone. They require an external historical baseline or Gaia Science Alert
context and are a separate search, not an exception added to this all-sky rule.

Sky sampling: random HEALPix level-4 pixels via indexed source_id ranges.
Usage: python src/dimming.py [n_pix] [seed] [skew] [abbe] [range]
"""
import sys

import numpy as np
import pandas as pd

from tap import DATA, query

# Command-line arguments only when run as a script: importing this module (validate_alerts ->
# validate_skymapper) used to parse the importer's arguments (2026-12-07).
_ARGS = sys.argv[1:] if __name__ == "__main__" else []
N_PIX = int(_ARGS[0]) if len(_ARGS) > 0 else 40
SEED = int(_ARGS[1]) if len(_ARGS) > 1 else 1
SKEW = float(_ARGS[2]) if len(_ARGS) > 2 else 1.2
ABBE = float(_ARGS[3]) if len(_ARGS) > 3 else 0.65
RANGE = float(_ARGS[4]) if len(_ARGS) > 4 else 0.45
SPAN = 2**35 * 4**8

ADQL = """
SELECT v.source_id, v.num_selected_g_fov AS n_g, v.median_mag_g_fov AS g_med,
       v.range_mag_g_fov AS g_range, v.skewness_mag_g_fov AS g_skew, v.abbe_mag_g_fov AS g_abbe,
       v.time_duration_g_fov AS g_span, v.range_mag_bp AS bp_range, v.range_mag_rp AS rp_range,
       v.in_vari_yso, v.in_vari_eclipsing_binary, v.in_vari_long_period_variable,
       v.in_vari_microlensing, v.in_vari_agn,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax,
       g.parallax_over_error AS plx_snr, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp,
       g.phot_variable_best_class AS best_class,
       s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35
FROM gaiadr4.vari_summary AS v
JOIN gaiadr4.gaia_source AS g ON g.source_id = v.source_id
LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = v.source_id
WHERE v.source_id BETWEEN {lo} AND {hi}
  AND v.num_selected_g_fov >= 40 AND v.range_mag_g_fov > {rng}
  AND v.skewness_mag_g_fov > {skew} AND v.abbe_mag_g_fov < {abbe}
  AND (g.ruwe IS NULL OR g.ruwe < 1.4) AND g.ipd_frac_multi_peak <= 5
  AND g.phot_g_mean_mag < 19.5
  AND (g.classprob_dsc_combmod_quasar IS NULL OR g.classprob_dsc_combmod_quasar < 0.25)
  AND (g.classprob_dsc_combmod_galaxy IS NULL OR g.classprob_dsc_combmod_galaxy < 0.25)
  AND v.in_vari_agn = 'false'
"""


def scan_angle_flag(df):
    s24, s35 = df["sig24"].fillna(1.0), df["sig35"].fillna(1.0)
    flag_b = (s24 > 7.984) | ((s24 > 5.469) & (s24 <= 7.984) & (s35 > 3.715))
    return np.where(df["gmag"] < 15, flag_b, s24 > 7.206)


def main():
    pix = np.sort(np.random.default_rng(SEED).choice(3072, N_PIX, replace=False))
    parts = []
    for k, p in enumerate(pix):
        q = ADQL.format(lo=int(p) * SPAN, hi=(int(p) + 1) * SPAN - 1, skew=SKEW, abbe=ABBE, rng=RANGE)
        d = query(q, name=f"dim5_s{SKEW}_a{ABBE}_r{RANGE}_hpx4_{p}")
        parts.append(d.assign(hpx4=int(p)))
        print(f"[{k + 1}/{N_PIX}] pixel {p}: {len(d)} candidates", flush=True)
    df = pd.concat([d for d in parts if len(d)], ignore_index=True)
    df["spurious"] = scan_angle_flag(df)
    df["chroma"] = df["bp_range"] / df["rp_range"]
    df["abs_g"] = df["gmag"] + 5 * np.log10(df["parallax"] / 100.0)
    df["giant"] = (df["abs_g"] < 2.5) & (df["bp_rp"] > 0.8)
    out = DATA / f"dimming5_n{N_PIX}_s{SEED}_skew{SKEW}_abbe{ABBE}_r{RANGE}.parquet"
    df.to_parquet(out, index=False)
    keep = df[~df["spurious"]]
    print(f"{len(df)} hits; {len(keep)} after scan-angle filter; {int(keep['giant'].sum())} giants -> {out}")
    print(keep["best_class"].fillna("NONE").value_counts().to_string())
    cols = ["source_id", "gmag", "bp_rp", "abs_g", "giant", "g_range", "chroma", "g_skew", "g_abbe", "dec", "best_class"]
    print(keep.sort_values("g_range", ascending=False)[cols].head(40).to_string())


if __name__ == "__main__":
    main()
