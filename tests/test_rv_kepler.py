import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import rv_kepler as k


def _star(P, e, K, n=20, seed=0, err=1.0):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(0, 1700, n)) + 1700.0
    v = k.model([P, e, 1700.3, K, 1.0, -12.0], t) + rng.normal(0, err, n)
    return pd.DataFrame({"obs_time_rv": t, "radial_velocity": v, "radial_velocity_error": np.full(n, err)})


def test_recovers_eccentric_orbit():
    r = k.fit(_star(15.6, 0.45, 40.0), 1.0)
    assert abs(r["P"] / 15.6 - 1) < 0.01
    assert abs(r["e"] - 0.45) < 0.1
    assert r["model"] == "eccentric"


def test_circular_orbit_stays_circular():
    r = k.fit(_star(5.7, 0.0, 50.0, seed=1), 1.0)
    assert abs(r["P"] / 5.7 - 1) < 0.01
    assert r["model"] == "circular"


def test_mass_function_matches_formula():
    r = k.fit(_star(10.0, 0.0, 30.0, seed=2, err=0.1), 1.0)
    fm = 10.0 * 86400 * 30e3 ** 3 / (2 * np.pi * 6.674e-11) / 1.989e30
    assert abs(r["f_m"] / fm - 1) < 0.05
