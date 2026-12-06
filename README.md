# Gaia DR4 discovery prototype

The goal is to find uncatalogued anomalies in Gaia DR4 (released 2026-12-02) on a laptop, without bulk downloads. Current strategy and the evidence behind it: `docs/strategy_review_2026-12-06c.md`. Every search we run is logged in `docs/trial_log.md`; the knowledge base is `docs/kb/` (00-08).

## Tracks (as of 2026-12-06c)
- **Main: fading-alert census** (`src/alert_census.py`). Every fading stellar Gaia Science Alert inside the DR4 window (2014-07 to 2020-01): match to DR4, measure the event from the alert light curve (`src/alert_lc.py`) and its colour behaviour from DR4 epoch photometry (`src/lightcurves.py`), place it on the CMD, and triage. No population study of fading alerts exists (docs/kb/06).
- **Second: all-sky directional dimming search** (`src/dimming.py` v5, `src/dim_select.py`). Server-side `vari_summary` selection; injection recall 0.76, real alert recall 0.61. A v6 asymmetry branch is queued (strategy review §5).
- **Verification:** SkyMapper DR4 for the southern sky (`src/skymapper.py`, validated in `src/validate_skymapper.py`), ZTF for dec > -30 (`src/xverify.py`, `src/deep_vet.py`), NEOWISE/AllWISE (`src/wise.py`), ASAS-SN (`src/asassn.py`), Sesame/VSX novelty checks (`src/known_check.py`, `src/novelty.py`), all chained in `src/vet_chain.py`.
- Frozen or archived: latent-space novelty (A/A+), RV-deficit EBs (C), UCD epoch H-alpha (D). Old scripts are in `src/archive/`.

## Run (PowerShell)
```
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe -u src\alert_census.py
.venv\Scripts\python.exe -u src\validate_skymapper.py
```
All archive queries are cached in `data/cache` (parquet plus the ADQL text, for provenance).

Note for Windows: start long jobs in their own process, not with `Start-Process -NoNewWindow` from an interactive shell, which shares the console and can wedge it.

## Environment
- Python 3.12 venv in `.venv`.
- Packages: numpy, pandas, scipy, scikit-learn, pyarrow, matplotlib, requests, astropy, astroquery, pytest.
