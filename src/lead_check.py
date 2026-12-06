"""First-pass evidence for named census leads, in one run (the Gaia19dpn playbook, automated).

Per lead: DR4 astrometry/quality and Gaia neighbours within 6"; literature grep (local full texts);
SIMBAD 10" cone (IDIA mirror) and VSX; an independent light curve from ZTF (dec > -30) or SkyMapper
(dec < +5), summarised per half-year next to the Gaia alert light curve. Output: results/lead_check.csv
and a printed report. Usage: python src/lead_check.py Gaia20emj Gaia20eil ...
"""
import json
import sys

import numpy as np
import pandas as pd

import alert_lc
import skymapper
from deep_vet import ztf_lc
from novelty import simbad_cone
from shortlist import lit_hits, vsx
from tap import RESULTS, query


def census_row(name):
    for sfx in ("", "_post"):
        c = pd.read_csv(RESULTS / f"alert_census{sfx}.csv", dtype={"source_id": "int64"})
        if (c.Name == name).any():
            return c[c.Name == name].iloc[0]
    raise KeyError(name)


def halfyear(t_yr, mag):
    s = pd.Series(np.asarray(mag, float), index=(np.asarray(t_yr) * 2).astype(int) / 2)
    return s.groupby(level=0).median().round(2)


def main(names):
    rows = []
    for n in names:
        r = census_row(n)
        out = {"Name": n, "source_id": int(r.source_id), "ra": r.ra, "dec": r.dec, "gmag": r.gmag,
               "abs_g": r.abs_g, "bp_rp0": r.bp_rp0, "triage": r.triage}
        g = query(f"SELECT source_id, ruwe, ipd_frac_multi_peak, astrometric_excess_noise, parallax, parallax_over_error, "
                  f"pmra, pmdec, radial_velocity FROM gaiadr4.gaia_source WHERE source_id = {int(r.source_id)}",
                  name=f"lead_gs_{int(r.source_id)}")
        out.update({k: g.iloc[0][k] for k in ("ruwe", "ipd_frac_multi_peak", "radial_velocity")})
        nb = query(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{r.ra},{r.dec}))*3600 AS sep "
                   f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{6/3600}))",
                   name=f"lead_nb6_{int(r.source_id)}")
        nb = nb[nb.source_id != r.source_id]
        out["nb6_n"] = len(nb)
        out["nb6_brightest_dG"] = round(float(nb.phot_g_mean_mag.min() - r.gmag), 2) if len(nb) else None
        out["nb6_nearest_sep"] = round(float(nb.sep.min()), 2) if len(nb) else None
        out["lit_hits"] = lit_hits(n, int(r.source_id), r.ra)
        sc = simbad_cone(r.ra, r.dec, 10.0)
        out["simbad_10as"] = "; ".join(f"{o['main_id']} ({o['otype']}, {o['sep']:.1f}\", {o['nbref']} refs)" for o in sc)
        out["vsx_name"], out["vsx_type"] = vsx(r.ra, r.dec)
        a = alert_lc.fetch(n)
        a_yr = 2010.0 + a.g_obs_time.to_numpy() / 365.25
        print(f"\n===== {n}  Gaia DR4 {int(r.source_id)}  G {r.gmag:.2f}  M_G {r.abs_g:.2f}  (BP-RP)0 {r.bp_rp0:.2f}")
        print(json.dumps({k: (None if (isinstance(v, float) and np.isnan(v)) else v) for k, v in out.items()}, default=str))
        print("Gaia alert G, half-year medians:")
        print(halfyear(a_yr, a.g_mag).to_frame("G").T.to_string())
        if r.dec > -30:
            try:
                z = ztf_lc(int(r.source_id), r.ra, r.dec)
                z_yr = 2000.0 + (z.mjd.to_numpy() - 51544.5) / 365.25
                for f, idx in z.groupby("filtercode").groups.items():
                    sub = z.loc[idx]
                    print(f"ZTF {f} ({len(sub)} epochs), half-year medians:")
                    print(halfyear(z_yr[z.index.get_indexer(idx)], sub.mag).to_frame(f).T.to_string())
                out["ztf_n"] = len(z)
            except Exception as e:
                out["ztf_err"] = str(e)[:100]
        if r.dec < 5:
            sm = skymapper.fetch(int(r.source_id), r.ra, r.dec)
            res, pairs = skymapper.compare(sm, a.g_obs_time.to_numpy(), a.g_mag.to_numpy())
            out.update({f"sm_{k}" if not k.startswith("sm_") else k: v for k, v in res.items()})
            if len(sm):
                sm_yr = 2000.0 + (sm.mjd.to_numpy() - 51544.5) / 365.25
                print("SkyMapper epochs (yr filter mag):",
                      ", ".join(f"{y:.2f} {f} {m:.2f}" for y, f, m in zip(sm_yr, sm["filter"], sm.mag_psf)))
            print("SkyMapper verdict:", res)
        rows.append(out)
    pd.DataFrame(rows).to_csv(RESULTS / "lead_check.csv", index=False)
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1:])
