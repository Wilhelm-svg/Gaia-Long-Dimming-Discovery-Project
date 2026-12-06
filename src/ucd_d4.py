"""Track D4 (pre-registered, trial_log #21): H-alpha excursions coincident with photometric brightening
at the same Gaia transit. Absorption-tail excursions (z >= +5, unphysical for UCDs) are the null control.
Writes results/ucd_d4_events.csv.
"""
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

import lightcurves
from tap import CACHE, DATA, RESULTS
from ucd_halpha import robust_sd

Z = 5.0


def main():
    ep = pd.read_parquet(DATA / "ucd_halpha_fixed.parquet").rename(
        columns={"ew_espucd_halpha": "ew", "ew_espucd_halpha_uncertainty": "unc"})
    ep = ep[ep.ew.notna() & (ep.unc > 0) & (ep.flags_espucd <= 3)].copy()
    ep = ep[ep.groupby("source_id").ew.transform("size") >= 8]
    ep["med"] = ep.groupby("source_id").ew.transform("median")
    ep["z"] = (ep.ew - ep.med) / np.sqrt(ep.unc ** 2 + 0.680 ** 2)  # s0 from ucd_halpha.py (#20b)
    ev = ep[ep.z.abs() >= Z].copy()
    ev["kind"] = np.where(ev.z < 0, "emission", "absorption")
    ids = sorted(ev.source_id.unique().tolist())
    print(f"events {len(ev)} ({(ev.kind == 'emission').sum()} em / {(ev.kind == 'absorption').sum()} abs), sources {len(ids)}", flush=True)
    lcs = {}
    # 50-id DataLink calls time out (all 6 failed 2026-12-06); 6-id calls succeeded earlier, so use 10.
    for i in range(0, len(ids), 10):
        try:
            lcs.update(lightcurves.fetch(ids[i:i + 10], chunk=10))
        except Exception as e:
            print("DataLink chunk", i, "failed:", str(e)[:100], flush=True)
        print("light curves", len(lcs), flush=True)
    rows = []
    for r in ev.itertuples():
        lc = lcs.get(int(r.source_id))
        row = {"source_id": r.source_id, "transit_id": r.transit_id, "kind": r.kind, "z": r.z, "ew": r.ew, "med_ew": r.med}
        if lc is not None and "transit_id" in lc:
            same = lc[lc.transit_id == r.transit_id]
            for b in ("g", "bp", "rp"):
                m = f"{b}_mag"
                base, mad = lc[m].median(), robust_sd(lc[m])
                v = same[m].iloc[0] if len(same) else np.nan
                row[f"d_{b}"], row[f"mad_{b}"] = v - base, mad
            row["has_phot"] = bool(np.isfinite(row["d_g"]) and np.isfinite(row["d_bp"]))
        else:
            row["has_phot"] = False
        rows.append(row)
    d = pd.DataFrame(rows)
    for c in ("d_g", "d_bp", "d_rp", "mad_g", "mad_bp", "mad_rp"):  # columns absent if no light curve arrived
        if c not in d:
            d[c] = np.nan
    print("events with photometry:", int(d.has_phot.sum()), flush=True)
    d["brighten"] = d.has_phot & (d.d_bp < -3 * d.mad_bp) & (d.d_g < -2 * d.mad_g)
    d.to_csv(RESULTS / "ucd_d4_events.csv", index=False)
    t = d[d.has_phot].groupby("kind").brighten.agg(["sum", "size"])
    print(t.to_string())
    a, n_a = int(t.loc["emission", "sum"]), int(t.loc["emission", "size"])
    b, n_b = int(t.loc["absorption", "sum"]), int(t.loc["absorption", "size"])
    p = fisher_exact([[a, n_a - a], [b, n_b - b]], alternative="greater").pvalue
    print(f"D4: emission {a}/{n_a} = {a / n_a:.3f} vs absorption {b}/{n_b} = {b / n_b:.3f}; Fisher p = {p:.2e} -> "
          f"{'PASS' if p < 0.01 else 'FAIL'}")
    print(f"expected false two-channel emission events ~ {b / n_b * n_a:.1f}")
    print(d[(d.kind == "emission") & d.brighten].sort_values("z").to_string())
    print("DONE")


if __name__ == "__main__":
    main()
