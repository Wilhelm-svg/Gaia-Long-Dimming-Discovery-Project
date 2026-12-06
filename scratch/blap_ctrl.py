"""Controls for the short-timescale channel (#46): every SIMBAD object with a BLAP designation, and how
gaiadr4.vari_short_timescale sees it (2" cone on ARI). Distributions of the controls only."""
import sys
sys.path.insert(0, "src")
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from novelty import simbad_tap
from tap import query, save_csv, RESULTS

rows = simbad_tap("SELECT b.main_id, b.ra, b.dec, b.otype, i.id FROM ident AS i JOIN basic AS b ON b.oid = i.oidref "
                  "WHERE i.id LIKE '%BLAP%'", timeout=300)
s = pd.DataFrame(rows).drop_duplicates("main_id")
print(f"{len(s)} SIMBAD objects with a BLAP identifier; otypes:", s.otype.value_counts().to_dict())


def one(r):
    try:
        d = query(f"""SELECT g.source_id, g.phot_g_mean_mag AS g, g.bp_rp, g.parallax, s.frequency, s.amplitude_estimate AS amp,
            s.number_of_fov_transits AS nfov, s.mean_of_fov_abbe_values AS abbe, s.variogram_char_timescales AS tau
            FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.vari_short_timescale AS s ON s.source_id = g.source_id
            WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {2/3600}))""",
                  name="blap46_" + "".join(ch if ch.isalnum() else "_" for ch in r.main_id))
    except Exception as e:
        return [{"main_id": r.main_id, "err": str(e)[:80]}]
    d = d.sort_values("g").head(1)  # brightest source in the cone
    return [{"main_id": r.main_id, "id": r.id, "otype": r.otype, **x} for x in d.to_dict("records")] or [{"main_id": r.main_id}]


with ThreadPoolExecutor(3) as ex:
    out = [x for part in ex.map(one, s.itertuples()) for x in part]
o = pd.DataFrame(out)
save_csv(o, RESULTS / "blap_controls.csv")
pd.set_option("display.width", 250)
print(o.drop(columns=[c for c in ["err"] if c in o]).round(3).to_string(index=False))
print(f"in vari_short_timescale: {o.frequency.notna().sum()} of {len(o)}")
print("DONE")
