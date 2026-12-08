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

## Is a long job healthy? (`.\st`)
`.\st` (tools/watch.py) prints one line per job started with `tools\bg.py`: RUNNING (log moved in the last
15 min, with the latest progress/ETA line), STALLED (alive, silent > 15 min), CRASHED (gone without DONE, a
non-zero chain step, or a Traceback, with the error line), DONE. It also counts ERROR/FAILED lines, because a
job can "run" while every query fails. `.\st 30` changes the stall limit; `.\st log NAME` shows a log's tail.
Validated on three deliberate test jobs (crash, stall, ok): all three classified correctly. New loops use
`src/progress.py` (bar, count, ETA). Rule: run a new pipeline on a handful of items first (most scripts take a
limit argument), and check `.\st` a few minutes after any launch, not hours later.

## Running long jobs (Windows)
Anything that takes more than ~20 s goes through the detached launcher, and progress is read from `logs/`:
```
.venv\Scripts\python.exe tools\bg.py src\alert_census.py post     # returns immediately
.venv\Scripts\python.exe tools\status.py                          # running jobs + log tails
```
Root cause (2026-12-06/07, confirmed with timestamps): the agent's shell tool returns after about 10-15 s without output, but the command keeps running in the same shell, and every later command waits behind it. So a `Start-Sleep 240` or a 2-minute script "freezes" the shell for its whole duration. Rule: nothing longer than ~10 s in the interactive shell, including sleeps. `tools/bg.py` starts the job with `DETACHED_PROCESS`, so it holds no console handles. `.ps1` scripts are blocked by the execution policy here, so the helpers are Python.

## External services (state on 2026-12-07)
| Need | Use | Notes |
|---|---|---|
| SIMBAD | IDIA mirror `https://simbad.idia.ac.za/simbad/sim-tap` (0.8 s), Harvard as fallback | CDS Strasbourg offline since late Oct 2026 (cybersecurity incident). `novelty.simbad_cone`, `simbad_refs` |
| VizieR | `https://vizier.idia.ac.za/viz-bin/asu-tsv` or Harvard `asu-tsv` | TAPVizieR at CDS and IDIA does not answer |
| Gaia DR4 TAP | ESA, failing over to ARI Heidelberg `https://gaia.ari.uni-heidelberg.de/tap` | automatic in `tap.query` |
| Gaia epoch photometry | DR4 bulk CDN (`src/gaia_bulk.py`; used automatically by `lightcurves.fetch`), DataLink as fallback | identical to DataLink (trial #42). ~15 MB per star for G only, ~45-65 MB with BP/RP. Alert light curves (`src/alert_lc.py`) for post-2020 Gaia data. Full playbook: `docs/kb/10-data-access-playbook.md` |
| ATLAS forced photometry | `src/atlas.py`, batch: `src/atlas_batch.py` | token in the git-ignored `.env` (`ATLAS_TOKEN=...`); never commit it. Difference flux: per-camera reference correction in `evidence.atlas_lc` |
| ADS literature (full text) | `evidence.ads` | `ADS_TOKEN` in `.env`; TNS discovery reports are excluded as "papers" |
| NEOWISE, many stars at once | `src/neowise_batch.py` (IRSA TAP_UPLOAD) | one job for 200 positions instead of a 3-5 min cone each; matches the cones exactly. Since trial #40 it keeps only the nearest detection per exposure (cache `neowise2_*`) and flags blends |
| ASAS-SN light curves | Sky Patrol V3 `https://asassn-v3.ifa.hawaii.edu`, `src/asassn.py` | V2/pyasassn retired 2026-12-01. V3 resolves Gaia DR4 ids (`/v3/gaia/dr4/<id>/light-curves`), CSV via `format=csv`. One request at a time (HTTP 429 with 4 threads) |
| Gaia alert light curves offline | `alert_lc.OFFLINE = True` / `alert_scan.py --cached` / `rd_census.py --offline` | gsaweb stopped answering on 2026-12-07; 5,083 light curves are cached in `data/alert_lc/` |
| Slow surveys on the novel tiers only | `src/survey_batch.py <ztf|asassn>`, `evidence.py --fast` | the full pool is checked against fast surveys; ZTF (~40 s/star) and ASAS-SN only for tiers A/B/C |
| Several steps in one detached job | `tools/bg.py --log NAME tools/chain.py "src/a.py x" "src/b.py"` | stops at the first failure |

## Batch evidence chain
`src/evidence.py` runs every check on every census lead (neighbours, SIMBAD status, VSX, ADS, ZTF, SkyMapper, NEOWISE; ATLAS via `atlas_batch.py`) with one window test per survey and a null window on the same star. Output `results/evidence.csv`, ranked by the number of independent instruments that confirm. `src/alert_scan.py` scans the light curves of all ~13,000 stellar alerts for fades, whatever the alert comment says.
| Live service checks | `.venv\Scripts\python.exe -m pytest tests\test_services.py -q` | positive controls, so a dead mirror fails loudly |

## Environment
- Python 3.12 venv in `.venv`.
- Packages: numpy, pandas, scipy, scikit-learn, pyarrow, matplotlib, requests, astropy, astroquery, pytest.
