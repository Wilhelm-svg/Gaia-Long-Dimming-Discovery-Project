"""Trial #44b: rank the RV-anomaly population (results/rv_anomalies.csv) with the pre-registered rule and
attach a novelty check (SIMBAD via the IDIA mirror, 3" cone) to the top 200.
  keep: M_G > 3.5, 0.5 < BP-RP < 1.6 (FGK dwarfs), vbroad < 30 km/s or null, template Teff 4000-7000 K
  score = rv_amp / max(rv_err, 1)
  m2_min_1d: minimum companion mass (Msun) for P = 1 d from the mass function with K = rv_amp / 2 and
             M1 from M_G (rough main-sequence relation), as a lower bound for scale only.
Output: results/rv_top.csv. Usage: python src/rv_rank.py
"""
import numpy as np
import pandas as pd

from novelty import simbad_tap
from tap import RESULTS, save_csv

G = 6.674e-11
MSUN = 1.989e30


def m1_from_mg(mg):
    """Very rough main-sequence mass from M_G (Pecaut & Mamajek-like): 1.0 Msun at M_G 4.7, 0.7 at 6.5."""
    return np.clip(10 ** (-0.11 * (mg - 4.7)), 0.3, 1.6)


def m2_min(k_kms, p_days, m1):
    """Smallest M2 (Msun, sin i = 1) solving f(M) = P K^3 / (2 pi G) = M2^3 / (M1 + M2)^2."""
    f = p_days * 86400 * (k_kms * 1e3) ** 3 / (2 * np.pi * G) / MSUN
    m2 = np.full_like(np.asarray(f, float), 0.1)
    for _ in range(60):  # fixed-point iteration
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3)
    return m2


def main(top=200, robust=False):
    d = pd.read_csv(RESULTS / "rv_anomalies.csv", dtype={"source_id": "int64"})
    n0 = len(d)
    d = d[(d.abs_g > 3.5) & d.bp_rp.between(0.5, 1.6) & (d.vbroad.isna() | (d.vbroad < 30)) & d.t_teff.between(4000, 7000)].copy()
    d["score"] = d.rv_amp / d.rv_err.clip(lower=1)
    if robust:  # #44e: amplitude ranking selected single bad transits (29/30 ARTEFACT_LIKE in #44d)
        # rank by scatter, which one transit cannot inflate much; drop stars whose peak-to-peak is far
        # larger than their scatter (one transit with n ~ 30 gives amp/sd ~ 5.5; BH2 4.4; a sinusoid 2.8)
        d = d[d.rv_amp / d.rv_sd < 4.5].copy()
        d["score"] = d.rv_sd / d.rv_err.clip(lower=1)
    d["m1"] = m1_from_mg(d.abs_g)
    d["m2_min_1d"] = m2_min(d.rv_amp / 2, 1.0, d.m1)
    d = d.sort_values("score", ascending=False)
    print(f"population {n0}; FGK dwarfs after cuts {len(d)}")
    t = d.head(top).copy()
    rows = []
    for i in range(0, len(t), 40):
        c = t.iloc[i:i + 40]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {3/3600}))" for r in c.itertuples())
        rows += simbad_tap(f"SELECT main_id, otype, nbref, ra, dec FROM basic WHERE {circ}", timeout=120)
    s = pd.DataFrame(rows)
    best = []
    for r in t.itertuples():
        if len(s):
            sep = np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600
            m = s[sep < 3].assign(sep=sep[sep < 3]).sort_values("sep")
        else:
            m = s
        best.append({"source_id": r.source_id, "simbad_id": m.main_id.iloc[0] if len(m) else None,
                     "simbad_otype": m.otype.iloc[0] if len(m) else None, "simbad_nbref": m.nbref.iloc[0] if len(m) else None})
    t = t.merge(pd.DataFrame(best), on="source_id", how="left")
    save_csv(t, RESULTS / ("rv_top_robust.csv" if robust else "rv_top.csv"))
    print(t.simbad_otype.fillna("NOT_IN_SIMBAD").value_counts().head(15).to_string())
    cols = ["source_id", "gmag", "abs_g", "bp_rp", "rv_amp", "rv_err", "n_rv", "rv_span", "vbroad", "score", "m2_min_1d",
            "simbad_id", "simbad_otype"]
    print(t[cols].head(40).round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    import sys
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 200
    main(top=top, robust="--robust" in sys.argv)
