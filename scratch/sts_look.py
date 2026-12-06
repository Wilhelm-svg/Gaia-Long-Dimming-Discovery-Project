"""Design data for trial #45 (rare fast pulsators in gaiadr4.vari_short_timescale):
(1) known BLAPs / fast pulsators as controls: positions from SIMBAD (IDIA), then their DR4 short-timescale
    rows if any; (2) counts of fast (> 19 /d), large-amplitude, blue sources, excluding Gaia spin
    harmonics (4n /d), on ARI."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from novelty import simbad_tap
from tap import query

CONTROLS = ["HD 133729", "OGLE-BLAP-009", "OGLE-BLAP-001", "TMTS-BLAP-1", "SMSS-BLAP-1", "ZTF J071329.02-153007.0",
            "V361 Hya", "CY Aqr", "SZ Lyn", "AM CVn", "HM Cnc"]
pos = []
for n in CONTROLS:
    try:
        r = simbad_tap(f"SELECT b.main_id, b.ra, b.dec, b.otype FROM ident AS i JOIN basic AS b ON b.oid = i.oidref "
                       f"WHERE i.id = '{n}'", timeout=60)
        pos.append({"name": n, **r[0]} if r else {"name": n})
    except Exception as e:
        pos.append({"name": n, "err": str(e)[:60]})
p = pd.DataFrame(pos)
print(p.to_string())
for r in p.dropna(subset=["ra"]).itertuples():
    d = query(f"""SELECT s.source_id, s.frequency, s.amplitude_estimate AS amp, s.number_of_fov_transits AS nfov,
        s.variogram_char_timescales AS tau, g.phot_g_mean_mag AS g, g.bp_rp, g.parallax
        FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.vari_short_timescale AS s ON s.source_id = g.source_id
        WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {2/3600}))""",
              name=f"sts_ctrl_{r.name.replace(' ', '_')}")
    print(r.name, r.otype, d.to_dict("records"))
c = query("""SELECT COUNT(*) AS n, SUM(CASE WHEN s.frequency > 19 THEN 1 ELSE 0 END) AS n_fast,
       SUM(CASE WHEN s.frequency > 19 AND s.amplitude_estimate > 0.15 AND g.bp_rp < 0.5 THEN 1 ELSE 0 END) AS n_fast_blue_big
       FROM gaiadr4.vari_short_timescale AS s JOIN gaiadr4.gaia_source AS g ON g.source_id = s.source_id""",
          name="sts_counts", timeout=900)
print(c.to_string())
print("DONE")
