import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gaia_time import gaia_to_mjd, mjd_to_gaia  # noqa: E402


def test_j2016_is_2191_5_days_after_j2010():
    assert mjd_to_gaia(57388.5) == 2191.5


def test_dr4_baseline_maps_to_2014_2020():
    # DR4 covers 2014-07-25 (MJD 56863) to 2020-01-20 (MJD 58868)
    assert abs(mjd_to_gaia(56863.0) - 1666.0) < 1e-9
    assert abs(mjd_to_gaia(58868.0) - 3671.0) < 1e-9


def test_dr4_reference_epoch_is_j2017_5():
    from gaia_time import dr4_tperi_to_gaia
    # J2017.5 = J2000 + 17.5 Julian years = JD 2451545.0 + 6391.875 = JD 2457936.875
    assert abs(dr4_tperi_to_gaia(0.0) - (2457936.875 - 2455197.5)) < 1e-9


def test_round_trip():
    assert gaia_to_mjd(mjd_to_gaia(59638.329)) == 59638.329
