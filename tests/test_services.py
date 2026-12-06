"""Live service smoke tests (network). Run: .venv\\Scripts\\python.exe -m pytest tests\\test_services.py -q
They use known objects as positive controls, so a broken mirror or query shows up as a failure
instead of as a silent "not found" (the failure mode that made 117 Sesame lookups invalid, audit 2026-12-06)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def test_simbad_cone_finds_hv_and():
    from novelty import simbad_cone
    rows = simbad_cone(10.23080, 43.41650, 5)
    assert rows and rows[0]["main_id"] == "V* HV And" and rows[0]["otype"] == "CV*"


def test_simbad_refs_query_is_valid():
    from novelty import simbad_cone, simbad_refs
    oid = simbad_cone(10.23080, 43.41650, 5)[0]["oid"]
    refs = simbad_refs(oid)
    assert len(refs) >= 10 and all("bibcode" in r for r in refs)


def test_neowise_batch_matches_cone():
    """TAP_UPLOAD batch must return exactly the epochs of the per-source 3" cone (Gaia20emj)."""
    import pandas as pd
    import neowise_batch
    from wise import neowise
    sid, ra, dec = 139780157325418240, 42.817051315627154, 33.95616688685477
    cone = neowise(sid, ra, dec)
    b = neowise_batch.fetch(pd.DataFrame({"source_id": [sid], "ra": [ra], "dec": [dec]}))
    assert sorted(cone.mjd.round(5)) == sorted(b.mjd.round(5))


def test_gaia_query_fails_over_to_a_mirror():
    from tap import query
    d = query("SELECT source_id FROM gaiadr4.gaia_source WHERE source_id = 387544008745199360",
              name="smoke_gaia_hvand", refresh=True)
    assert int(d.source_id.iloc[0]) == 387544008745199360
