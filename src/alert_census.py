"""Census of fading Gaia Science Alerts inside the DR4 window, measured with DR4 epoch photometry.

Why this track (docs/strategy_review_2026-12-06c.md): 652 of 798 fading alerts in the DR4 window are
still class 'unknown' in the alert index, no population study of fading alerts was found
(docs/kb/06), and alerts are human-vetted, so the artefact rate that dominates the all-sky search
(about 68% bogus, SNAD) is largely removed. Manual vetting of 10 found 3 with no follow-up and 2
uncertain (docs/manual_alert_vetting.md).

Steps: select fading stellar alerts -> match to DR4 within 1" -> DR4 context (gaia_source, ap_xp)
-> G event features from the alert light curve (2014 to end of mission) -> colour slope from DR4
epoch photometry where cached -> triage labels.
Output: results/alert_census.csv (scope dr4) or results/alert_census_post.csv (scope post: alerts
after 2020-01-20; no DR4 epochs, so no colour slope). Labels are descriptive triage, not classifications.
Usage: python src/alert_census.py [dr4|post]
"""
import hashlib

import numpy as np
import pandas as pd

import alert_lc
import lightcurves
from tap import DATA, RESULTS, query

FADE = r"\bfad|\bdim|\bdip|declin|\bdrop|\bdecreas"
# Acronyms are matched case-sensitively as whole words: case-insensitive "Ia\b" matched "Gaia", "SN"
# matched "ASASSN" and "agn" matched "magnitudes", silently dropping 111+ stellar alerts (2026-12-06).
EXTRAGAL_ACR = r"\b(?:SNe?|QSOs?|AGNs?|BL ?Lac|Ia|II[bnPL]?|TDE)\b"
EXTRAGAL_WORDS = r"supernova|quasar|blazar|galaxy|seyfert|nuclear|microlens"


def extragalactic(s):
    s = s.fillna("")
    return s.str.contains(EXTRAGAL_ACR, regex=True) | s.str.contains(EXTRAGAL_WORDS, case=False, regex=True)
DR4_START, DR4_END = "2014-07-25", "2020-01-20"
ISM_SLOPE = 0.52  # d(BP-RP)/dG for ISM-like dust in front of a G/K star (docs/kb/07 sect. 0)


def select_alerts(scope="dr4"):
    """scope 'dr4': alert dated inside the DR4 window (DR4 epoch colours possible).
    scope 'post': alert dated after the DR4 window (G from the alert light curve only)."""
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    a["Date"] = pd.to_datetime(a["Date"], errors="coerce")
    com, cls = a.Comment.fillna(""), a.Class.fillna("")
    if scope == "scan":
        # Fades found by the light-curve scan of all stellar alerts (src/alert_scan.py) that the
        # comment-word census missed (e.g. Gaia17bpp, alerted as a rise).
        s = pd.read_csv(RESULTS / "alert_scan.csv")
        # Trial #36: without the comment filter, LONG_STATE is dominated by outbursts (Cody M < -0.25,
        # 376/382 in the first 1,587 scanned); keep the dipping side only (M > 0.25; all 7 controls >= 0.70).
        s = s[s.triage.isin(["SINGLE_EVENT", "LONG_STATE", "REPEATER"]) & (s.depth >= 0.8) & (s.asym_m > 0.25)]
        done = set()
        for f in ("alert_census.csv", "alert_census_post.csv"):
            if (RESULTS / f).exists():
                done |= set(pd.read_csv(RESULTS / f, usecols=["Name"]).Name)
        return a[a.Name.isin(set(s.Name) - done)].reset_index(drop=True)
    if scope == "weird":
        # Trial #41: top 2% unsupervised-RF weirdness (src/weirdness.py), not already in a census scope.
        # Only the dipping ones (Cody M > 0.25, depth >= 0.8, as #36) can be tested by the fade chain.
        w = pd.read_csv(RESULTS / "weirdness.csv")
        w = w[w.pct >= 98]
        w = w[(w.asym_m > 0.25) & (w.depth >= 0.8)]
        done = set()
        for f in ("alert_census.csv", "alert_census_post.csv", "alert_census_scan.csv"):
            if (RESULTS / f).exists():
                done |= set(pd.read_csv(RESULTS / f, usecols=["Name"]).Name)
        return a[a.Name.isin(set(w.Name) - done)].reset_index(drop=True)
    win = (a.Date >= DR4_START) & (a.Date <= DR4_END) if scope == "dr4" else (a.Date > DR4_END)
    m = win & com.str.contains(FADE, case=False, regex=True) \
        & (a.AlertMag - a.HistoricMag >= 0.5) & ~extragalactic(com) & ~extragalactic(cls)
    return a[m].reset_index(drop=True)


