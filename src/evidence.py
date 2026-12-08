"""Batch evidence chain: run every independent check on every lead, cache-first and in parallel.

Replaces the per-lead manual playbook (vetting_log Gaia19dpn) with one reusable job (Principle 10).
For each lead (a census row with a Gaia event window [w0, w1] from its alert light curve):
  context   : Gaia DR4 neighbours within 6" (batched TAP), SIMBAD status (census_simbad), VSX, ADS full text
  surveys   : ZTF (dec > -30), SkyMapper (dec < +5), NEOWISE (all sky), ATLAS (all sky; slow queue)
  test      : the same window test for every survey (window_test), plus a null window on the same star
              at a time when Gaia saw it at baseline, so every batch measures each survey's own
              false-confirmation rate (Principle 8; lesson of trials #27-#33).
Output: results/evidence.csv (one row per lead) and results/evidence_null.csv.
Usage: python src/evidence.py [--no-atlas] [--limit N]
"""
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import skymapper
from rd_census import gaia_lc
from tap import CACHE, RESULTS, ROOT, query, save_csv

GAIA_MJD0 = 55197.0  # Gaia epoch-photometry time (BJD - 2455197.5) + 55197.0 = MJD
STATES = ("CONFIRMS", "CONTRADICTS", "WEAK", "NO_COVERAGE")


