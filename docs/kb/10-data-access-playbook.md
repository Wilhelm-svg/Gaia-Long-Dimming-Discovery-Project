# Data-access playbook: what to do when a service fails (verified 2026-12-07)

Every row was tested in this project; trial numbers refer to `docs/trial_log.md`.

## Gaia DR4

| Need | First choice | Fallback(s) | Notes |
|---|---|---|---|
| Catalogue queries (gaia_source, vari_summary, ...) | ESA TAP `gea.esac.esa.int/tap-server/tap` | ARI Heidelberg `gaia.ari.uni-heidelberg.de/tap` (automatic in `tap.query`) | ARI has 59 gaiadr4 tables but **no ap_xp** and no epoch photometry; single-source `vari_summary` lookups can time out there. `alert_census.dr4_context` queries ap_xp separately so the census still runs without it. AIP returned 502; ASDC unreachable; OBSPM has no epoch tables. |
| Epoch photometry (G, BP, RP per transit) | **Bulk CDN** `src/gaia_bulk.py` (#42) | DataLink `gea.esac.esa.int/data-server/data` | Bulk files are identical to DataLink (validated 3/3). Listing: S3 API at `gaia-dr4.eu-1.cdn77-storage.com/?prefix=...&delimiter=/`. Files: `Photometry/EpochPhotometry/data/region=<nested-HEALPix code>/sector_NNN/*.parquet`, sorted by source_id. Cost: ~66 kB per footer, ~12 MB (G only) or ~45-65 MB (10 columns) per row group. Use G-only first, then full columns for survivors (`rd_census.py`). |
| Size of any DR4 product | `cdn.gea.esac.esa.int/Gaia/gdr4/_catalogue_sizes.txt` | | epoch_photometry 7.2 TB (5.3 TB in 33,470 files); epoch_astrometry, xp_epoch_spectrum etc. only on request (Golden Sample G < 16 is public). |
| Epoch RVs (per RVS transit) | **Bulk CDN** `gaia_bulk.fetch(..., product="rv_single")` (#44d) | DataLink | `Spectroscopy/RvsEpochParametersSingle/`, same region/sector layout; 100-136 MB per row group for all columns, so pass `cols`. Validated on BH1/BH2 (counts and amplitudes equal `all_source_rvs`). |
| Large ARI queries | sync, split by source_id range | | **ARI sync returns at most 100,000 rows silently** (`tap.query` now raises on exactly 100,000). ARI's async queue stalled on 2026-12-07. Joins with `vari_summary` took ~600 s per HEALPix level-2 chunk while other jobs ran; do not run more than ~4 heavy ARI queries at once. ESA's ADQL parser rejects `CASE`. |

## Known traps in DR4 data products (read the DPAC paper's caveats before setting cuts)
- `all_source_rvs` amplitudes: template-mismatch artefacts and spurious ±200-300 km/s robust-amplitude shoulders for G_RVS > 12 (Lobel+2026 §2.4.1). Even BH1's `rv_amplitude_robust` (266.7 km/s) is set by one bad transit; check epoch RVs with the field-of-view pair test (`src/rv_epochs.py`).
- `vari_short_timescale`: frequencies > 25 /d with amplitude > 0.14 mag give ~470k sources, mostly artefacts (pile-up at 67-68 /d, 40% blended). Use the DR4 classifier (`vari_classifier_result.classifier_best_class_name`, which has BLAP, SDB, WD, ZZLEP classes) instead of raw frequencies.
- `nss_vim_fl`: VIM companions are mostly unresolved, so resolved neighbours cannot validate VIM directions (#45).

## Gaia Science Alerts (gsaweb.ast.cam.ac.uk)
- Stopped answering on 2026-12-07 (also from an external fetcher, so it is down, not blocking us). No Wayback copies of the light-curve CSVs.
- 5,083 light curves are cached in `data/alert_lc/`. Use `alert_lc.OFFLINE = True`, `alert_scan.py --cached` or `rd_census.py --offline`.
- For 2014.6-2020.1 the same Gaia data come from DR4 epoch photometry (bulk route). After 2020 there is no public substitute for Gaia, so use ZTF, ATLAS, ASAS-SN and NEOWISE.

## Independent surveys
| Survey | Access | Pitfalls found |
|---|---|---|
| ZTF | IRSA light-curve API (`deep_vet.ztf_lc`) | ~40-400 s per star; run only on the novel tiers (`survey_batch.py ztf`). |
| ATLAS forced photometry | `src/atlas.py` (token in `.env`) | Shared queue (~1,100 tasks). Task URLs are stored in `data/atlas/<id>.task` so restarts resume instead of duplicating; failed tasks are deleted. `atlas_batch` reports `as_completed`. ATLAS-South starts in 2022, so pre-2022 events south of about Dec -45 have no coverage. |
| ASAS-SN | Sky Patrol **V3** `asassn-v3.ifa.hawaii.edu` (`src/asassn.py`) | V2/pyasassn retired 2026-12-01. V3 resolves Gaia DR4 ids; CSV via `format=csv`; HTTP 429 with 4 threads, so requests are serialised. 8" pixels dilute depths in crowded fields (Gaia23btd: half of Gaia's depth). |
| NEOWISE | IRSA TAP_UPLOAD batch (`src/neowise_batch.py`) | Keep only the nearest detection per exposure (#40); flag blends. |
| AllWISE W3/W4 | IRSA TAP | Catalogue S/N is unreliable on structured plane backgrounds. Check the image (`scratch/dhm_w3mf.py`): Gaia20dhm's "S/N 7.2" W3 was 1.1σ. |
| SkyMapper | `src/skymapper.py` | Supporting evidence only (#27-#33). |
| SIMBAD | IDIA mirror | CDS Strasbourg offline since Oct 2026. |
| ADS | API token in `.env` | Search every designation (source_id, AllWISE, ASAS-SN V3, J-name stems), not only the alert name. Check DR3→DR4 id changes (Gaia17bpp's id changed). Tables in arXiv HTML can hold ids that ADS full text does not index (`scratch/arxiv_24fw_tab.py`). |

## Shell and job rules (Windows)
- Long jobs: `tools/bg.py [--log NAME] script args` (DETACHED_PROCESS, UTF-8 output). Read results from `logs/*.out` with a file reader, not from the console.
- Do not launch a job in the same batch as the edit of the file it runs. Three runs used stale code that way.
- Write result files atomically (`tap.save_csv`); write shared caches with merge plus atomic replace (`gaia_bulk.footer`).