def _key(values):
    """Cache-name suffix from the query inputs, so a changed selection can never reuse a stale chunk."""
    return hashlib.sha1(",".join(str(v) for v in values).encode()).hexdigest()[:10]


def match_dr4(t, tag="census"):
    """Brightest DR4 source within 1" of each alert position (same rule as V1, trial #23a)."""
    parts = []
    for i in range(0, len(t), 25):
        c = t.iloc[i:i + 25]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.RaDeg},{r.DecDeg},{1 / 3600}))"
                           for r in c.itertuples())
        parts.append(query(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE {circ}",
                           name=f"{tag}_pos_{_key(c.Name)}"))
    g = pd.concat(parts, ignore_index=True)
    sid = []
    for r in t.itertuples():
        sep = np.hypot((g.ra - r.RaDeg) * np.cos(np.radians(r.DecDeg)), g.dec - r.DecDeg) * 3600
        m1 = g[sep < 1.0]
        sid.append(int(m1.sort_values("phot_g_mean_mag").source_id.iloc[0]) if len(m1) else None)
    t = t.assign(source_id=pd.array(sid, dtype="Int64"))
    return t[t.source_id.notna()].astype({"source_id": "int64"}).reset_index(drop=True)


def dr4_context(ids, tag="census"):
    """gaia_source columns, plus GSP-Phot extinction/Teff from ap_xp when available. ap_xp is a separate
    query because the ARI mirror has no ap_xp table: when ESA is down (503, 2026-12-07) the census
    still runs, with NaN extinction (abs_g then uses A_G = 0 and bp_rp0 = bp_rp)."""
    parts = []
    for i in range(0, len(ids), 400):
        s = ",".join(str(x) for x in ids[i:i + 400])
        g = query(f"""SELECT source_id, ra, dec, l, b, phot_g_mean_mag AS gmag, bp_rp,
            parallax, parallax_over_error AS plx_snr, ruwe, ipd_frac_multi_peak AS ipd_mp,
            phot_variable_best_class AS best_class
            FROM gaiadr4.gaia_source WHERE source_id IN ({s})""", name=f"{tag}_gs_{_key(ids[i:i + 400])}")
        try:
            a = query(f"""SELECT source_id, ag_gspphot AS ag, abp_gspphot AS abp, arp_gspphot AS arp,
                teff_gspphot AS teff FROM gaiadr4.ap_xp WHERE source_id IN ({s})""",
                      name=f"{tag}_ap_{_key(ids[i:i + 400])}", retries=2)
        except Exception as e:
            print(f"  ap_xp unavailable ({str(e)[:60]}): extinction left NaN", flush=True)
            a = pd.DataFrame(columns=["source_id", "ag", "abp", "arp", "teff"])
        parts.append(g.merge(a, on="source_id", how="left"))
    return pd.concat(parts, ignore_index=True)


def _runs(mask, t, recovered, min_gap=60.0):
    """Number of separate faint episodes. Consecutive faint epochs start a new episode only if more
    than min_gap days separate them AND the star is back near baseline (`recovered`) for >= 2
    epochs in between. Without the recovery condition, noise around the faint threshold split one
    event into many (169/277 alerts were REPEATER in the first census run)."""
    idx = np.flatnonzero(mask)
    if len(idx) == 0:
        return 0
    n = 1
    for a, b in zip(idx[:-1], idx[1:]):
        if t[b] - t[a] > min_gap and recovered[a + 1:b].sum() >= 2:
            n += 1
    return n


