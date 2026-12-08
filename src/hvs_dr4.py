"""Trial #80 (non-binary slot): high-velocity and possibly unbound stars with DR4 6-D phase-space data, pre-registered in
this docstring before the scan. Copies Marchetti+2019/2021/2022 (Gaia DR2/EDR3/DR3 high-velocity stars) and the
Boubert+2019 lesson that most DR2 'hypervelocity' candidates were bad radial velocities.

Selection (server side, 12 source_id chunks): radial_velocity present, parallax_over_error > 5, parallax > 0 and
(|RV| > 300 km/s or v_tan = 4.74 |pm| / parallax > 400 km/s).
Galactocentric velocity: astropy Galactocentric frame (R0 8.122 kpc, z_sun 20.8 pc, v_sun (12.9, 245.6, 7.78) km/s),
distance 1/(parallax + 0.017 mas) (DR3 zero point; the DR4 value is not known to us, flagged), 500 Monte Carlo draws
of parallax, proper motions and RV from their errors.
Classes: HIGH_V if P(v_GC > 450) > 0.9; UNBOUND_CANDIDATE if P(v_GC > 528 km/s) > 0.5 (local escape speed,
Deason+2019).
RV quality (Boubert+2019 lesson; a star failing any is RV_SUSPECT, never a candidate): rv_nb_transits >= 10;
external_apparent_grvs <= 12.5 (#44c/#55); all_source_rvs rv_chisq_pvalue > 0.01 (constant RV: no binary motion
can fake the systemic velocity); rv_renormalised_gof < 4.
Checks: C1 the |RV| distribution of the selection must not show a pile-up at the RV pipeline limits (+-1000 km/s);
C2 the v_GC distribution of RV-good stars should fall steeply above ~450 km/s (bound halo); a flat tail beyond
600 km/s would point to errors; C3 novelty: SIMBAD 2" J2000 and Gaia ids in cached arXiv texts.
Output: results/hvs_dr4.csv. Usage: python src/hvs_dr4.py"""
import numpy as np
import pandas as pd
import astropy.units as u
from astropy.coordinates import Galactocentric, SkyCoord, CartesianDifferential
from colcheck import colcheck
from tap import QueryError, RESULTS, query, save_csv

SPAN0 = 2**35 * 4**12
SQL = """SELECT source_id, ra, dec, l, b, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error,
 radial_velocity, radial_velocity_error, rv_nb_transits, external_apparent_grvs, rv_renormalised_gof,
 phot_g_mean_mag, bp_rp
FROM gaiadr4.gaia_source WHERE source_id BETWEEN {lo} AND {hi} AND radial_velocity IS NOT NULL
 AND parallax_over_error > 5 AND parallax > 0
 AND rv_nb_transits >= 10 AND external_apparent_grvs <= 12.5
 AND (ABS(radial_velocity) > 300 OR 4.74047 * SQRT(pmra*pmra + pmdec*pmdec) / parallax > 400)"""
# The two pre-registered RV quality gates (>= 10 transits, G_RVS <= 12.5) moved server-side on run 3: the dense
# bulge chunk 28 hit the 50,000-row cap twice and its halves were ABORTED by the server. Same final candidates
# (rows failing these gates could only ever be RV_SUSPECT), far fewer rows.
GC = Galactocentric(galcen_distance=8.122 * u.kpc, z_sun=20.8 * u.pc,
                    galcen_v_sun=CartesianDifferential([12.9, 245.6, 7.78] * u.km / u.s))


def vgc(ra, dec, plx, pmra, pmdec, rv):
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, distance=(1 / (plx + 0.017)) * u.kpc, pm_ra_cosdec=pmra * u.mas / u.yr,
                 pm_dec=pmdec * u.mas / u.yr, radial_velocity=rv * u.km / u.s).transform_to(GC)
    return np.sqrt(c.v_x ** 2 + c.v_y ** 2 + c.v_z ** 2).to(u.km / u.s).value


