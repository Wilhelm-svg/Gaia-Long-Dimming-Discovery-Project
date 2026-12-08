"""Trial #66: the #62 phase-locked RV test with a second spectrograph. LAMOST DR6 MRS multi-epoch RVs (GAVO DC,
rv_external.QUERIES) are added to the Gaia DR4 epochs of dark-companion candidates that Gaia alone could not
test (#62/#64 verdict TOO_FEW or NOT_DETECTED). Model: v = gamma_gaia (+ dgamma for LAMOST) + K s(t), s(t) from
the astrometric orbit (P, e, T_p from J2017.5, omega); gamma, dgamma, K linear. Times: gaia_time.mjd_to_gaia.

Pre-registered (docs/trial_log.md #66), before any LAMOST epoch of these stars was read:
  LAMOST rows -> nightly epochs (as #60); a star is tested if it has >= 3 LAMOST nights and >= 8 epochs in total.
  Verdicts as #62 (snr >= 5; DARK_CONFIRMED 0.7 < |K|/K_pred < 1.3), sigma_K scaled by sqrt(chi2_red) if > 1.
  Null: 20,000 permutations of all epoch RVs (with errors and survey labels) over the epoch times; SURVIVES if
  p < 0.05 / N_tested. Positive control: 3798169910636154368 (LAMOST + Gaia confirmed in #60) must come out
  DARK_CONFIRMED and survive.
Output: results/ext_phase.csv. Usage: python src/ext_phase.py
"""
import numpy as np
import pandas as pd

import gaia_bulk
from gaia_time import dr4_tperi_to_gaia, mjd_to_gaia
from phase_rvtest import k_pred, shape
from rv_epochs import COLS, OUT, clean, epochs
from rv_external import QUERIES, tap
from progress import Progress
from tap import CACHE, RESULTS, query, save_csv

CTRL = 3798169910636154368
RNG = np.random.default_rng(66)
NPERM = 20000


def targets():
    a = pd.read_csv(RESULTS / "phase_wd.csv", dtype={"source_id": "int64"})
    b = pd.read_csv(RESULTS / "phase_rvtest.csv", dtype={"source_id": "int64"})
    b = b[b.set == "candidate"]
    t = pd.concat([a.assign(pop="wd"), b.assign(pop="ns")], ignore_index=True)
    t = t[t.verdict.isin(["TOO_FEW", "NOT_DETECTED", "NO_EPOCHS"]) | (t.source_id == CTRL)].drop_duplicates("source_id")
    ids = t.source_id.tolist()
    o = pd.concat([query("SELECT source_id, ra, dec, period, eccentricity, inclination, semi_major_axis, parallax, t_periastron, "
                         "arg_periastron FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' AND source_id IN ("
                         + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"t66_orb_{i}", timeout=600)
                   for i in range(0, len(ids), 1999)], ignore_index=True).drop_duplicates("source_id")
    return o.merge(t[["source_id", "pop"]], on="source_id")


def prefetch(t, chunk=400):
    """One GAVO TAP_UPLOAD crossmatch per 400 stars instead of one cone each (the per-star cones ran at
    ~10 stars/min, ~6 h for 3,427). Writes the same per-star cache files lamost() reads."""
    import io

    import requests
    from astropy.table import Table
    todo = t[[not (CACHE / "lamost_mrs" / f"{s}.csv").exists() for s in t.source_id]]
    p = Progress(len(todo), "LAMOST upload crossmatch", every=chunk)
    for i in range(0, len(todo), chunk):
        c = todo.iloc[i:i + chunk][["source_id", "ra", "dec"]]
        buf = io.BytesIO()
        Table.from_pandas(c).write(buf, format="votable")
        q = ("SELECT u.source_id, m.ra, m.dec, m.ssa_dateobs AS mjd, m.rv_br1 AS rv, m.rv_br1_err AS e_rv "
             "FROM tap_upload.t AS u JOIN lamost6.ssa_mrs AS m "
             "ON 1=CONTAINS(m.ssa_location, CIRCLE('ICRS', u.ra, u.dec, 0.000833333))")
        r = requests.post("https://dc.g-vo.org/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                          "QUERY": q, "UPLOAD": "t,param:t", "MAXREC": 1000000}, files={"t": ("t.xml", buf.getvalue())},
                          timeout=900)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        (CACHE / "lamost_mrs").mkdir(parents=True, exist_ok=True)
        for s in c.source_id:
            d[d.source_id == s].drop(columns="source_id").to_csv(CACHE / "lamost_mrs" / f"{s}.csv", index=False)
        p.tick(len(c))


