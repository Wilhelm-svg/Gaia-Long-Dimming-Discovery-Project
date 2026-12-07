"""rv_epochs.stats on the real DR4 epoch RVs of Gaia BH1 and BH2 (cached by scratch/rv_epoch_validate.py),
plus synthetic artefacts. Published orbits: BH1 P = 185.6 d, K = 66.7 km/s (El-Badry+2023a);
BH2 P = 1277 d (El-Badry+2023b), longer than its DR4 RV span (1232 d), so its period is not tested."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from rv_epochs import OUT, clean, stats  # noqa: E402

BH1, BH2 = 4373465352415301632, 5870569352746779008


def load(sid):
    f = OUT / f"{sid}.parquet"
    if not f.exists():
        pytest.skip("epoch RVs not cached")
    return stats(clean(pd.read_parquet(f)))


def test_bh1_orbit_and_bad_transit_rejected():
    s = load(BH1)
    assert s["verdict"] == "ORBIT_CANDIDATE"
    assert s["n_rejected"] >= 1  # the -175.6 km/s transit contradicted by its pair 0.074 d earlier
    assert 100 < s["amp_clean"] < 160  # 2K = 133 km/s
    assert abs(s["period_d"] - 185.6) / 185.6 < 0.15


def test_bh2_orbit():
    assert load(BH2)["verdict"] == "ORBIT_CANDIDATE"


def synth(v, t=None):
    t = np.sort(np.random.default_rng(2).uniform(0, 2000, len(v))) if t is None else t
    return clean(pd.DataFrame({"obs_time_rv": t, "radial_velocity": v, "radial_velocity_error": 2.0,
                               "rv_validity_flag": True, "outlier_status": 0}))


def test_single_outlier_is_artefact():
    v = np.random.default_rng(1).normal(0, 2, 30)
    v[7] = 300.0
    assert stats(synth(v))["verdict"] == "ARTEFACT_LIKE"


def test_two_bad_epochs_at_one_end_is_artefact():
    v = np.random.default_rng(4).normal(0, 2, 40)
    v[[5, 25]] = 700.0  # two separate bad epochs, nothing in between (TYC 2059-363-1 pattern)
    assert stats(synth(v))["verdict"] == "ARTEFACT_LIKE"


def test_outlier_contradicted_by_its_pair_is_rejected():
    rng = np.random.default_rng(3)
    t = np.sort(rng.uniform(0, 2000, 30))
    t[11] = t[10] + 0.074
    v = rng.normal(0, 2, 30)
    v[11] = -200.0
    s = stats(synth(v, t))
    assert s["n_rejected"] == 1 and s["verdict"] == "ARTEFACT_LIKE"