# ----------------------------------------------------------------------------- the common test
def window_test(t, y, w0, w1, exclude=(), min_faint=3, floor=0.2, nsig=3.0, contra_depth=None, group=1.0):
    """t (MJD), y (delta-mag, larger = fainter, any zero point). Event = [w0, w1]; baseline = epochs
    more than 30 d outside [w0, w1] and outside every `exclude` interval. Values are first averaged
    (median) per `group`-day bin (nights for ground surveys, visits for NEOWISE).
    faint: bin > baseline median + max(floor, nsig x robust sd of baseline bins).
    CONFIRMS    : >= min_faint faint event bins, faint fraction in the event >= 0.3 and >= 3x baseline's
    CONTRADICTS : >= 5 event bins, none faint, although the threshold is < 0.3 x contra_depth
    NO_COVERAGE : < max(min_faint, 2) event bins or < 5 baseline bins; else WEAK."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    ok = np.isfinite(t) & np.isfinite(y)
    if ok.sum() == 0:
        return {"verdict": "NO_COVERAGE", "n_event": 0, "n_base": 0}
    b = pd.Series(y[ok]).groupby(np.floor(t[ok] / group)).median()
    tb = b.index.to_numpy() * group + group / 2
    yb = b.to_numpy()
    ev = (tb >= w0) & (tb <= w1)
    base = (tb < w0 - 30) | (tb > w1 + 30)
    for a0, a1 in exclude:
        base &= ~((tb >= a0 - 30) & (tb <= a1 + 30))
    out = {"n_event": int(ev.sum()), "n_base": int(base.sum())}
    if ev.sum() < max(min_faint, 2) or base.sum() < 5:
        return {**out, "verdict": "NO_COVERAGE"}
    m0 = np.median(yb[base])
    sd = 1.4826 * np.median(np.abs(yb[base] - m0))
    thr = max(floor, nsig * sd)
    fe, fb = yb[ev] > m0 + thr, yb[base] > m0 + thr
    out.update(depth=round(float(np.max(yb[ev]) - m0), 3), median_event_delta=round(float(np.median(yb[ev]) - m0), 3),
               thr=round(float(thr), 3), n_faint=int(fe.sum()), frac_event=round(float(fe.mean()), 3),
               frac_base=round(float(fb.mean()), 3))
    if fe.sum() >= min_faint and fe.mean() >= 0.3 and fe.mean() >= 3 * fb.mean():
        out["verdict"] = "CONFIRMS"
    elif ev.sum() >= 5 and fe.sum() == 0 and contra_depth is not None and thr < 0.3 * contra_depth:
        out["verdict"] = "CONTRADICTS"
    else:
        out["verdict"] = "WEAK"
    return out


def null_window(w0, w1, t_survey, gaia_t, gaia_g, g_base):
    """A window of the same length, outside the real event, with >= 3 survey bins, during which Gaia
    saw the star at baseline (median G within 0.2 mag of baseline and >= 2 Gaia epochs)."""
    L = w1 - w0
    for k in (1, -1, 2, -2, 3, -3):
        a0 = w0 + k * (L + 200)
        a1 = a0 + L
        if np.sum((t_survey >= a0) & (t_survey <= a1)) < 3:
            continue
        gm = (gaia_t >= a0) & (gaia_t <= a1)
        if gm.sum() >= 2 and abs(np.median(gaia_g[gm]) - g_base) < 0.2:
            return a0, a1
    return None


# ----------------------------------------------------------------------------- survey adapters
def ztf(r):
    from deep_vet import ztf_lc
    z = ztf_lc(int(r.source_id), r.ra, r.dec)
    if len(z) == 0:
        return None
    z = z[z.filtercode.isin(["zg", "zr"])]
    med = z.groupby("filtercode").mag.transform("median")  # pool g and r as offsets from their own medians
    return z.mjd.to_numpy(), (z.mag - med).to_numpy(), 1.0


def smapper(r):
    sm = skymapper.fetch(int(r.source_id), r.ra, r.dec)
    if len(sm) == 0:
        return None
    med = sm.groupby("filter").mag_psf.transform("median")
    return sm.mjd.to_numpy(), (sm.mag_psf - med).to_numpy(), 1.0


def nsc(r):
    """NOIRLab Source Catalog DR2 (DECam 2012-2019, southern/equatorial, to ~23 mag; trial #69): the fast
    route to the pre-2020 southern sky that otherwise only ATLAS covers. Each filter as offsets from its own
    median, like SkyMapper. Query: object cone (1"), then its measurements by objectid (~3 s per star)."""
    import noirlab
    o = noirlab.query(f"SELECT id FROM nsc_dr2.object WHERE q3c_radial_query(ra, dec, {r.ra}, {r.dec}, 0.0003)")
    if o.empty:
        return None
    m = noirlab.query(f"SELECT mjd, filter, mag_auto, magerr_auto FROM nsc_dr2.meas WHERE objectid = '{o.iloc[0]['id']}'")
    m = m[(m.mag_auto < 50) & (m.magerr_auto < 0.2)]
    if len(m) < 3:
        return None
    med = m.groupby("filter").mag_auto.transform("median")
    return m.mjd.to_numpy(), (m.mag_auto - med).to_numpy(), 1.0


def neowise(r):
    from wise import blended, neowise as nw
    if (CACHE / f"neowise2_{int(r.source_id)}.empty").exists():  # neowise_batch found no detections
        return None
    d = nw(int(r.source_id), r.ra, r.dec)  # nearest detection per exposure (trial #40)
    if len(d) == 0:
        return None
    BLEND[int(r.source_id)] = blended(d)
    d = d[(d.qual_frame > 0) & d.w1mpro.notna()]
    return d.mjd.to_numpy(), d.w1mpro.to_numpy(), 60.0  # visit bins


ATLAS_PAD_CHECK = 500  # days of baseline either side of the event for the stability re-test


def atlas_lc(r, w0, w1, pad=None):
    """ATLAS forced photometry is difference flux against a reference that differs per camera, so each
    camera (Obs prefix) and filter gets its own baseline before the star's total flux is added back.
    Total flux in uJy is taken from Gaia G (an approximation for c/o; noted in trial #34).
    pad: keep only epochs within the event +- pad days (stability re-test; cached data, no new request)."""
    import atlas
    # Full history again (2026-12-08): the +-800 d request kept 89% of images (median event 2,611 d), so it
    # barely helped the queue, and it changed 4/39 verdicts against full history (scratch/_atlas_window.py).
    d = atlas.clean(atlas.fetch(int(r.source_id), r.ra, r.dec))
    if pad is not None:
        d = d[(d.MJD >= w0 - pad) & (d.MJD <= w1 + pad)]
    if len(d) == 0:
        return None
    fstar = 3631e6 * 10 ** (-0.4 * r.g_base)
    cam = d.Obs.str[:3] + d.F
    outside = (d.MJD < w0 - 30) | (d.MJD > w1 + 30)
    ref = d[outside].groupby(cam[outside]).uJy.median()
    d = d[cam.isin(ref.index)]
    rel = 1 + (d.uJy - cam[d.index].map(ref)) / fstar
    return d.MJD.to_numpy(), (-2.5 * np.log10(rel.clip(lower=0.01))).to_numpy(), 1.0


def asas(r):
    """ASAS-SN Sky Patrol V3 (trial #39): each camera+band as offsets from its own median."""
    import asassn
    d = asassn.clean(asassn.fetch(int(r.source_id)))
    if len(d) == 0:
        return None
    med = d.groupby(["band", "camera"]).mag.transform("median")
    return d.mjd.to_numpy(), (d.mag - med).to_numpy(), 1.0


# Order = run order: fast TAP-based checks first so results.csv is useful early; ZTF light curves
# (1-2 min each from the IRSA API) last.
SURVEYS = {"skymapper": (smapper, lambda r: r.dec < 5, 2, 0.2),
           "neowise": (neowise, lambda r: True, 1, 0.15),
           "nsc": (nsc, lambda r: r.dec < 30, 2, 0.2),
           "asassn": (asas, lambda r: r.gmag < 17.0, 3, 0.2),
           "ztf": (ztf, lambda r: r.dec > -30, 3, 0.2)}


# ----------------------------------------------------------------------------- context checks
def _env(key):
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError(f"{key} missing from .env")


def ads(name):
    """Papers whose full text mentions the alert, excluding the automatic TNS discovery reports."""
    f = CACHE / "ads" / f"{name}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get("https://api.adsabs.harvard.edu/v1/search/query", timeout=60,
                         headers={"Authorization": f"Bearer {_env('ADS_TOKEN')}"},
                         # DR4_<source_id> rows have no alert name: search the Gaia source_id itself
                         params={"q": f'full:"{name[4:] if name.startswith("DR4_") else name}"',
                                 "fl": "bibcode,title,year", "rows": 50})
        r.raise_for_status()
        f.write_text(json.dumps(r.json()["response"]["docs"]))
    docs = json.loads(f.read_text())
    real = [d["bibcode"] for d in docs if "TNSTR" not in d["bibcode"] and "TNSCR" not in d["bibcode"]]
    return len(real), ";".join(real[:6])


def vsx_type(name, ra, dec):
    f = CACHE / "vsx" / f"{name}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get("https://vsx.aavso.org/index.php", timeout=60,
                         params={"view": "api.list", "ra": ra, "dec": dec, "radius": 5 / 3600, "format": "json"})
        f.write_text(r.text)
    o = (json.loads(f.read_text()).get("VSXObjects") or {}).get("VSXObject") or []
    return (o[0].get("Name"), o[0].get("VariabilityType")) if o else (None, None)


