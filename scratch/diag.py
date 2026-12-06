import sys, time
sys.path.insert(0, "src")
from tap import query

tests = {
    "mod_small": "SELECT TOP 20 source_id, MOD(source_id, 60) AS m FROM gaiadr4.vari_unsupervised WHERE model_name='VADE_BRIGHT'",
    "mod_filter": "SELECT TOP 20 source_id FROM gaiadr4.vari_unsupervised WHERE model_name='VADE_BRIGHT' AND MOD(source_id, 60) = 7",
    "random_index": "SELECT TOP 5 source_id, random_index FROM gaiadr4.gaia_source",
    "join_small": """SELECT TOP 20 u.source_id, s.phot_g_scanangle_sig24, g.phot_g_mean_mag, g.random_index
        FROM gaiadr4.vari_unsupervised AS u
        LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = u.source_id
        LEFT OUTER JOIN gaiadr4.gaia_source AS g ON g.source_id = u.source_id
        WHERE u.model_name = 'VADE_BRIGHT'""",
}
for name, q in tests.items():
    t = time.time()
    try:
        d = query(q, name="diag_" + name, refresh=True, retries=3)
        print(f"== {name}: {len(d)} rows in {time.time()-t:.0f}s")
        print(d.head(8).to_string())
    except Exception as e:
        print(f"== {name}: ERROR {e}")
