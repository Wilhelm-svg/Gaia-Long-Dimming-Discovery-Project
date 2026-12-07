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

## Root causes we had wrongly attributed to "the service is down"
- **VizieR**: astroquery reads `conf.server` once at import, so changing it later still queried CDS; and the
  all-catalogue cone (no `-source`) is too heavy for the CfA mirror. Named-catalogue cones on IDIA/CfA work.
- **ARI slowness**: vari_* range queries are full scans; chunking multiplied the cost. Bulk files instead.
- **ZTF period FAP**: not a service problem but an uncalibrated statistic (#46c).

## How to find a catalogue
1. RegTAP on GAVO DC: `SELECT ivoid, res_title FROM rr.resource WHERE ivoid LIKE 'ivo://cds.vizier/%' AND
   1=ivo_nocasematch(res_title, '%keyword%')`.
2. Query it with `vizier.cone('<id>', ra, dec, r)`; check a positive control first (`scratch/vizier_test.py`).

## Rules
- A failed query is ERROR, never "no match" (`vizier.VizierError`, `sts_channel.simbad` marks failed batches).
- Be patient: retries with growing waits (15-45 s) before giving up; shared services are busy, not dead.
