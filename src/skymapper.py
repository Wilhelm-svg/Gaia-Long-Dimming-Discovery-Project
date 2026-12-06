"""Southern verification channel: SkyMapper Southern Survey DR4 epoch photometry (2014-2021).

Why: our novelty gap (dec < -30, 2014-2018) is where ZTF is blind and ASAS-SN is too shallow for
G > ~17. SkyMapper DR4 (public TAP, no account) has uvgriz PSF photometry of the southern sky to
~19-20 mag with a few epochs per filter, several of them inside the Gaia DR4 window.

compare() states Gaia's G change at each SkyMapper epoch from the two Gaia epochs that bracket it
(<= MAX_GAP days apart). Gaia is "faint" there only if BOTH brackets have dG >= 0.5, and "at
baseline" only if both have |dG| < 0.2 (no interpolation across a state change). dG is relative to
the 20th percentile of Gaia G (trial #28; #27 used the median). Then, per SkyMapper filter:
  - baseline = median of SkyMapper epochs taken while Gaia was at baseline; a filter with no such
    epoch is not used.
  - verdict SM_CONFIRMS   : an epoch with Gaia dG >= 0.5 shows a SkyMapper fade >= 0.2 mag and >= 3 sigma
            SM_CONTRADICTS: an epoch with Gaia dG >= 0.5 where the SkyMapper fade, at its 3-sigma upper
                            bound, is < 0.3 x dG (ISM dust in i/z still gives about 0.5-0.7 x dG)
            SM_NO_OVERLAP : no SkyMapper epoch both in Gaia's faint state and with a baseline in that filter
Validation: trial_log #27. Cached per source in data/skymapper/<source_id>.csv.
"""
import io
import time

import numpy as np
import pandas as pd
import requests

from tap import DATA

TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
SDIR = DATA / "skymapper"
MAX_GAP = 200.0  # max days between the two Gaia epochs bracketing a SkyMapper epoch
GAIA_T0 = 2455197.5  # Gaia epoch-photometry time is BJD(TCB) - 2455197.5
MJD_TO_JD = 2400000.5


def _q(adql, timeout=120):
    for attempt in range(3):
        try:
            r = requests.post(TAP, timeout=timeout, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                                          "FORMAT": "csv", "QUERY": adql})
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text))
        except Exception:
            if attempt == 2:
                raise
            time.sleep(10 * (attempt + 1))


def clean(p):
    """Keep good epochs and add MJD. Note p["flags"], not p.flags: the latter is pandas' DataFrame.flags."""
    p = p[(p["flags"] <= 3) & (p["nimaflags"] == 0) & np.isfinite(p["mag_psf"])].copy()
    # image_id encodes the UT start of the exposure as YYYYMMDDhhmmss
    ts = pd.to_datetime(p["image_id"].astype("int64").astype(str), format="%Y%m%d%H%M%S", utc=True)
    p["mjd"] = (ts - pd.Timestamp("1858-11-17", tz="UTC")).dt.total_seconds() / 86400.0
    return p


def fetch(source_id, ra, dec, radius_arcsec=2.0):
    """Nearest SkyMapper DR4 object within radius; its epoch photometry (flags <= 3, nimaflags == 0)."""
    SDIR.mkdir(parents=True, exist_ok=True)
    f = SDIR / f"{int(source_id)}.csv"
    if f.exists():
        return pd.read_csv(f)
    m = _q(f"SELECT object_id, raj2000, dej2000, DISTANCE(POINT('ICRS', raj2000, dej2000), "
           f"POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM dr4.master WHERE 1=CONTAINS("
           f"POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {ra}, {dec}, {radius_arcsec / 3600}))")
    if len(m) == 0:
        p = pd.DataFrame(columns=["object_id", "sep", "filter", "mag_psf", "e_mag_psf", "mjd"])
    else:
        best = m.sort_values("sep").iloc[0]
        p = _q(f"SELECT image_id, filter, flags, nimaflags, mag_psf, e_mag_psf FROM dr4.photometry "
               f"WHERE object_id = {int(best.object_id)}")
        p = clean(p)
        p["object_id"], p["sep"] = int(best.object_id), float(best.sep)
        p["n_master_within_r"] = len(m)
    p.to_csv(f, index=False)
    return p


