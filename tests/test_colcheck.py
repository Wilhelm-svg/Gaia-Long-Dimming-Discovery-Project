import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from colcheck import ColumnError, colcheck  # noqa: E402


def test_passes_on_full_column():
    colcheck(pd.DataFrame({"a": [1.0, 2.0]}), ["a"])


def test_stops_on_mostly_empty_column():  # the #76 grvs_mag case
    with pytest.raises(ColumnError):
        colcheck(pd.DataFrame({"grvs_mag": [np.nan, np.nan, 12.0]}), ["grvs_mag"])


def test_missing_column():
    with pytest.raises(ColumnError):
        colcheck(pd.DataFrame({"a": [1]}), ["b"])


def test_allow_null():
    colcheck(pd.DataFrame({"ruwe": [np.nan, np.nan, 1.0]}), ["ruwe"], allow_null=("ruwe",))
