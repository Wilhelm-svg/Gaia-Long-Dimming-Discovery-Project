"""Trial #56: what are the 17 RV-confirmed dark companions (#55, results/cc_dark_confirmed.csv)?

1. Second mass estimate: spectroscopic mass function from the DR4 epoch-RV K (independent of the photocentre
   size) with the astrometric inclination: M2^3 sin^3 i / (M1 + M2)^2 = P K^3 (1 - e^2)^1.5 / (2 pi G).
   Compared with the astrometric M2_dark; they agree by construction only if K_obs = K_pred.
2. Hot-white-dwarf test (GALEX NUV, MAST): a WD hotter than ~10,000 K adds near-UV light to a G/K star; a NS or
   a cool (old) WD does not. Baseline: ordinary binaries from the same DR4 orbit table (quality cuts as #54,
   DPAC m1 0.8-1.4, M2_dark < 0.6 m1, i.e. light companions), 80 at random, with a linear NUV-G vs BP-RP fit.
   Pre-registered (docs/trial_log.md #56): UV_EXCESS if NUV-G is > 0.5 mag bluer than the baseline fit and
   > 3 x the baseline scatter; NO_UV_EXCESS if within 1 scatter; else UNCLEAR; NO_GALEX if no source within 3".
3. Literature: ADS full text for each source_id (control Gaia BH2).
Output: results/cc_dark_vet.csv. Usage: python src/cc_dark_vet.py
"""
import numpy as np
import pandas as pd

from ads_check import search, token
from galex import nuv
from tap import DATA, RESULTS, query, save_csv
from astro_triage import m2_dark

G, MSUN, DAY = 6.674e-11, 1.989e30, 86400.0


def m2_spec(P, K, e, i_deg, m1):
    f = P * DAY * (K * 1e3) ** 3 * (1 - e ** 2) ** 1.5 / (2 * np.pi * G) / MSUN
    s3 = np.abs(np.sin(np.radians(i_deg))) ** 3
    m2 = np.full_like(np.asarray(m1, float), 1.0)
    for _ in range(200):  # M2 = ((f / sin^3 i) (M1 + M2)^2)^(1/3)
        m2 = ((f / s3) * (m1 + m2) ** 2) ** (1 / 3)
    return m2


def phot(ids, tag):
    out = []
    for k in range(0, len(ids), 1999):
        out.append(query("SELECT source_id, ra, dec, phot_g_mean_mag AS g, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN "
                         f"({','.join(map(str, ids[k:k + 1999]))})", name=f"{tag}_{k}", timeout=300))
    return pd.concat(out, ignore_index=True)


def main(src="cc_dark_confirmed.csv", out="cc_dark_vet.csv"):
    c = pd.read_csv(RESULTS / src, dtype={"source_id": "int64"})
    if "robust2s" not in c:
        c["robust2s"] = np.nan
    # |K|: the phase-locked fit returns a signed K (the sign absorbs the omega ambiguity); a negative K gave
    # (K^3 < 0)^(1/3) = NaN for 9/23 #64h stars (2026-12-08). The #64f input happened to have K > 0 only.
    c["M2_spec"] = m2_spec(c.period, c.K_obs.abs(), c.eccentricity, c.inclination, c.m1_used)

    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[["source_id", "m1"]]
    b = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & a.period.between(30, 1500)].merge(m, on="source_id")
    b = b[b.m1.between(0.8, 1.4)].copy()
    b["M2"] = m2_dark((b.semi_major_axis / b.parallax) ** 3 / (b.period / 365.25) ** 2, b.m1)
    base = b[b.M2 < 0.6 * b.m1].sample(80, random_state=56)

    ph = phot(list(c.source_id) + list(base.source_id), "cc56_phot")
    rows = []
    for r in ph.itertuples():
        try:
            g = nuv(r.ra, r.dec)
        except Exception as e:
            g = {"n_galex": -1}
        rows.append({"source_id": r.source_id, "g": r.g, "bp_rp_gs": r.bp_rp, **g})
    u = pd.DataFrame(rows)
    u["nuv_g"] = u.nuv_mag - u.g
    bu = u[u.source_id.isin(base.source_id) & u.nuv_g.notna() & u.bp_rp_gs.between(0.6, 1.3)]
    p = np.polyfit(bu.bp_rp_gs, bu.nuv_g, 1)
    sc = float(np.std(bu.nuv_g - np.polyval(p, bu.bp_rp_gs)))
    print(f"baseline: {len(bu)} ordinary binaries with GALEX NUV; NUV-G = {p[0]:.2f} (BP-RP) + {p[1]:.2f}, scatter {sc:.2f} mag")
    c = c.merge(u, on="source_id", how="left")
    c["nuv_resid"] = c.nuv_g - np.polyval(p, c.bp_rp_gs)
    c["uv"] = np.select([c.nuv_g.isna(), (c.nuv_resid < -0.5) & (c.nuv_resid < -3 * sc), c.nuv_resid.abs() <= sc],
                        ["NO_GALEX", "UV_EXCESS", "NO_UV_EXCESS"], "UNCLEAR")

    tok = token()
    n_ctrl, _ = search('full:"5870569352746779008"', tok)
    print(f"ADS control Gaia BH2: {n_ctrl} papers")
    c["ads_n"] = [search(f'full:"{s}"', tok)[0] for s in c.source_id]
    save_csv(c, RESULTS / out)
    pd.set_option("display.width", 250)
    cols = ["source_id", "period", "eccentricity", "inclination", "g", "bp_rp_gs", "abs_g", "m1_used", "M2_dark", "M2_spec", "K_obs",
            "K_pred", "nuv_g", "nuv_resid", "uv", "ads_n", "robust2s"]
    print(c.sort_values("period")[cols].round(2).to_string(index=False))
    print(c.uv.value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:3])  # [input.csv output.csv]: #64f runs it on the new WD-mass companions
