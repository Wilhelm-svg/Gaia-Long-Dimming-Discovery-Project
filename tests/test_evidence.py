"""Unit tests for the batch evidence chain (src/evidence.py), synthetic data only."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import evidence  # noqa: E402

rng = np.random.default_rng(5)
T = np.sort(rng.uniform(58000, 61000, 600))  # ~every 5 d over 8 yr
W0, W1 = 59000.0, 59300.0


def y_with(depth, noise=0.03):
    return rng.normal(0, noise, len(T)) + depth * ((T >= W0) & (T <= W1))


def test_real_fade_confirms():
    assert evidence.window_test(T, y_with(1.0), W0, W1)["verdict"] == "CONFIRMS"


def test_flat_star_contradicts_a_deep_gaia_fade():
    assert evidence.window_test(T, y_with(0.0), W0, W1, contra_depth=1.5)["verdict"] == "CONTRADICTS"


def test_no_epochs_in_window_is_no_coverage():
    t = T[(T < W0) | (T > W1)]
    assert evidence.window_test(t, np.zeros(len(t)), W0, W1)["verdict"] == "NO_COVERAGE"


def test_a_variable_star_is_not_confirmed_by_its_ordinary_scatter():
    y = 0.6 * np.sin(T / 7.0) + rng.normal(0, 0.03, len(T))  # 0.6 mag pulsator, no event
    assert evidence.window_test(T, y, W0, W1)["verdict"] != "CONFIRMS"


def test_null_window_avoids_the_event_and_needs_gaia_at_baseline():
    gt = np.arange(57000, 61000, 20.0)
    gg = 17 + 1.0 * ((gt >= W0) & (gt <= W1))
    nw = evidence.null_window(W0, W1, T, gt, gg, 17.0)
    assert nw is not None and (nw[1] < W0 or nw[0] > W1)


def test_window_v2_includes_a_shallow_onset(tmp_path, monkeypatch):
    import alert_lc
    t = np.arange(800.0, 3600.0, 15.0)  # Gaia time
    g = 17.4 + rng.normal(0, 0.01, len(t)) + np.interp(t, [2000, 2100, 2200, 2300], [0, 0.3, 1.5, 0], left=0, right=0)
    monkeypatch.setattr(alert_lc, "fetch", lambda name: pd.DataFrame({"g_obs_time": t, "g_mag": g}))
    w0, w1 = evidence.event_window_v2("X")
    # 0.2 mag is crossed at t ~2067 (first sample 2075); the old 0.5-mag rule starts at ~2117
    assert w0 - evidence.GAIA_MJD0 < 2100


def test_atlas_per_camera_reference_is_removed(monkeypatch):
    """Two cameras with different reference fluxes: the offset must not look like a fade."""
    import atlas
    t = np.sort(rng.uniform(58000, 61000, 800))
    cam = np.where(rng.random(len(t)) < 0.5, "01a", "02a")
    star = 100.0  # uJy
    diff = np.where(cam == "01a", 0.0, -40.0) + rng.normal(0, 3, len(t))  # 02a reference is 40 uJy brighter
    diff -= star * 0.6 * ((t >= W0) & (t <= W1))  # real 60% fade
    raw = pd.DataFrame({"MJD": t, "uJy": diff, "duJy": 3.0, "F": "o", "err": 0, "mag5sig": 19.5, "chi/N": 1.0,
                        "Obs": [c + "1234o" for c in cam]})
    monkeypatch.setattr(atlas, "fetch", lambda *a, **k: raw)
    r = SimpleNamespace(source_id=1, ra=0, dec=0, g_base=-2.5 * np.log10(star / 3631e6))
    tt, y, _ = evidence.atlas_lc(r, W0, W1)
    res = evidence.window_test(tt, y, W0, W1)
    assert res["verdict"] == "CONFIRMS"
    assert abs(res["median_event_delta"] - (-2.5 * np.log10(0.4))) < 0.15  # ~1.0 mag


def test_neowise_nearest_drops_blended_neighbour():
    """Trial #40: two detections per exposure (target 0.4", neighbour 2.5" and 3.5 mag brighter);
    only the target's survive, and the star is flagged as blended."""
    from wise import blended, nearest
    ra, dec = 100.0, -30.0
    mjd = np.repeat(np.arange(58000.0, 58010.0), 2)
    off = np.tile([0.4, 2.5], 10) / 3600
    d = pd.DataFrame({"mjd": mjd, "ra": ra + off / np.cos(np.radians(dec)), "dec": dec,
                      "w1mpro": np.tile([15.0, 11.5], 10)})
    n = nearest(d, ra, dec)
    assert len(n) == 10 and (n.w1mpro == 15.0).all() and blended(n)


def test_neowise_single_source_not_blended():
    from wise import blended, nearest
    d = pd.DataFrame({"mjd": np.arange(58000.0, 58010.0), "ra": 100.0, "dec": -30.0, "w1mpro": 15.0})
    assert not blended(nearest(d, 100.0, -30.0))
