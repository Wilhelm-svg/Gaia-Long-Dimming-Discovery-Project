"""Ground-truth recovery test for track B: do published dimmers pass our selection?

Objects are resolved by name in SIMBAD (Harvard mirror) and matched to DR4 by a 2" cone.
Each gets its vari_summary statistics and the v2 quality-cut columns, and the result
shows which cut, if any, would have rejected it. Events must overlap DR4 (2014-07..2020-01).
"""
import pandas as pd
import requests

from tap import RESULTS, query

NAMES = ["Gaia17bpp", "VVV-WIT-08", "ASASSN-21co", "Gaia21bcv", "Gaia20ehk", "ASASSN-21qj",
         "ASASSN-V J060000.76-310027.83", "EE Cep", "OGLE-LMC-ECL-11893", "TYC 2505-672-1"]
SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"


def resolve(name):
    """Name -> (ra, dec, vsx name) via the AAVSO VSX object API (SIMBAD mirror times out)."""
    r = requests.get("https://vsx.aavso.org/index.php", timeout=60,
                     params={"view": "api.object", "ident": name, "format": "json"})
    r.raise_for_status()
    o = r.json().get("VSXObject") or {}
    if not o.get("RA2000"):
        return None
    return float(o["RA2000"]), float(o["Declination2000"]), o.get("Name")


def main():
    rows = []
    for n in NAMES:
        try:
            res = resolve(n)
        except Exception as e:
            rows.append({"name": n, "note": f"resolver error {e}"[:80]})
            continue
        if not res:
            rows.append({"name": n, "note": "not in VSX"})
            continue
        ra, dec, main = res
        q = f"""SELECT TOP 1 g.source_id, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax_over_error AS plx_snr,
                g.ruwe, g.ipd_frac_multi_peak AS ipd_mp,
                g.classprob_dsc_combmod_quasar AS p_qso, g.classprob_dsc_combmod_galaxy AS p_gal,
                v.num_selected_g_fov AS n_g, v.range_mag_g_fov AS g_range, v.skewness_mag_g_fov AS g_skew,
                v.abbe_mag_g_fov AS g_abbe, v.range_mag_bp AS bp_range, v.range_mag_rp AS rp_range,
                v.in_vari_long_period_variable,
                g.phot_variable_best_class AS best_class
                FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.vari_summary AS v ON v.source_id = g.source_id
                WHERE CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra}, {dec}, {2/3600})) = 1
                ORDER BY g.phot_g_mean_mag"""
        d = query(q, name=f"recov2_{n.replace(' ', '_').replace('+', 'p')}")
        row = {"name": n, "simbad": main, "ra": ra, "dec": dec}
        if len(d):
            row.update(d.iloc[0].to_dict())
        rows.append(row)
    df = pd.DataFrame(rows)
    for c in ["n_g", "g_skew", "g_abbe", "g_range", "plx_snr", "ruwe", "ipd_mp", "gmag", "p_qso", "p_gal",
              "bp_range", "rp_range"]:
        if c not in df:
            df[c] = float("nan")
    checks = {"n_g>=40": df["n_g"] >= 40, "range>0.45": df["g_range"] > 0.45,
              "dim_signature": ((df["g_skew"] > 1.5) & (df["g_abbe"] < 0.65))
                               | ((df["g_abbe"] < 0.05) & (df["g_range"] > 1.0)),
              "ruwe<1.4|null": df["ruwe"].isna() | (df["ruwe"] < 1.4),
              "ipd_mp<=5": df["ipd_mp"] <= 5, "G<19.5": df["gmag"] < 19.5,
              "extgal<0.25": (df.get("p_qso", 0).fillna(0) < 0.25) & (df.get("p_gal", 0).fillna(0) < 0.25)}
    # End-to-end: also apply the dim_select class rule (the audit found it silently dropped 2/5).
    from dim_select import class_keep
    if "in_vari_long_period_variable" not in df:
        df["in_vari_long_period_variable"] = "false"
    checks["dim_select_class"] = class_keep(df)
    for k, v in checks.items():
        df[k] = v
    df["passes"] = pd.DataFrame(checks).all(axis=1)
    df["chroma"] = df.get("bp_range") / df.get("rp_range")
    df.to_csv(RESULTS / "recovery_test.csv", index=False)
    pd.set_option("display.width", 250)
    print(df.drop(columns=["ra", "dec"], errors="ignore").to_string())


if __name__ == "__main__":
    main()