def neighbours(pool):
    """Gaia DR4 sources within 6" of each pool star. Every earlier 6" query result (data/cache/ev_nb6_*)
    is reused per star: a star is covered when its own row is in the union (its circle was queried).
    Only uncovered stars are queried, in chunks of 40. Before 2026-12-07 the cache key was the tuple
    of 40 ids, so any change to the pool re-queried all ~860 stars against an overloaded archive."""
    cached = [pd.read_parquet(f) for f in CACHE.glob("ev_nb6_*.parquet")]
    g = pd.concat(cached, ignore_index=True).drop_duplicates("source_id") if cached else \
        pd.DataFrame(columns=["source_id", "ra", "dec", "phot_g_mean_mag"])
    todo = pool[~pool.source_id.isin(g.source_id)]
    rows = [g]
    for i in range(0, len(todo), 40):
        c = todo.iloc[i:i + 40]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{6/3600}))" for r in c.itertuples())
        key = int(hashlib.sha1(",".join(map(str, sorted(c.source_id))).encode()).hexdigest()[:10], 16)
        rows.append(query(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE {circ}",
                          name=f"ev_nb6_{key}"))
    print(f"  neighbours: {len(pool) - len(todo)} stars from cache, {len(todo)} queried", flush=True)
    g = pd.concat(rows, ignore_index=True).drop_duplicates("source_id")
    out = {}
    for r in pool.itertuples():
        sep = np.hypot((g.ra - r.ra) * np.cos(np.radians(r.dec)), g.dec - r.dec) * 3600
        m = g[(sep < 6) & (g.source_id != r.source_id)]
        dg = m.phot_g_mean_mag - r.gmag
        out[r.source_id] = {"nb6_n": len(m), "nb6_bright": int((dg < 1.0).sum()),
                            "nb6_nearest": round(float(sep[m.index].min()), 2) if len(m) else None}
    return out