def event_features(lc, rng=None):
    """Event features from one DR4 epoch light curve (data/lc/<id>.parquet format)."""
    rng = rng or np.random.default_rng(0)
    d = lc[np.isfinite(lc.g_mag) & np.isfinite(lc.g_obs_time)].sort_values("g_obs_time")
    t, g = d.g_obs_time.to_numpy(float), d.g_mag.to_numpy(float)
    f = {"n_g": len(g)}
    if len(g) < 10:
        return f
    base = float(np.quantile(g, 0.2))  # bright side: a fade must not move the baseline
    faint = g > base + 0.5
    tf = t[faint]
    # Flux-asymmetry M (Cody+2014, arXiv:1401.6582) in magnitudes: > 0.25 dipping, < -0.25 bursting,
    # in between symmetric. Same boundaries as the DR4 YSO module (Audard+2026).
    lo, hi = np.quantile(g, [0.1, 0.9])
    asym_m = (np.mean(g[(g <= lo) | (g >= hi)]) - np.median(g)) / np.std(g) if np.std(g) > 0 else 0.0
    f.update(g_base=round(base, 3), depth=round(float(np.sort(g)[-2] - base), 3),  # 2nd-faintest point
             asym_m=round(float(asym_m), 3), n_faint=int(faint.sum()), frac_faint=round(float(faint.mean()), 3),
             faint_span_d=round(float(tf.max() - tf.min()), 1) if len(tf) else 0.0,
             n_episodes=_runs(faint, t, g < base + 0.2), starts_faint=bool(faint[:3].all()), ends_faint=bool(faint[-3:].all()),
             t_first_faint=round(float(tf.min()), 1) if len(tf) else np.nan)
    # Colour during the fade: same rules as scratch/kb07_colour.py (S/N > 4, drop >1 mag band outliers).
    if "bp_mag" not in d:  # alert light curves have G only
        return f
    c = d[(d.bp_flux_over_error > 4) & (d.rp_flux_over_error > 4)
          & np.isfinite(d.bp_mag) & np.isfinite(d.rp_mag)].copy()
    if len(c) >= 10:
        b = c[c.g_mag < base + 0.15]
        if len(b) >= 3:
            dG = c.g_mag - b.g_mag.median()
            dBP, dRP = c.bp_mag - b.bp_mag.median(), c.rp_mag - b.rp_mag.median()
            ok = ((dRP - dG).abs() < 1) & ((dBP - dG).abs() < 1)
            x, y = dG[ok].to_numpy(), (dBP - dRP)[ok].to_numpy()
            if (x > 0.5).sum() >= 3:
                sl = np.polyfit(x, y, 1)[0]
                bs = [np.polyfit(x[i], y[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(300))]
                f.update(col_slope=round(float(sl), 3), col_slope_err=round(float(np.std(bs)), 3),
                         n_col_faint=int((x > 0.5).sum()))
    return f


def triage(r):
    if not np.isfinite(r.get("depth", np.nan)) or r["n_faint"] < 3 or r["depth"] < 0.5:
        return "NO_FADE_IN_LC"  # alert not reproduced by >= 3 faint epochs in its light curve
    if abs(r["asym_m"]) <= 0.25:
        return "SYMMETRIC_VAR"  # varies both ways about its median (pulsator-like), not a fade from a level
    if r["starts_faint"] or r["ends_faint"] or r["asym_m"] < -0.25:
        return "LONG_STATE"  # faint at a window edge or most of the time: needs an external baseline
    return "REPEATER" if r["n_episodes"] >= 2 else "SINGLE_EVENT"


def colour_label(r):
    s, e, exp = r.get("col_slope", np.nan), r.get("col_slope_err", np.nan), r.get("ism_slope", ISM_SLOPE)
    if not np.isfinite(s) or e > 0.25:
        return "NA"
    ratio = s / exp
    return "GREY" if ratio < 0.35 else ("PARTIAL" if ratio < 0.75 else "DUST_LIKE")


def main(scope="dr4"):
    t = select_alerts(scope)
    print(f"fading stellar alerts ({scope}): {len(t)}", flush=True)
    t = match_dr4(t, tag="census" if scope == "dr4" else f"census_{scope}")
    print(f"matched to DR4 within 1\": {len(t)}", flush=True)
    ctx = dr4_context(t.source_id.tolist())
    t = t.merge(ctx, on="source_id", how="left")
    # G-band event features from the alert light curves (2014 to end of mission; fast to fetch).
    # Colour features from DR4 epoch photometry where it is already cached (DataLink is slow);
    # run lightcurves.fetch on the shortlist to fill in the rest.
    rng = np.random.default_rng(20261206)
    feats = []
    for k, r in enumerate(t.itertuples()):
        try:
            f = event_features(alert_lc.fetch(r.Name), rng)
        except Exception as e:
            f = {"n_g": 0, "lc_err": str(e)[:80]}
        dr4 = lightcurves.LC / f"{r.source_id}.parquet"
        if dr4.exists():
            c = event_features(pd.read_parquet(dr4), rng)
            f.update({k2: c[k2] for k2 in ("col_slope", "col_slope_err", "n_col_faint") if k2 in c})
            f["n_g_dr4"] = c.get("n_g", 0)
        feats.append({"source_id": r.source_id, **f})
        if (k + 1) % 50 == 0:
            print(f"  light curves {k + 1}/{len(t)}", flush=True)
    t = t.merge(pd.DataFrame(feats), on="source_id", how="left")
    ag = t.ag.where(t.ag > 0.05)
    t["ism_slope"] = ((t.abp - t.arp) / ag).fillna(ISM_SLOPE)
    t["abs_g"] = np.where(t.plx_snr > 3, t.g_base + 5 * np.log10(t.parallax.clip(lower=1e-3) / 100) - ag.fillna(0), np.nan)
    has = t.n_g.fillna(0) >= 10
    t["triage"] = np.where(has, t.apply(lambda r: triage(r) if r.n_g >= 10 else "", axis=1), "NO_LC")
    t["colour"] = t.apply(colour_label, axis=1)
    # abs_g is dereddened, so the colour must be too (kb/09: mixing them made Gaia19dpn look 1 mag
    # over-luminous). Without a GSP-Phot extinction both are left reddened.
    t["bp_rp0"] = (t.bp_rp - (t.abp - t.arp).where(t.ag > 0.05)).fillna(t.bp_rp)
    t["blue_subMS"] = (t.bp_rp0 < 0.7) & (t.abs_g > 3)  # CV-like corner (docs/kb/07: NL M_G ~5.6, BP-RP ~0.4)
    t["giant"] = (t.abs_g < 2.5) & (t.bp_rp0 > 0.8)
    t["dr4_extragal"] = t.best_class.isin(["AGN", "QSO", "GALAXY"])  # flag, not veto: kept in the table
    t = t.sort_values(["triage", "depth"], ascending=[True, False])
    t.to_csv(RESULTS / ("alert_census.csv" if scope == "dr4" else f"alert_census_{scope}.csv"), index=False)
    print(t.triage.value_counts().to_string())
    print(pd.crosstab(t.triage, t.colour).to_string())
    cols = ["Name", "source_id", "Class", "best_class", "gmag", "bp_rp", "abs_g", "depth", "faint_span_d",
            "n_episodes", "col_slope", "colour", "blue_subMS", "Comment"]
    with pd.option_context("display.width", 250, "display.max_colwidth", 50):
        # post-window alerts have no DR4 epoch colour, so some columns may be absent
        print(t[t.triage == "SINGLE_EVENT"][[c for c in cols if c in t]].head(40).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "dr4")
