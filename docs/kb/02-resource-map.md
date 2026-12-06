# How the repo's research files map onto our work

I went through every section of `Astronomy Theory.txt` (9 sections, ~100 titles) and `Machine Learning resources.txt` (6 pillars, ~150 titles). This note records what each section means for our decisions: what we use, what we deliberately skip, and why. Papers I actually read are listed with links in kb/00 and kb/01.

## Astronomy Theory.txt

| Section | Use in the project | Status |
|---|---|---|
| 1. Stellar astrophysics (HR diagram, rotation, magnetism, pulsation) | Basis for **CMD stratification** in `score2.py`. "Anomalous" must mean anomalous *for its CMD position*. Pulsation theory explains why LPVs, Cepheids and RR Lyrae dominate the raw outliers. | used |
| 2. Stellar death, compact remnants, BH mass function | Dark-companion hunting is **dropped as a track** because it is the most crowded field: DPAC published 23 dormant BHs in DR4, plus `bh_two_body_orbit`. RV-scatter and astrometric-noise features still enter A+ as generic modalities. | deliberately not a track |
| 3. Binary interaction (El-Badry 2024 review, common envelope, mass transfer, Roche overflow) | Explains the main false-positive families: ellipsoidal variables, VIMs, blends. Binary physics links photometric, astrometric and RV anomalies, which is why A+ joins those modalities. | used |
| 4. Circumstellar material, disks, occultations, stellar winds | Core physics of **Track B**: disk eclipses (eps Aur, VVV-WIT-08, Gaia17bpp), collision debris (ASASSN-21qj, Gaia-GIC-1), and grey vs chromatic extinction used as the `chroma` diagnostic. | used |
| 5. Variable stars and pulsation (LPV review 2026, asteroseismology, starspots, flares) | Baseline "normal" variability. Long-period variables have only 40 Gaia+LPV arXiv abstracts despite ~12M Gaia LPVs, which flags them as an under-studied population. | used (competition map) |
| 6. Gravitational lensing and dark objects | DPAC has a DR4 microlensing paper with lens masses, and a community paper "Microlensing black holes from Gaia DR4" appeared on day 1. Crowded and fast-moving, so **skip**. | deliberately skipped |
| 7. Galactic astronomy (streams, clusters, halo, hypervelocity) | Streams and clusters are very crowded (786 open-cluster abstracts; a new stream "Beas" in DR4 on day 1). Hypervelocity stars (86) are moderate, but the search space is small and quickly mined. **Skip.** | deliberately skipped |
| 8. Rare and transient phenomena (TDEs, LRNe, changing-look AGN, peculiar SNe) | Mostly extragalactic or outside Gaia's cadence. Luminous red novae and stellar mergers can appear as one-off brightenings and reddening in DR4, so they are **covered implicitly** by A+ novelty and the B colour diagnostic. | implicit |
| 9. Exotic theory (boson stars, gravastars, dark stars, PBHs) | Read for perspective. None has a credible Gaia-DR4 signature we can test in two weeks, so it fails Principle 2 ("exceptionally interesting theoretical possibility"). | deliberately skipped |

## Machine Learning resources.txt

| Pillar | Use in the project |
|---|---|
| 1. Quant-finance rigour (López de Prado, Bailey, Harvey, White, BH-FDR, Gelman) | Implemented: `docs/trial_log.md` (every configuration, including failures); pre-registered tests before each run; the recovery test exposed a filter error; v3 tuning-on-test is flagged explicitly; a holdout pixel set is required next. The false-strategy-theorem logic is why we rank and re-measure rather than claim significance. |
| 2. Gaia research (variability ML, NSS, BH1-3, Gaia17bpp, scanning law) | Implemented: the Huijse+2025/2026 latent space, the scanning-law filter from Holl+2023 as calibrated by Huijse+2026, and the spin-harmonic artefact window. NSS and BH work is read, and dropped as too crowded. |
| 3. Anomaly detection (Systematic Serendipity, Astronomaly, SNAD, URF, Baron & Poznanski) | Implemented: kNN plus IsoForest ensemble, population-stratified scoring, and ground-truth recovery. Not yet built: the active-learning feedback loop (Astronomaly, PineForest). That is next once we have labelled reviews. |
| 3b. Time series (Matrix Profile, Bayesian Blocks, Lomb-Scargle, GPs) | To use on the epoch light curves of top candidates when DataLink works: Bayesian Blocks to find dimming-event boundaries, LS for periodicity checks. |
| 4. Discovery case studies (Boyajian, VVV-WIT-08, Gaia17bpp, Hanny's Voorwerp, ORCs, 'Oumuamua) | Lesson: discoveries come from an automated flag, then human review, then independent archival data. Our pipeline mirrors this (flag, then `review.py`, then `verify.py`). Several were found by citizen scientists, so a human-readable candidate report is part of the method. |
| 5. Algorithms (IsoForest, LOF, OCSVM, UMAP, HDBSCAN, SOM) | IsoForest and kNN in use. HDBSCAN is planned to group top anomalies into "families" (Martínez-Galarza+2021). SOM is how DPAC built OA, and we use its distances as a feature instead of re-training. |
| 6. Surveys and infrastructure (TESS, ZTF, ASAS-SN, WISE, SIMBAD, VizieR, MAST, astroquery) | In use: SIMBAD (Harvard mirror), VSX API, IRSA TAP (AllWISE/NEOWISE), ASAS-SN Sky Patrol, and ZTF (slow). Not yet used: TESS via MAST, a good fast-cadence check for bright candidates. |
