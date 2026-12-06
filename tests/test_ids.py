"""Regression tests for bugs found in the 2026-12-06 audit. Run: .venv\\Scripts\\python.exe -m pytest tests -q"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def test_gaia_ids_survive_csv_round_trip(tmp_path):
    """A nullable id column must not become float64 (19-digit ids lose digits above 2**53)."""
    ids = pd.Series([5604727232302198400, None, 5876156143111186048], dtype="Int64")
    f = tmp_path / "x.csv"
    pd.DataFrame({"source_id": [1, 2, 3], "dr3_source_id": ids}).to_csv(f, index=False)
    back = pd.read_csv(f, dtype={"dr3_source_id": "Int64"})
    assert back.dr3_source_id[0] == 5604727232302198400
    assert back.dr3_source_id[2] == 5876156143111186048


def test_float_corruption_is_real():
    """Documents the failure mode: float64 cannot hold these ids exactly."""
    assert int(float(5604727232302198400)) != 5604727232302198400 or int(float(5876156143111186048)) != 5876156143111186048


def test_dr3_id_lookup_is_exact():
    from known_check import dr3_id
    # cached dr3_neighbourhood match for the NGC 281 lead (DR4 id == DR3 id)
    assert dr3_id(423817344029845632) == 423817344029845632
    assert isinstance(dr3_id(423817344029845632), int)


def test_class_is_not_a_veto():
    """v5 uses DR4 class for ranking only; it cannot remove an event."""
    from dim_select import class_keep
    df = pd.DataFrame({"g_abbe": [0.0016, 0.3, 0.3], "g_range": [4.4, 2.0, 2.0],
                       "best_class": ["LPV", "LPV", None], "in_vari_long_period_variable": ["true", "true", "false"]})
    assert class_keep(df).tolist() == [True, True, True]
