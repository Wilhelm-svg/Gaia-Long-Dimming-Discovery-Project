# Data sources that work, and where each need is served (tested 2026-12-07)

Source: `scratch/service_matrix.py` → `results/service_matrix.csv` (2 tries, 90 s timeout, 20 s apart),
`scratch/find_dr4.py` (TAP_SCHEMA search), `scratch/registry_search.py` (IVO registry on GAVO DC).
Re-run the matrix before blaming a channel on "no data".

## Status
| Service | Status | Use it for |
|---|---|---|
| ESA Gaia TAP / DataLink | **down (HTTP 503 for >1 day)** | nothing until back; `tap.query` still tries it first |
| ESA bulk CDN (cdn.gea.esac.esa.int + S3 listing) | works | all DR4 epoch photometry, epoch RVs, whole-table scans of vari_* (`gaia_bulk.fetch/scan`) |
| ARI Heidelberg Gaia TAP | works, slow (~30 s for a trivial query) | DR4 gaia_source / all_source_rvs / NSS by primary key; never range scans of vari_* tables (full scans) |
| AIP, CADC, ESASky | down or wrong endpoint (405, connection refused, 503) | |
| IRSA TAP | works | Gaia DR1-DR3 (no DR4), AllWISE/NEOWISE, ZTF light curves (separate API) |
| GAVO DC TAP (dc.g-vo.org) | works, fast | **LAMOST DR6 MRS multi-epoch RVs (`lamost6.ssa_mrs`), LAMOST LRS, RAVE, SDSS, Gaia DR3 lite**, and the **IVO registry (rr schema)** for finding any other catalogue |
| NOIRLab Data Lab TAP | works | AllWISE and survey catalogues (output format differs; parse VOTable) |
| MAST (astroquery Catalogs, CAOM TAP) | works | GALEX (used in #49), Pan-STARRS, TESS |
| HEASARC TAP | works | X-ray/UV catalogues |
| ESO catalogue TAP | works | VVV, Gaia-ESO, UltraVISTA |
| SkyMapper TAP | works | southern photometry |
| NED TAP | works | extragalactic |
| SIMBAD | CDS down; **IDIA mirror (0.4 s)** and CfA (`simbad.cfa.harvard.edu`) work | novelty (`novelty.SIMBAD_MIRRORS`) |
| VizieR | CDS, IUCAA, NAO, INASAN, China-VO down; **vizier.idia.ac.za (4 s) and vizier.cfa.harvard.edu (1.5 s) work** through the classic ASU CGI | any published catalogue by id (`src/vizier.py`) |
| TAPVizieR, CDS XMatch | down everywhere | use `src/vizier.py` cones instead |
| reg.g-vo.org | TLS certificate fails | use dc.g-vo.org/tap for RegTAP queries |

## Second pass (same day, `results/service_matrix_history.csv` keeps every run)
- ESA Gaia TAP is **intermittent** (one 200 after 32 s, then 503 again); DataLink answers 200 with an empty
  body; gsaweb (Gaia alerts) refuses connections. All three are routed around, so nothing waits on them.
- **The bulk CDN has far more than epoch data** (`Gaia/gdr4/`, 21 product folders): `Astrophysical_parameters/`
  ApXp (GSP-Phot Teff, extinction; 295 GB, which ARI lacks), ApHot (ESP-HS hot-star Teff/log g, 1 GB), ApEmission
  (ESP-ELS incl. Wolf-Rayet WC/WN probabilities, 4.4 GB), extinction maps; `Science_Alerts/` (10,856 alerts mapped
  to DR4 source_ids, 213 kB); `Cross_match/`, `Non-single_stars/`, `SpuriousSignal/`, `GaiaSource/`. Same
  region/sector layout, so `gaia_bulk.fetch(product=...)` (per source) and `gaia_bulk.scan(...)` (whole table,
  selected columns) both work.
- **Alerts without the alerts server:** the Science_Alerts map plus DR4 epoch photometry covers every alert of
  2015-2020; `rd_census.gaia_lc` falls back to DR4 photometry when an alert light curve is not cached.
- Other services used by the pipeline answer: ZTF light-curve API (13.5 s), ASAS-SN V3, ATLAS, VSX, arXiv.

## Root causes we had wrongly attributed to "the service is down"
- **VizieR**: astroquery reads `conf.server` once at import, so changing it later still queried CDS; and the
  all-catalogue cone (no `-source`) is too heavy for the CfA mirror. Named-catalogue cones on IDIA/CfA work.
- **ARI slowness**: vari_* range queries are full scans; chunking multiplied the cost. Bulk files instead.
- **ZTF period FAP**: not a service problem but an uncalibrated statistic (#46c).

## Third pass (2026-12-07 evening): more blocks traced to their causes
- **Galactic WR catalogue (Rosslowe & Crowther, Sheffield)**: the HTTPS certificate does not cover
  `pacrowther.staff.shef.ac.uk`; plain HTTP serves the same public table (718 stars, refs to 2026).
  `scratch/wrcat_fetch.py` + `scratch/wrcat_match.py`; parsed copy in `data/cache/wrcat.csv`. Wayback answered 429.
- **ARI has no `gaiadr3.astrophysical_parameters`** (HTTP 400 "Unknown table"), so DR3 ESP-ELS labels cannot
  come from ARI; IRSA and GAVO DC do not host it either. ARI also answers **503 "TAP service too busy"** under
  load: wait 30-240 s between tries (`cc_channel.ari`), never hammer it.
- **Service-matrix false negatives**: ADS was probed without its token (401) and the MAST API without a request
  (500); AIP refuses POST on /sync (405) and its GET answers an HTML page, so AIP's TAP endpoint is not at /tap.
  The probes now send what the pipeline sends; error notes now show the service's own message.
- **Gaia DR4 mirrors**: a TAP_SCHEMA search of 10 services (`scratch/dr4_mirrors.py`) found DR4 Gaia tables
  only at ESA and ARI. The bulk CDN stays the primary route for everything that is not a primary-key lookup.
- **Small whole tables are cheaper from the CDN than from any TAP**: VariCompactCompanion (22 MB),
  VariPlanetaryTransit (4 MB), VariMicrolensing (23 MB), VariFlaringStar (94 MB) download whole in minutes with
  `gaia_bulk.scan(product, None, all_rows, name, workers=32)`; tiny files are latency-bound, so use many workers.
- **Our own launch race**: a job launched in the same step as the file it runs was written fails with "No such
  file" (3 times today). Write the file, then launch in the next step.

## Fourth pass (2026-12-07 ~17:00)
- **ESA Gaia TAP is back** (200 in 2.8 s). Patience worked: the DR3 tables ARI lacks were fetched at once
  (`scratch/esa_dr3_checks.py`, cached). Keep using `tap.query` (ESA first, ARI failover); run DR3-only lookups
  in a batch whenever the matrix shows ESA up.
- **More probe false negatives fixed:** MAST Pan-STARRS TAP path is `ps1dr2` (MAST's own error message lists
  the valid paths); HEASARC rejects FORMAT=csv but works with the VOTable default; AIP's /tap/sync returns an
  HTML page (now counted as down, not up). ADS and the MAST API answer once probed properly.
- **IRSA DUST service** (`cgi-bin/DUST/nph-dust`, Schlafly & Finkbeiner E(B-V)) works and is cached per position
  (`sdb_redden.ebv`); a missing value is ERROR, never zero.
- **ADS full-text novelty check** (`src/ads_check.py`) with a positive control (Gaia BH2: 18 papers).
- **The DR4 NSS orbit tables are now local** (5.9M two-body solutions, NssMasses): every future binary
  candidate is checked against DR4's own orbits with no network call. 32 workers read the 1,788 small files in
  ~10 min (16 workers took 40 min).
- Still down: CADC, ESASky, TAPVizieR, CDS hosts, gsaweb, NOIRLab (timeouts today), DataLink (empty body).
- **Root cause of slow bulk scans:** `gaia_bulk.scan` read small files with one HTTP range request per column
  chunk, so it was latency-bound (~10 files/min on NssTwoBodyOrbit). Files < 30 MB are now fetched with one GET
  and parsed in memory: 1,788 files in 6 min. 
- **Our own guard misfired:** `tap.query` treats exactly 2,000 rows as a silent row cap; an IN list of 2,000
  ids legitimately returns 2,000. Chunk IN lists at 1,999.

## Fifth pass (2026-12-07 ~22:00): 28 of 39 endpoints up
- Up now: ESA and ARI Gaia TAP, GAVO, IRSA, MAST (Pan-STARRS `ps1dr2`, CAOM, API), HEASARC, NED, ESO, SkyMapper,
  SIMBAD (IDIA and Harvard, which is back), VizieR (IDIA, CfA), bulk CDN, ZTF, ASAS-SN, ATLAS, ADS, VSX, arXiv.
- **New source: SDSS DR17 (APOGEE spectra and RVs) through SkyServer's SQL web service**,
  `https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch?cmd=<SQL>&format=csv` (tables apogeeStar:
  nvisits, vscatter; apogeeVisit: per-visit RVs). Positive control 2M00431825+6154402 recovered. `src/ext_rv.py`.
  APOGEE targeted mostly giants, northern and disk fields; none of our bright dwarf binaries is in it.
- **DR4 epoch RVs cost ~20 MB per star from the bulk CDN** (one large row group per star group): 352 stars in
  ~18 min with the existing parallel fetch. Acceptable; no faster route found (DataLink still returns empty).
- Still down: CDS hosts and all TAPVizieR, CADC, ESASky, AIP TAP, NOIRLab, gsaweb, DataLink.

## Sixth pass (2026-12-07 ~23:00): DataLink fixed, two more mirrors
- **Gaia DataLink root cause: our parameters, not the service.** We sent the DR3 form
  (`ID=Gaia DR3 <id>`, `DATA_STRUCTURE=INDIVIDUAL`, no `RELEASE`): empty body or HTTP 500. DR4 wants
  `RELEASE=Gaia DR4`, `ID=<bare source_id>[,<id>...]`, `DATA_STRUCTURE=DATAMODEL_GAIA` (or `DATAMODEL_STANDARD`),
  `LINKING_PARAMETER=SOURCE_ID`, `FORMAT=csv`, `VALID_DATA=false` (ESA "Datalink products serialisation" page).
  GET and POST both work. `src/datalink.py` (cached per product and source).
- **Cost: ~10-30 kB per star, but ~18 s of server time per star** (1 id 26 s, 2 ids 45 s, 3 ids 62 s). With
  3 concurrent batches of 5: ~12 s per star. The bulk CDN costs ~20 MB per star but ~3 s per star in parallel.
  Rule: DataLink for tens of stars or for products that are awkward in bulk (epoch astrometry, XP/RVS
  spectra); the bulk CDN for hundreds of stars.
- **VizieR China-VO mirror answers over plain http** (`http://vizier.china-vo.org`, VizieR 7.6.1); we had only
  tried https. NAOJ (`http://vizier.nao.ac.jp`) still times out on port 80.
- **SIMBAD at `simbad.cfa.harvard.edu`** (the host name on the CDS status page) answers TAP.
- CDS services restored after the incident (status page): HiPS2FITS cutouts, MocServer, Sesame on the IDIA mirror.
  All are in `scratch/service_matrix.py` now.
- **NOIRLab Astro Data Lab works through its REST query manager.** Its TAP answers 502 (server side); the REST
  call answered 401 because it needs a token, and the public anonymous token `anonymous.0.0.anon_access`
  (header `X-DL-AuthToken`, as the astro-datalab client sends) works. `src/noirlab.py`. 93 schemas, including
  **DESI DR1** (`desi_dr1.zpix`: spectra and redshifts, c z = RV for stars), **NOIRLab Source Catalog DR2**
  (`nsc_dr2.meas`: multi-epoch photometry; `nsc_dr2.variable`), Legacy Surveys DR10/DR11, DELVE, DECaPS,
  SkyMapper DR4, VHS, UKIDSS, unWISE, CatWISE, SDSS DR17, Gaia DR1-DR3 (no DR4), and precomputed 1.5"
  crossmatches of Gaia DR3 to all of them (`gaia_dr3.x1p5__gaia_source__<schema>__<table>`).
- **CADC was never down for us: it moved domain.** The old host `ws.cadc-ccda.hia-iha.nrc-canada.ca` is
  dead; the registry (GAVO RegTAP `rr.interface`) gives `https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus`,
  which answers TAP. Also `https://ws-uv.canfar.net/youcat` (CANFAR user catalogues). Lesson: when a service
  "is down", ask the registry for its current access URL before waiting.

## How to find a catalogue
1. RegTAP on GAVO DC: `SELECT ivoid, res_title FROM rr.resource WHERE ivoid LIKE 'ivo://cds.vizier/%' AND
   1=ivo_nocasematch(res_title, '%keyword%')`.
2. Query it with `vizier.cone('<id>', ra, dec, r)`; check a positive control first (`scratch/vizier_test.py`).

## Rules
- A failed query is ERROR, never "no match" (`vizier.VizierError`, `sts_channel.simbad` marks failed batches).
- Be patient: retries with growing waits (15-45 s) before giving up; shared services are busy, not dead.

## Seventh pass (2026-12-08)
- **Batch crossmatch instead of per-star cones (GAVO DC):** POST `UPLOAD=t,param:t` with a VOTable of (source_id, ra, dec) and JOIN `tap_upload.t` against `lamost6.ssa_mrs` on `CONTAINS(ssa_location, CIRCLE(...))`: 400 stars per call, 3,427 stars in 2 min instead of ~6 h; validated 40/40 identical to cones (`src/ext_phase.prefetch`, `scratch/_upload_check.py`).
- **VizieR mirrors hold different catalogues:** J/A+A/711/A217 is on CfA but not IDIA. `vizier.cone` now tries every mirror on 'not found' and ignores cached 'not found' replies (they had been cached as empty results).
- **SIMBAD positions are J2000; DR4 is J2017.5.** Every SIMBAD match (`sts_channel.simbad`, `census_simbad`) now moves positions back with DR4 proper motions first.
- **ATLAS forced photometry:** on 2026-12-08 tasks sat 30-60 min queued and > 1 h running each (server load), so ATLAS runs as its own job with a 10-min heartbeat, never as a step that blocks other results.
- **LAMOST MRS multi-epoch coverage is sparse:** only 4 of 3,427 dark-companion candidates have >= 3 nights. Count coverage with one query before building a test on a survey.
