"""Independent verification for a short list of candidates (Principle 5).

For each source: AllWISE colours (W1-W2, W2-W3: IR excess, dust), NEOWISE W1/W2 light curve,
ASAS-SN Sky Patrol light curve, and Gaia DR4 epoch photometry if DataLink responds.
Writes results/verify/<source_id>.png (common time axis, MJD) and results/verify/summary.csv.
Usage: python src/verify.py <candidates.csv or .parquet> [max_n]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import asassn
import lightcurves
import wise
from tap import RESULTS

def gaia_mjd(t):
    """Gaia epoch times are BJD(TCB) - 2455197.5; convert to (approximate) MJD."""
    return np.asarray(t, float) + 2455197.5 - 2400000.5


def main(path, max_n=15):
    cand = pd.read_parquet(path) if str(path).endswith(".parquet") else pd.read_csv(path)
    if "status" in cand:  # NEW? plus 'not in VSX; SIMBAD unchecked' (SIMBAD mirror is timing out)
        cand = cand[cand["status"] != "known"]
    elif "uncatalogued" in cand:
        cand = cand[cand["uncatalogued"] == True]
    cand = cand.head(max_n)
    out = RESULTS / "verify"
    out.mkdir(parents=True, exist_ok=True)
    try:
        gaia_lcs = lightcurves.fetch(cand["source_id"].tolist())
    except Exception as e:
        print("Gaia DataLink unavailable:", str(e)[:120])
        gaia_lcs = {}
    rows = []
    for r in cand.itertuples():
        sid, ra, dec = int(r.source_id), float(r.ra), float(r.dec)
        row = {"source_id": sid, "gmag": getattr(r, "gmag", np.nan)}
        try:
            aw = wise.allwise(sid, ra, dec)
            row.update(w1=aw.get("w1mpro"), w2=aw.get("w2mpro"), w3=aw.get("w3mpro"),
                       w1_w2=(aw.get("w1mpro") or np.nan) - (aw.get("w2mpro") or np.nan),
                       w2_w3=(aw.get("w2mpro") or np.nan) - (aw.get("w3mpro") or np.nan))
        except Exception as e:
            row["wise_err"] = str(e)[:60]
        try:
            nw = wise.neowise(sid, ra, dec)
            nw = nw[(nw["qual_frame"] > 0)] if "qual_frame" in nw else nw
        except Exception as e:
            nw, row["neowise_err"] = pd.DataFrame(), str(e)[:60]
        try:
            a = asassn.fetch(sid, ra, dec, float(getattr(r, "pmra", np.nan)), float(getattr(r, "pmdec", np.nan)))
        except Exception as e:
            a, row["asassn_err"] = pd.DataFrame(), str(e)[:60]
        row["n_neowise"], row["n_asassn"] = len(nw), len(a)
        # Simple, explainable independent check: is the star variable in ASAS-SN beyond its own noise?
        # amplitude = 5-95% range of the best-sampled band; noise = median quoted error.
        # variable_in_asassn: amplitude > 5 x median error AND >= 50 detections (else "insufficient").
        if len(a) >= 50 and "band" in a:
            b = a["band"].value_counts().idxmax()
            s = a[a["band"] == b]
            amp = float(s["mag"].quantile(0.95) - s["mag"].quantile(0.05))
            err = float(s["mag_err"].median())
            row.update(asassn_band=b, asassn_amp=round(amp, 3), asassn_err=round(err, 3),
                       asassn_verdict="variable" if amp > 5 * err else "constant within noise")
        else:
            row["asassn_verdict"] = "insufficient ASAS-SN data (faint/crowded/not catalogued)"

        fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
        g = gaia_lcs.get(sid)
        if g is not None and "g_obs_time" in g:
            ax[0].plot(gaia_mjd(g["g_obs_time"]), g["g_mag"], "k.", ms=3, label="Gaia G")
            ax[0].plot(gaia_mjd(g["bp_obs_time"]), g["bp_mag"], "b.", ms=2, label="BP")
            ax[0].plot(gaia_mjd(g["rp_obs_time"]), g["rp_mag"], "r.", ms=2, label="RP")
        ax[0].set_title(f"Gaia DR4 {sid}  G={row['gmag']:.2f}", fontsize=9)
        if len(a) and "bjd" in a:  # ASAS-SN V3: quality-masked 5-sigma detections only
            for f, c in (("V", "g"), ("g", "c")):
                s = a[a["band"] == f]
                ax[1].plot(s["bjd"] - 2400000.5, s["mag"], ".", color=c, ms=2, label=f"ASAS-SN {f}")
        if len(nw):
            ax[2].plot(nw["mjd"], nw["w1mpro"], "m.", ms=3, label="NEOWISE W1")
            ax[2].plot(nw["mjd"], nw["w2mpro"], "y.", ms=3, label="W2")
        for x in ax:
            x.invert_yaxis()
            x.legend(fontsize=7, loc="best")
            x.axvspan(56863, 58868, color="0.9", zorder=-1)  # DR4 window 2014-07-25 .. 2020-01-20
        ax[2].set_xlabel("MJD (grey = Gaia DR4 window)")
        fig.tight_layout()
        fig.savefig(out / f"{sid}.png", dpi=100)
        plt.close(fig)
        rows.append(row)
        print(row, flush=True)
    pd.DataFrame(rows).to_csv(out / "summary.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15)
