"""Trial #81: long-period eclipsing binaries confirmed by an independent DR4 orbit at the same period, pre-registered
in this docstring before the selection ran.
Why: eclipses at P > 30 d are rare (eclipse probability ~ R/a), and the class includes the disk occulters we started
with (epsilon Aur, EE Cep, ASASSN-21co, Gaia17bpp; ML resources list section 2/4). Most DR4 'EB' solutions at
P ~ 100-200 d are probably ellipsoidal red giants (the period histogram rises from 30 to 150 d, which real eclipsers
cannot do: #81 size check). An independent orbit (Orbital / AstroSpectroSB1 / SB1) at the same period confirms the
binary period; for an Orbital or ASB1 solution the astrometric inclination is an independent geometric test:
real eclipsers must be close to edge-on.
Selection: EclipsingBinary period P_EB > 30 d and an orbit solution with 0.95 < P_orb / P_EB < 1.05 or
1.9 < P_orb/P_EB < 2.1 (EB periods are sometimes halved/doubled).
Pre-registered test: among pairs with an astrometric inclination, fraction with |cos i| < 0.2 (i within ~12 deg
of 90) must exceed the baseline (random Orbital solutions at P 30-1000 d, isotropic ~0.2) by > 0.2 with
Fisher p < 0.001; if so, rows with |cos i| < 0.2 are CONFIRMED_EDGE_ON eclipsers, rows with |cos i| > 0.5 are
GEOMETRY_CONFLICT (eclipse impossible unless the companion is huge: disk candidates, or a wrong EB class).
Novelty and host type follow (#81b). Output: results/lpeb_dr4.csv. Usage: python src/lpeb_dr4.py"""
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from colcheck import colcheck
from tap import DATA, RESULTS, query, save_csv


def incl(ids, tag):
    ids = list(ids)
    return pd.concat([query("SELECT source_id, solution_type, inclination FROM gaiadr4.nss_two_body_orbit WHERE solution_type IN "
                            "('Orbital', 'AstroSpectroSB1') AND source_id IN (" + ",".join(map(str, ids[i:i + 1999])) + ")",
                            name=f"lpeb81_{tag}_{i}_{len(ids)}") for i in range(0, len(ids), 1999)], ignore_index=True)


def main():
    o = pd.read_parquet(DATA / "dr4_nss_orbits.parquet")
    eb = o[(o.solution_type == "EclipsingBinary") & (o.period > 30)][["source_id", "period"]].rename(columns={"period": "p_eb"})
    orb = o[o.solution_type.isin(["Orbital", "AstroSpectroSB1", "SB1"])][["source_id", "solution_type", "period", "eccentricity", "significance"]]
    j = eb.merge(orb, on="source_id")
    j["ratio"] = j.period / j.p_eb
    j = j[j.ratio.between(0.95, 1.05) | j.ratio.between(1.9, 2.1)].copy()
    print(f"EB P > 30 d: {len(eb)}; with a same-period (or 2x) orbit: {len(j)} ({j.source_id.nunique()} sources); types {j.solution_type.value_counts().to_dict()}", flush=True)
    ii = incl(j.source_id.unique(), "c")
    j = j.merge(ii, on=["source_id", "solution_type"], how="left")
    a = o[(o.solution_type == "Orbital") & o.period.between(30, 1000) & (o.significance >= 20)].sample(5000, random_state=81)
    b = incl(a.source_id, "b")
    colcheck(b, ["inclination"], where="lpeb81 baseline")
    cb = np.abs(np.cos(np.radians(b.inclination.dropna())))
    t = j[j.inclination.notna()]
    ct = np.abs(np.cos(np.radians(t.inclination)))
    k, n, k0, n0 = int((ct < 0.2).sum()), len(ct), int((cb < 0.2).sum()), len(cb)
    p = fisher_exact([[k, n - k], [k0, n0 - k0]], alternative="greater")[1] if n else np.nan
    ok = n and (k / n - k0 / n0 > 0.2) and p < 0.001
    print(f"TEST: |cos i| < 0.2 in {k}/{n} = {k / max(n, 1):.3f} vs baseline {k0}/{n0} = {k0 / n0:.3f}; Fisher p {p:.2g} -> {'PASS' if ok else 'FAIL'}")
    j["cos_i"] = np.abs(np.cos(np.radians(j.inclination)))
    j["geom"] = np.where(j.cos_i < 0.2, "CONFIRMED_EDGE_ON", np.where(j.cos_i > 0.5, "GEOMETRY_CONFLICT", np.where(j.inclination.isna(), "NO_ASTROMETRY", "MID")))
    print("geometry:", j.drop_duplicates("source_id").geom.value_counts().to_dict())
    print(f"P_EB of CONFIRMED_EDGE_ON: {j[j.geom == 'CONFIRMED_EDGE_ON'].p_eb.describe().round(1).to_dict()}")
    save_csv(j, RESULTS / "lpeb_dr4.csv")
    print("DONE")


if __name__ == "__main__":
    main()