def lamost(r):
    f = CACHE / "lamost_mrs" / f"{r.source_id}.csv"  # cache: a restart must not repeat hours of GAVO calls
    if f.exists():
        d = pd.read_csv(f)
    else:
        d = tap(QUERIES["lamost_mrs"].format(ra=r.ra, dec=r.dec, r=3 / 3600))
        f.parent.mkdir(parents=True, exist_ok=True)
        d.to_csv(f, index=False)
    d = d[d.rv.notna() & (d.rv.abs() < 500) & d.e_rv.notna()]
    if d.empty:
        return d
    d = d.assign(night=np.floor(d.mjd - 0.3))
    n = d.groupby("night").agg(mjd=("mjd", "mean"), rv=("rv", "mean"), sd=("rv", "std"), k=("rv", "size"), err=("e_rv", "median"))
    n["e"] = np.maximum(n.sd.fillna(0) / np.sqrt(n.k), n.err.clip(lower=1.0))
    return n.reset_index()


def fit(t, v, e, x, lam):
    w = 1 / e ** 2
    X = np.stack([np.ones_like(x), lam.astype(float), x], 1)
    A = X.T @ (X * w[:, None])
    c = np.linalg.solve(A, X.T @ (w * v))
    red = float(np.sum(w * (v - X @ c) ** 2)) / max(len(v) - 3, 1)
    sK = float(np.sqrt(np.linalg.inv(A)[2, 2] * max(red, 1.0)))
    return c[2], sK


def main():
    t = targets()
    print(f"targets {len(t)} ({t['pop'].value_counts().to_dict()})", flush=True)
    rows, keep = [], []
    prefetch(t)
    p = Progress(len(t), "LAMOST queries")

    def safe(r):
        try:
            return r, lamost(r), None
        except Exception as ex:
            return r, None, str(ex)[:60]

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        res_l = []
        for x in ex.map(safe, t.itertuples()):
            res_l.append(x)
            p.tick()
    for r, n, err in res_l:
        if err:
            rows.append({"source_id": r.source_id, "verdict": "ERROR", "note": err})
            continue
        if len(n) < 3:
            rows.append({"source_id": r.source_id, "n_lamost": len(n), "verdict": "NO_LAMOST"})
            continue
        keep.append((r, n))
    print(f"stars with >= 3 LAMOST nights: {len(keep)}", flush=True)
    got = gaia_bulk.fetch([r.source_id for r, _ in keep], cols=COLS, outdir=OUT, product="rv_single")
    tested = []
    for r, n in keep:
        tg, vg, eg = np.array([]), np.array([]), np.array([])
        if r.source_id in got:
            d = clean(got[r.source_id])
            tg, vg, eg = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
            if len(vg) >= 2:
                tg, vg, eg = epochs(tg, vg, eg)
        tt = np.concatenate([tg, mjd_to_gaia(n.mjd.to_numpy())])
        vv = np.concatenate([vg, n.rv.to_numpy()])
        ee = np.concatenate([eg, n.e.to_numpy()])
        lam = np.concatenate([np.zeros(len(vg), bool), np.ones(len(n), bool)])
        o = {"source_id": r.source_id, "pop": r.pop, "n_gaia": len(vg), "n_lamost": len(n)}
        if len(vv) < 8:
            rows.append({**o, "verdict": "TOO_FEW"})
            continue
        x = shape(tt, r.period, r.eccentricity, dr4_tperi_to_gaia(r.t_periastron), r.arg_periastron)
        K, sK = fit(tt, vv, ee, x, lam)
        Kp = k_pred(r)
        snr, ratio = abs(K) / sK, abs(K) / Kp
        v = ("DARK_CONFIRMED" if 0.7 < ratio < 1.3 else ("LUMINOUS" if ratio >= 1.3 else "SMALL")) if snr >= 5 else \
            ("MISMATCH" if Kp > 5 * sK else "NOT_DETECTED")
        o.update({"K": K, "sK": sK, "K_pred": Kp, "snr": snr, "ratio": ratio, "verdict": v})
        if v == "DARK_CONFIRMED":
            hits = 0
            for _ in range(NPERM // 1000):
                idx = np.argsort(RNG.random((1000, len(vv))), axis=1)
                for j in idx:
                    Kj, sKj = fit(tt, vv[j], ee[j], x, lam[j])
                    hits += (abs(Kj) / sKj >= snr) and (0.7 < abs(Kj) / Kp < 1.3)
            o["p_null"] = (hits + 1) / (NPERM + 1)
        tested.append(r.source_id)
        rows.append(o)
    res = t.merge(pd.DataFrame(rows), on=["source_id"], how="right", suffixes=("", "_r"))
    thr = 0.05 / max(len(tested), 1)
    res["survives"] = res.get("p_null", pd.Series(np.nan, index=res.index)) < thr
    save_csv(res, RESULTS / "ext_phase.csv")
    print(res.verdict.value_counts().to_string())
    print(f"N_tested {len(tested)}; threshold {thr:.1e}; surviving {int(res.survives.sum())}")
    c = res[res.source_id == CTRL]
    print("CONTROL", c[["verdict", "snr", "ratio", "p_null", "survives"]].to_dict("records"))
    pd.set_option("display.width", 220)
    print(res[res.verdict == "DARK_CONFIRMED"][["source_id", "pop", "n_gaia", "n_lamost", "snr", "ratio", "p_null", "survives"]]
          .round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
