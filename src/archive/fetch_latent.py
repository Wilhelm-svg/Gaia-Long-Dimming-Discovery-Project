"""Fetch a random-sky subset of the DR4 vari_unsupervised latent space.

Sampling: N_PIX random HEALPix level-4 pixels (of 3072), chosen with a fixed seed.
source_id encodes HEALPix (source_id // 2**35 = level-12 pixel), so one level-4 pixel is
the contiguous, indexed range [p * 2**35 * 4**8, (p+1) * 2**35 * 4**8). One cheap sync
query per pixel. (A MOD(random_index) filter over the full table was aborted by the
archive; MOD(source_id) fails because DR4 source_ids are even.)
Usage: python src/fetch_latent.py [VADE_BRIGHT|VADE_FAINT] [n_pix] [seed]
"""
import sys

import numpy as np
import pandas as pd

from tap import query

MODEL = sys.argv[1] if len(sys.argv) > 1 else "VADE_BRIGHT"
N_PIX = int(sys.argv[2]) if len(sys.argv) > 2 else 40
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 1
SPAN = 2**35 * 4**8  # source_id span of one HEALPix level-4 pixel

ADQL = """
SELECT u.source_id, u.latent_coordinates AS z, u.latent_coordinates_error AS ze,
       u.visualization_coordinate1 AS v1, u.visualization_coordinate2 AS v2,
       u.visualization_coordinate1_error AS v1e, u.visualization_coordinate2_error AS v2e,
       s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax,
       g.parallax_over_error AS plx_snr, g.ruwe, g.phot_variable_best_class AS best_class
FROM gaiadr4.vari_unsupervised AS u
LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = u.source_id
LEFT OUTER JOIN gaiadr4.gaia_source AS g ON g.source_id = u.source_id
WHERE u.model_name = '{model}' AND u.source_id BETWEEN {lo} AND {hi}
"""


def parse_vec(col):
    """'(a, b, ...)' strings -> 2-d float array."""
    return np.array([np.array(s.strip("()").split(","), dtype=np.float32) for s in col])


def main():
    pix = np.sort(np.random.default_rng(SEED).choice(3072, N_PIX, replace=False))
    parts = []
    for k, p in enumerate(pix):
        lo, hi = int(p) * SPAN, (int(p) + 1) * SPAN - 1
        d = query(ADQL.format(model=MODEL, lo=lo, hi=hi), name=f"latent_{MODEL.lower()}_hpx4_{p}")
        d["hpx4"] = int(p)
        parts.append(d)
        print(f"[{k + 1}/{N_PIX}] pixel {p}: {len(d)} rows", flush=True)
    df = pd.concat([d for d in parts if len(d)], ignore_index=True)
    z, ze = parse_vec(df.pop("z")), parse_vec(df.pop("ze"))
    for i in range(z.shape[1]):
        df[f"z{i}"], df[f"ze{i}"] = z[:, i], ze[:, i]
    out = f"data/latent_{MODEL.lower()}_n{N_PIX}_s{SEED}.parquet"
    df.to_parquet(out, index=False)
    print(f"{len(df)} rows -> {out}")
    print(df["best_class"].fillna("NONE").value_counts().head(30).to_string())


if __name__ == "__main__":
    main()
