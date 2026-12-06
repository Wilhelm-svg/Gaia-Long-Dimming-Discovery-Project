"""Mass-function check against a published system (src/rv_rank.m2_min)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rv_rank import m2_min  # noqa: E402


def test_gaia_bh1_minimum_mass():
    """El-Badry+2023 (MNRAS 518, 1057): K = 66.7 km/s, P = 185.59 d, M1 = 0.93 Msun, M2 = 9.62 Msun at i = 126.6 deg,
    so the sin i = 1 minimum must be a few Msun below that: f(M) = 5.7 Msun gives M2,min ~ 7.5-8 Msun."""
    m = float(m2_min(66.7, 185.59, 0.93))
    assert 7.0 < m < 8.5, m


def test_sun_jupiter_scale():
    """K = 12.5 m/s, P = 4332.6 d, M1 = 1: M2 ~ 1e-3 Msun (Jupiter)."""
    m = float(m2_min(0.0125, 4332.6, 1.0))
    assert 0.0008 < m < 0.0011, m