# ----------------------------------------------------------------------------- pool and driver
def event_window_v2(name, sid=None):
    """Trial #35: event window from the alert light curve using a noise-scaled threshold, so a fade's
    shallow onset is included (#34 E1: Gaia19dpn's window started 3 months late because it used the
    fixed 0.5-mag census threshold). Faint = G > baseline + max(0.2, 3 robust sd of the bright 60%)."""
    a = gaia_lc(name, sid)
    g, t = a.g_mag.to_numpy(), a.g_obs_time.to_numpy() + GAIA_MJD0
    if len(g) < 10:
        return None
    base = np.quantile(g, 0.2)
    bright = g[g <= np.quantile(g, 0.6)]
    sd = 1.4826 * np.median(np.abs(bright - np.median(bright)))
    faint = g > base + max(0.2, 3 * sd)
    return (float(t[faint].min()), float(t[faint].max())) if faint.sum() >= 3 else None


def load_pool():
    parts = []
    for sfx in ("", "_post", "_scan", "_rd", "_weird", "_fgk", "_alerts"):
        if not (RESULTS / f"alert_census{sfx}_simbad.csv").exists():
            continue
        c = pd.read_csv(RESULTS / f"alert_census{sfx}.csv", dtype={"source_id": "int64"})
        s = pd.read_csv(RESULTS / f"alert_census{sfx}_simbad.csv", dtype={"source_id": "int64"})
        parts.append(c.merge(s[["Name", "simbad_status", "simbad_otype", "simbad_main_id"]], on="Name").assign(scope=sfx or "dr4"))
    # one row per star: a red-dwarf hit (_rd) can also be a census alert (e.g. Gaia19dpn); keep the census row
    d = pd.concat(parts, ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
    d["w0"] = d.t_first_faint + GAIA_MJD0
    d["w1"] = d.w0 + d.faint_span_d.clip(lower=10)
    keep = d.triage.isin(["SINGLE_EVENT", "LONG_STATE", "REPEATER"]) & (d.depth >= 0.8) & d.w0.notna()
    d = d[keep].reset_index(drop=True)
    if WINDOW == "v2":
        w = [event_window_v2(n, s) for n, s in zip(d.Name, d.source_id)]
        d["w0"] = [x[0] if x else np.nan for x in w]
        d["w1"] = [x[1] if x else np.nan for x in w]
        d = d[d.w0.notna()].reset_index(drop=True)
    return d


WINDOW = "v1"  # set by --window v2 (trial #35)
BLEND = {}  # source_id -> NEOWISE blend flag (trial #40), filled by the neowise adapter
FAST = False  # set by --fast


def survey_row(r, name, fn, min_faint, floor, atlas=False):
    try:
        lc = atlas_lc(r, r.w0, r.w1) if atlas else fn(r)
    except Exception as e:
        return {f"{name}": "ERROR", f"{name}_err": str(e)[:80]}, None
    if lc is None:
        return {f"{name}": "NO_COVERAGE"}, None
    t, y, grp = lc
    # Trial #43: when the star is still faint at the end of its Gaia light curve (ends_faint), the event
    # continues past w1, so survey epochs after w1 are not baseline (Gaia23btd: ATLAS and ASAS-SN show the
    # fade continuing to 2024.9 while the Gaia window ends at 2023.75).
    open_end = [(r.w1, 1e6)] if getattr(r, "ends_faint", False) == True else []  # noqa: E712 (NaN-safe)
    res = window_test(t, y, r.w0, r.w1, exclude=open_end, min_faint=min_faint, floor=floor, group=grp,
                      contra_depth=None if name == "neowise" else r.depth)
    if atlas and res["verdict"] in ("CONFIRMS", "CONTRADICTS"):
        # Stability re-test: a verdict that flips when the baseline is cut to +-500 d depends on which
        # quiet epochs were included, so it is not counted (8/39 flipped at +-300/500 d in the window test).
        lc2 = atlas_lc(r, r.w0, r.w1, pad=ATLAS_PAD_CHECK)
        v2 = None if lc2 is None else window_test(lc2[0], lc2[1], r.w0, r.w1, exclude=open_end, min_faint=min_faint,
                                                  floor=floor, group=grp, contra_depth=r.depth)["verdict"]
        if v2 != res["verdict"]:
            res["verdict"] = "UNSTABLE"
    a = gaia_lc(r.Name, r.source_id)
    nw = null_window(r.w0, r.w1, t, a.g_obs_time.to_numpy() + GAIA_MJD0, a.g_mag.to_numpy(), r.g_base)
    null = None
    if nw:
        null = window_test(t, y, *nw, exclude=[(r.w0, r.w1)], min_faint=min_faint, floor=floor, group=grp)["verdict"]
    row = {name: res["verdict"], f"{name}_n_event": res.get("n_event"), f"{name}_depth": res.get("depth"),
           f"{name}_frac": res.get("frac_event"), f"{name}_null": null}
    return row, null


def main(use_atlas=True, limit=None):
    pool = load_pool()
    if limit:
        pool = pool.head(limit)
    print(f"pool: {len(pool)} leads", flush=True)
    nb = neighbours(pool)
    rows = {r.source_id: {"Name": r.Name, "source_id": r.source_id, **nb.get(r.source_id, {})} for r in pool.itertuples()}

    def ctx(r):
        try:
            n_ads, bib = ads(r.Name)
        except Exception as e:
            n_ads, bib = None, f"ERR {str(e)[:40]}"
        try:
            vn, vt = vsx_type(r.Name, r.ra, r.dec)
        except Exception:
            vn, vt = None, None
        return r.source_id, {"ads_n": n_ads, "ads_bibcodes": bib, "vsx_name": vn, "vsx_type": vt}

    with ThreadPoolExecutor(6) as ex:
        for sid, d in ex.map(ctx, pool.itertuples()):
            rows[sid].update(d)
    print("context done", flush=True)
    # --fast: slow light-curve services (ZTF ~40 s/star, ASAS-SN rate-limited) run later through
    # survey_batch.py on the novel tiers only.
    jobs = [(name, *spec) for name, spec in SURVEYS.items() if not (FAST and name in ("ztf", "asassn"))]
    if use_atlas:
        jobs.append(("atlas", None, lambda r: True, 3, 0.2))
    for name, fn, applies, mf, fl in jobs:
        todo = [r for r in pool.itertuples() if applies(r)]
        t0 = time.time()
        workers = 8 if name in ("atlas", "ztf") else 6

        def run(r, name=name, fn=fn, mf=mf, fl=fl):
            return r.source_id, survey_row(r, name, fn, mf, fl, atlas=(name == "atlas"))[0]
        with ThreadPoolExecutor(workers) as ex:
            for k, (sid, d) in enumerate(ex.map(run, todo)):
                rows[sid].update(d)
                if (k + 1) % 25 == 0:
                    print(f"  {name} {k + 1}/{len(todo)} ({time.time() - t0:.0f}s)", flush=True)
        print(f"{name} done: {len(todo)} in {time.time() - t0:.0f}s", flush=True)
        save(pool, rows)
    save(pool, rows, final=True)


def save(pool, rows, final=False):
    e = pool[["Name", "source_id", "scope", "triage", "ra", "dec", "l", "b", "gmag", "abs_g", "bp_rp0", "depth",
              "faint_span_d", "n_episodes", "simbad_status", "simbad_otype", "Comment"]].merge(
        pd.DataFrame(rows.values()), on=["Name", "source_id"])
    sv = [s for s in ("ztf", "skymapper", "neowise", "nsc", "atlas", "asassn") if s in e]
    e["n_confirm"] = sum((e[s] == "CONFIRMS").astype(int) for s in sv)
    e["n_contradict"] = sum((e[s] == "CONTRADICTS").astype(int) for s in sv)
    e["neowise_blend"] = e.source_id.map(BLEND)
    e["isolated"] = e.nb6_bright.fillna(0) == 0
    e["novel"] = (e.simbad_status == "NOT_IN_SIMBAD") & (e.ads_n.fillna(0) == 0)
    e = e.sort_values(["n_confirm", "novel", "isolated", "depth"], ascending=[False, False, False, False])
    save_csv(e, RESULTS / "evidence.csv")
    if final:
        print(e.n_confirm.value_counts().sort_index().to_string())
        for s in sv:
            nul = e[f"{s}_null"].dropna()
            print(f"{s}: {e[s].value_counts().to_dict()}; null false-confirm {int((nul == 'CONFIRMS').sum())}/{len(nul)}")
        print("DONE")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--window" in a:
        WINDOW = a[a.index("--window") + 1]
    FAST = "--fast" in a
    main(use_atlas="--no-atlas" not in a, limit=int(a[a.index("--limit") + 1]) if "--limit" in a else None)