def main():
    parts = []
    # 48 HEALPix level-1 chunks: the first run's level-0 chunk 3 was ABORTED by the server and then hung on retry
    span = SPAN0 // 4

    def fetch(lo, hi, name):
        """Dense sky regions exceed the 50,000-row service cap (chunk 28, second run): split in halves until they fit."""
        try:
            return query(SQL.format(lo=lo, hi=hi), name=name, mode="async", timeout=900)
        except Exception as e:  # row cap OR server ABORT (dense bulge chunk 28 aborted even with the gates)
            if len(name) > len("hvs80q_28") + 5:  # at most 5 splits (1/32 of a chunk), then give up loudly
                raise
            mid = (lo + hi) // 2
            print(f"    {name} failed ({str(e)[:60]}); splitting", flush=True)
            return pd.concat([fetch(lo, mid, name + "a"), fetch(mid + 1, hi, name + "b")], ignore_index=True)

    for p in range(48):
        if p in (28, 29, 30, 31):  # bulge chunks: server ABORTs after long timeouts, so pre-split into 8 parts
            sub = span // 8
            d = pd.concat([fetch(p * span + k * sub, p * span + (k + 1) * sub - 1 if k < 7 else (p + 1) * span - 1, f"hvs80q_{p}_{k}")
                           for k in range(8)], ignore_index=True)
        else:
            d = fetch(p * span, (p + 1) * span - 1, f"hvs80q_{p}")
        print(f"  chunk {p}/48: {len(d)}", flush=True)
        parts.append(d)
    t = pd.concat(parts, ignore_index=True)
    colcheck(t, ["parallax", "pmra", "radial_velocity", "radial_velocity_error", "rv_nb_transits", "external_apparent_grvs",
                 "rv_renormalised_gof"], where="hvs80", allow_null=("external_apparent_grvs", "rv_renormalised_gof"))
    print(f"selected {len(t)}; |RV| > 900: {int((t.radial_velocity.abs() > 900).sum())} (C1 pile-up check)", flush=True)
    t["v_gc_nom"] = vgc(t.ra.values, t.dec.values, t.parallax.values, t.pmra.values, t.pmdec.values, t.radial_velocity.values)
    t = t[t.v_gc_nom > 350].reset_index(drop=True)  # Monte Carlo only where it can matter
    print(f"nominal v_GC > 350: {len(t)}", flush=True)
    rng = np.random.default_rng(80)
    n = 500
    P450, P528, med = [], [], []
    for r in t.itertuples():
        plx = rng.normal(r.parallax, r.parallax_error, n)
        plx = np.where(plx > 0.01, plx, np.nan)
        v = vgc(np.full(n, r.ra), np.full(n, r.dec), plx, rng.normal(r.pmra, r.pmra_error, n),
                rng.normal(r.pmdec, r.pmdec_error, n), rng.normal(r.radial_velocity, r.radial_velocity_error, n))
        v = v[np.isfinite(v)]
        P450.append((v > 450).mean()), P528.append((v > 528).mean()), med.append(np.median(v))
    t["v_gc_med"], t["p450"], t["p528"] = med, P450, P528
    ids = t[t.p450 > 0.5].source_id.tolist()
    rs = pd.concat([query("SELECT source_id, rv_chisq_pvalue, rv_amplitude_robust FROM gaiadr4.all_source_rvs WHERE source_id IN ("
                          + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"hvs80_rv_{i}_{len(ids)}") for i in range(0, len(ids), 1999)]) \
        if ids else pd.DataFrame(columns=["source_id", "rv_chisq_pvalue", "rv_amplitude_robust"])
    t = t.merge(rs, on="source_id", how="left")
    good = (t.rv_nb_transits >= 10) & (t.external_apparent_grvs <= 12.5) & (t.rv_chisq_pvalue > 0.01) & (t.rv_renormalised_gof < 4)
    t["rv_good"] = good
    t["cls"] = np.where(t.p528 > 0.5, "UNBOUND_CANDIDATE", np.where(t.p450 > 0.9, "HIGH_V", "-"))
    t.loc[(t.cls != "-") & ~good, "cls"] = "RV_SUSPECT"
    g = t[good]
    h = np.histogram(g.v_gc_med, bins=[300, 400, 450, 500, 550, 600, 700, 1000, 3000])[0]
    print(f"C2 v_GC histogram (RV-good) 300|400|450|500|550|600|700|1000|3000: {h.tolist()}")
    print("classes:", t.cls.value_counts().to_dict())
    save_csv(t, RESULTS / "hvs_dr4.csv")
    print("DONE")


if __name__ == "__main__":
    main()
