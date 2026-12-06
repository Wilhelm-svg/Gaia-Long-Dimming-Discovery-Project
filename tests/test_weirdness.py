"""Unit test for the unsupervised RF weirdness (src/weirdness.py), synthetic data only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from weirdness import weirdness  # noqa: E402


def test_object_breaking_the_correlation_is_weirdest():
    """400 objects on a tight x-y correlation; one object with ordinary x and ordinary y marginals but
    off the correlation. Its 1-D values are unremarkable, so only the joint structure flags it."""
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1, 400)
    X = np.column_stack([x, x + rng.normal(0, 0.05, 400), rng.normal(0, 1, 400)])
    X[0] = [1.0, -1.0, 0.0]
    w, _ = weirdness(X, n_trees=200, seed=2)
    assert np.argmax(w) == 0
