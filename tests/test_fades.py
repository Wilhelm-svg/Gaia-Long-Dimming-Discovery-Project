"""Tests for the alert-census event features and the SkyMapper cross-check, on synthetic light curves.
Run: .venv\\Scripts\\python.exe -m pytest tests -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from alert_census import event_features, triage, colour_label, extragalactic  # noqa: E402


def test_post_scope_selects_only_after_dr4_window():
    from alert_census import select_alerts, DR4_END
    post = select_alerts("post")
    assert len(post) > 0 and (post.Date > DR4_END).all()
    assert "Gaia21bcv" in set(post.Name)  # published post-window dipper (Hodapp+2024) must be selected


def test_alert_lc_parser_drops_untrusted_and_converts_time(tmp_path, monkeypatch):
    import alert_lc
    monkeypatch.setattr(alert_lc, "ADIR", tmp_path)
    (tmp_path / "GaiaX.csv").write_text("GaiaX\n#Date,JD(TCB),averagemag\n2014-09-07 06:46:36,2456907.78236,untrusted\n"
                                        "2015-02-27 09:34:01,2457080.89862,null\n2015-03-28 21:18:33,2457110.38788,17.98\n")
    d = alert_lc.fetch("GaiaX")
    assert len(d) == 1 and abs(d.g_mag[0] - 17.98) < 1e-9
    assert abs(d.g_obs_time[0] - (2457110.38788 - 2455197.5)) < 1e-6


def test_exclusion_regex_keeps_stellar_comments():
    """Case-insensitive 'Ia' matched 'Gaia' and dropped 111 stellar alerts (2026-12-06)."""
    keep = ["Gaia source dims by ~2 mags", "dusty M dwarf dims by 2 magnitudes", "near ASASSN-13db", "Gaia YSO dims"]
    drop = ["Declining SN candidate", "1 mag slow drop in a candidate QSO", "AGN candidate dims", "galaxy declines",
            "SN Ia fades", "known Seyfert 1 galaxy"]
    assert not extragalactic(pd.Series(keep)).any()
    assert extragalactic(pd.Series(drop)).all()
import skymapper  # noqa: E402

T = np.sort(np.random.default_rng(1).uniform(700, 2700, 70))  # Gaia-like times, BJD - 2455197.5


def lc(dG, dcol=0.0, noise=0.01):
    """dG: G change per epoch; dcol: d(BP-RP)/dG of the fade (0 grey, 0.52 ISM-like)."""
    r = np.random.default_rng(2)
    g = 17 + dG + r.normal(0, noise, len(T))
    bp, rp = g + 0.5 + dcol * dG / 2, g - 0.5 - dcol * dG / 2
    return pd.DataFrame({"g_obs_time": T, "g_mag": g, "bp_mag": bp, "rp_mag": rp,
                         "bp_flux_over_error": 50.0, "rp_flux_over_error": 50.0})


def box(t0, t1, depth):
    return depth * ((T >= t0) & (T <= t1))


def test_single_grey_event():
    f = event_features(lc(box(1400, 1700, 1.5)))
    assert triage(f) == "SINGLE_EVENT"
    assert abs(f["depth"] - 1.5) < 0.1
    assert colour_label({**f, "ism_slope": 0.52}) == "GREY"


def test_dusty_event_colour():
    f = event_features(lc(box(1400, 1700, 1.5), dcol=0.52))
    assert colour_label({**f, "ism_slope": 0.52}) == "DUST_LIKE"


def test_two_episodes_is_repeater():
    f = event_features(lc(box(900, 1100, 1.2) + box(2000, 2200, 1.2)))
    assert triage(f) == "REPEATER"


def test_fade_running_off_the_end_is_long_state():
    f = event_features(lc(box(2300, 9999, 2.0)))
    assert triage(f) == "LONG_STATE"


def test_flat_star_has_no_fade():
    assert triage(event_features(lc(np.zeros_like(T)))) == "NO_FADE_IN_LC"


def test_noise_at_the_threshold_does_not_make_a_repeater():
    """One long 0.55-mag event with noise straddling the 0.5-mag faint threshold is one episode."""
    dG = box(1200, 2000, 0.55) + np.where((T > 1200) & (T < 2000), np.random.default_rng(3).normal(0, 0.08, len(T)), 0)
    f = event_features(lc(dG))
    assert f["n_episodes"] == 1


def test_symmetric_variable_is_not_a_fade():
    f = event_features(lc(1.0 * np.sin(T / 40.0)))
    assert triage(f) == "SYMMETRIC_VAR"


def test_long_low_state_in_the_middle_is_long_state():
    f = event_features(lc(box(1000, 2400, 1.5)))  # faint for ~70% of epochs, bright at both ends
    assert triage(f) == "LONG_STATE"


def _sm(times_gaia, mags, filters=("i", "z")):
    """The same epochs observed in each filter (SkyMapper takes i and z back to back)."""
    mjd = np.asarray(times_gaia) + skymapper.GAIA_T0 - skymapper.MJD_TO_JD
    return pd.concat([pd.DataFrame({"filter": f, "mjd": mjd, "mag_psf": mags, "e_mag_psf": 0.03}) for f in filters],
                     ignore_index=True)


def test_skymapper_confirms_a_real_fade():
    g = 17 + box(1400, 1700, 1.5)
    sm = _sm([1000, 1100, 1500, 1600], [16.5, 16.5, 17.8, 17.9])  # faint while Gaia is faint
    res, _ = skymapper.compare(sm, T, g)
    assert res["verdict"] == "SM_CONFIRMS"


def test_skymapper_one_faint_filter_is_not_a_confirmation():
    """Trial #33: one faint filter alone occurs by chance in ~12% of null trials."""
    g = 17 + box(1400, 1700, 1.5)
    res, _ = skymapper.compare(_sm([1000, 1100, 1500, 1600], [16.5, 16.5, 17.8, 17.9], filters=("i",)), T, g)
    assert res["verdict"] != "SM_CONFIRMS"


def test_skymapper_contradicts_a_gaia_only_fade():
    g = 17 + box(1400, 1700, 1.5)
    sm = _sm([1000, 1100, 1500, 1600], [16.5, 16.5, 16.51, 16.49])  # constant while Gaia "fades"
    res, _ = skymapper.compare(sm, T, g)
    assert res["verdict"] == "SM_CONTRADICTS"


def test_skymapper_clean_filters_flags_and_dates():
    p = pd.DataFrame({"image_id": [20140803102738, 20160828084601, 20190412174937],
                      "flags": [0, 4, 3], "nimaflags": [0, 0, 0], "mag_psf": [17.45, 17.85, 19.12]})
    c = skymapper.clean(p)
    assert len(c) == 2  # flags 4 dropped
    assert abs(c.mjd.iloc[0] - 56872.4359) < 1e-3  # 2014-08-03 10:27:38 UT


def test_skymapper_baseline_survives_a_long_fade():
    """A fade covering ~55% of epochs moved the median baseline into the fade (Gaia19bis, #28)."""
    g = 17 + box(1500, 2700, 1.5)
    sm = _sm([1000, 1100, 2000, 2100], [16.5, 16.5, 17.9, 17.9])
    res, _ = skymapper.compare(sm, T, g)
    assert res["verdict"] == "SM_CONFIRMS"


def test_skymapper_without_baseline_is_not_used():
    g = 17 + box(1400, 1700, 1.5)
    sm = _sm([1500, 1600], [17.8, 17.9])  # only faint-state epochs: no baseline in this filter
    res, _ = skymapper.compare(sm, T, g)
    assert res["verdict"] == "SM_NO_OVERLAP"
