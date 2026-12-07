import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np  # noqa: E402

from triple_test import mg_ms, r_pred  # noqa: E402


def test_dark_limit_recovers_mass_and_unit_ratio():
    # M1 = 1, Mc = 1, P = 1 yr, parallax 1 mas: alpha = (2)^(1/3) * 0.5 mas; a very bright system makes beta ~ 0
    alpha = 2 ** (1 / 3) * 0.5
    R, Mc, beta = r_pred(alpha, 1.0, 365.25, 1.0, -10.0, twin=False)
    assert abs(Mc - 1.0) < 0.01 and abs(R - 1.0) < 0.01 and beta < 1e-4


def test_companion_brighter_than_system_is_excluded():
    # a 1.4 Msun companion (M_G ~ 3) cannot hide next to a system with M_G = 6
    alpha = 1.0 * ((1.0 + 1.4) ** (1 / 3)) * (1.4 / 2.4)
    R, Mc, beta = r_pred(alpha, 1.0, 365.25, 1.0, 6.0, twin=False)
    assert np.isnan(R)


def test_ms_table_monotonic_enough():
    assert mg_ms(1.0) < mg_ms(0.5) < mg_ms(0.2)
    assert 4.0 < mg_ms(1.0) < 5.2