def compare(sm, gaia_t, gaia_g):
    """sm: fetch() output; gaia_t: Gaia epoch-photometry times (BJD - 2455197.5); gaia_g: G mags."""
    ok = np.isfinite(gaia_t) & np.isfinite(gaia_g)
    gt, gg = np.asarray(gaia_t, float)[ok], np.asarray(gaia_g, float)[ok]
    out = {"sm_n": len(sm), "verdict": "SM_NO_OVERLAP"}
    if len(sm) == 0 or len(gg) < 10:
        out["verdict"] = "SM_NO_DATA" if len(sm) == 0 else "SM_NO_OVERLAP"
        return out, pd.DataFrame()
    # Bright-side baseline (20th percentile), as in alert_census. The median (trial #27) moves into
    # the fade for long events, so true baseline epochs stopped counting as baseline (Gaia19bis).
    g_base = float(np.quantile(gg, 0.2))
    o = np.argsort(gt)
    gt, gg = gt[o], gg[o]
    t_sm = sm.mjd.to_numpy(float) + MJD_TO_JD - GAIA_T0
    j = np.searchsorted(gt, t_sm)  # Gaia epochs gt[j-1] <= t_sm < gt[j]
    inside = (j > 0) & (j < len(gt))
    jj = np.clip(j, 1, len(gt) - 1)
    d0, d1 = gg[jj - 1] - g_base, gg[jj] - g_base
    e = sm.assign(gap=np.where(inside, gt[jj] - gt[jj - 1], np.inf), dG=(d0 + d1) / 2,
                  g_faint=np.minimum(d0, d1) >= 0.5, g_base_state=np.maximum(np.abs(d0), np.abs(d1)) < 0.2)
    e = e[e.gap <= MAX_GAP].copy()
    rows = []
    for band, b in e.groupby("filter"):
        base = b[b.g_base_state]
        faint = b[b.g_faint]
        if len(base) == 0 or len(faint) == 0:
            continue
        m0, s0 = float(base.mag_psf.median()), float(base.e_mag_psf.median())
        for r in faint.itertuples():
            d = r.mag_psf - m0
            sig = np.hypot(r.e_mag_psf, s0)
            rows.append({"filter": band, "mjd": r.mjd, "dG": r.dG, "dSM": d, "sig": sig,
                         "n_base": len(base), "baseline_mag": m0})
    pairs = pd.DataFrame(rows)
    out.update(verdict_of(pairs))
    return out, pairs


MIN_FILTERS = 2  # trial #33: a real fade dims every filter; one faint filter happens by chance ~12% (#27b, #28)


def verdict_of(pairs, min_filters=MIN_FILTERS):
    """Verdict from faint-state pairs (also used on a subset of pairs, e.g. only injected epochs).
    CONFIRMS needs confirming pairs in >= min_filters different filters (1 = the #27/#28 rule)."""
    if len(pairs) == 0:
        return {"verdict": "SM_NO_OVERLAP"}
    conf = (pairs.dSM >= 0.2) & (pairs.dSM >= 3 * pairs.sig)
    contra = (pairs.dSM + 3 * pairs.sig) < 0.3 * pairs.dG
    n_conf_filters = pairs[conf]["filter"].nunique()
    return {"sm_pairs": len(pairs), "sm_max_dG": round(float(pairs.dG.max()), 2),
            "sm_max_dSM": round(float(pairs.dSM.max()), 2), "sm_conf_filters": int(n_conf_filters),
            "verdict": "SM_CONFIRMS" if n_conf_filters >= min_filters
            else ("SM_CONTRADICTS" if contra.any() else "SM_WEAK")}
