"""Trial #84: spin-orbit synchronisation across DR4 binaries, a relationship between two independent Gaia products
(vari_rotation_modulation: 18.2M rotators; nss_two_body_orbit), pre-registered in this docstring before the query.
Copies Lurie+2017 (Kepler EBs: P_rot/P_orb vs P_orb; most binaries with P_orb < ~10 d are synchronised, a
sub-synchronous group sits at P_rot ~ 0.87 P_orb) and Simonian+2019 (rapid rotators are often tidally locked binaries).
Population: sources with a rotation period (best_rotation_period_fap < 0.01) and an NSS orbit (SB1, Orbital,
AstroSpectroSB1, EclipsingBinary). R = P_rot / P_orb.
Artefact control: for EclipsingBinary solutions, photometric modulation at P_orb or P_orb/2 can be the orbit itself
(ellipsoidal / reflection), so EB rows are reported separately and never used for SYNC_LONG.
Pre-registered relationship test: in P_orb bins, the fraction with |R - 1| < 0.1 (or |2R - 1| < 0.1 for half-period
aliases) against a null from shuffling P_rot among binaries in the same P_orb bin (1,000 shuffles). The relationship
is DETECTED if the excess over the null is significant (p < 0.001) for P_orb < 10 d and falls with P_orb.
Anomaly flags (non-EB solutions only): SYNC_LONG: P_orb > 30 d and |R - 1| < 0.05, beyond tidal reach (Lurie+2017 found
no synchronisation above ~10 d), each a candidate for an unseen inner companion, a spurious period or a rare
long-period locked system; ASYNC_SHORT: P_orb < 3 d (SB1) and R outside 0.8-1.25.
Output: results/sync_dr4.csv. Usage: python src/sync_dr4.py"""
import numpy as np
import pandas as pd
from colcheck import colcheck
from tap import RESULTS, query, save_csv

SPAN = 2**35 * 4**12 // 4
SQL = """SELECT r.source_id, r.best_rotation_period AS p_rot, r.best_rotation_period_fap AS fap, r.max_fit_amplitude AS amp,
 n.solution_type, n.period AS p_orb, n.eccentricity, n.significance
FROM gaiadr4.vari_rotation_modulation AS r JOIN gaiadr4.nss_two_body_orbit AS n ON n.source_id = r.source_id
WHERE r.source_id BETWEEN {lo} AND {hi} AND r.best_rotation_period_fap < 0.01
 AND n.solution_type IN ('SB1', 'Orbital', 'AstroSpectroSB1', 'EclipsingBinary')"""


def near(R, tol):
    return (np.abs(R - 1) < tol) | (np.abs(2 * R - 1) < tol)


def main():
    parts = []
    for p in range(48):
        d = query(SQL.format(lo=p * SPAN, hi=(p + 1) * SPAN - 1), name=f"sync84_{p}", mode="async", timeout=900)
        parts.append(d)
        print(f"  chunk {p}/48: {len(d)}", flush=True)
    t = pd.concat(parts, ignore_index=True)
    colcheck(t, ["p_rot", "p_orb", "fap"], where="sync84")
    t["R"] = t.p_rot / t.p_orb
    t["eb"] = t.solution_type == "EclipsingBinary"
    print(f"rotator + orbit rows {len(t)}; by type {t.solution_type.value_counts().to_dict()}", flush=True)
    rng = np.random.default_rng(84)
    bins = [0.2, 1, 3, 10, 30, 100, 300, 1000, 3000]
    for lab, s in (("non-EB", t[~t.eb]), ("EB", t[t.eb])):
        s = s.copy()
        s["bin"] = pd.cut(s.p_orb, bins)
        for b, g in s.groupby("bin", observed=True):
            if len(g) < 20:
                continue
            obs = near(g.R.values, 0.1).mean()
            null = np.array([near(rng.permutation(g.p_rot.values) / g.p_orb.values, 0.1).mean() for _ in range(1000)])
            p = (null >= obs).mean()
            print(f"  {lab} P_orb {b}: n {len(g)}, |R-1|<0.1 or half-alias {obs:.3f} vs null {null.mean():.3f}; p {max(p, 1e-3):.3g}")
    t["flag"] = ""
    t.loc[~t.eb & (t.p_orb > 30) & (np.abs(t.R - 1) < 0.05), "flag"] = "SYNC_LONG"
    t.loc[(t.solution_type == "SB1") & (t.p_orb < 3) & ~t.R.between(0.8, 1.25), "flag"] = "ASYNC_SHORT"
    print("flags:", t.flag.value_counts().to_dict())
    save_csv(t, RESULTS / "sync_dr4.csv")
    print("DONE")


if __name__ == "__main__":
    main()
