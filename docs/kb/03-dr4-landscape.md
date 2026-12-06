# Gaia DR4 publication landscape (as of 2026-12-06)

The purpose of this note is to show what the DR4 papers have already covered, so that we spend our time where attention is low.

## Method and limits

- **Paper list.** I queried the arXiv API (export.arxiv.org) with 28 searches: phrase searches for "Gaia DR4", "Gaia Data Release 4", "fourth Gaia data release" and "Focused Product Release"; title searches; and author searches on DPAC leads (Holl, Eyer, Rimoldini, Hodgkin, Bailer-Jones, Riello, Lindegren, Fouesneau, Mowlavi, Panuzzo and others). The raw records are in `scratch/dr4_arxiv.json` (264 records). Scripts: `scratch/dr4_landscape_fetch.py`, `scratch/dr4_fetch2.py`, `scratch/dr4_tag.py`. I also fetched the arXiv search page suggested in the brief, and it returned the same population.
- **Saturation.** The later searches added almost nothing. For example, `ti:"Data Release 4"` over Nov-Dec 2026 returned 52 papers, all already in the list, and the Holl author search returned 30, none new. I am therefore fairly confident that the list of DR4 papers **on arXiv** is complete up to 2026-12-03.
- **Full texts.** I downloaded and machine-searched the full text (arXiv HTML) of 68 papers: 51 DPAC papers plus 17 external ones. The texts are in `scratch/dr4_fulltext/`. Sentences matching "community / beyond the scope / left for / future work / encourage / DR5 / we did not" are in `scratch/dr4_leftover.txt`. Product mention counts are in `scratch/dr4_product_grep.txt`.
- **Gaps.**
  - The GSP-Spec paper (2612.03724) had no HTML version (404), so I saw only its abstract.
  - The HTML conversion drops numbers set as maths, so some counts below come from tables or abstracts. Those marked "(unverified)" I could not confirm in text I actually saw.
- **arXiv IDs differ from the brief.** The DPAC DR4 Special Issue papers are at **arXiv:2612.02659-2612.06191**, posted 2026-12-01..03, not at 2612.02xxx-04xxx. arXiv IDs now have 5 digits after the dot (e.g. 2611.41873).
- **How many papers exist.**
  - I found **51 DPAC/Gaia Collaboration DR4 papers on arXiv**, plus 2 earlier ones (2602.20906 on the PSF and 2607.00264 on FLAME).
  - The reference list of the overview paper (2612.06191) cites **about 21 more Special Issue papers that I could not find on arXiv**. They are listed in section 1.3.
  - So there are about 74 or more Special Issue papers in total. The brief's figure of "90+" is plausible, but I could only verify about 74.

---

## 1. Paper inventory

Abbreviations:
- EA: epoch astrometry
- EP: epoch photometry
- NSS: non-single-star tables
- eRVS: epoch RVS spectra and epoch RVs
- eXP: epoch XP spectra
- AP: astrophysical-parameter tables
- SEA: SEAPipe / `gaia_source_environment`
- CF: crowded-field tables

### 1.1 DPAC / Gaia Collaboration DR4 papers (all seen on arXiv)

| arXiv | Short title | Topic | DR4 products used |
|---|---|---|---|
| 2612.06191 | Content and Properties (Brown+) | Release overview | all |
| 2612.02792 | Catalogue validation (Fabricius+) | Validation, caveats | all; SEA, eRVS, SSO, DIB |
| 2612.02808 | The Gaia ESA archive (de Bruijne+) | Archive and DataLink | access to EA, EP, images |
| 2612.03167 | The astrometric solution (Hernández+) | AGIS | EA, epoch images, onboard detections, BAM |
| 2612.03612 | AVU/BAM in 66 months (Riva+) | Basic-angle monitor | `bam_observation` |
| 2612.03779 | Source environment analysis (Harrison+) | SEAPipe | SEA |
| 2612.03891 | Diffuse light imaging (Harrison+) | Residual images around bright stars | residual images |
| 2612.03488 | Crowded-field image analysis (Mints+) | SIF crowded fields | CF tables and images |
| 2612.05093 | RVS data products (Sartoretti+) | RVS pipeline | `all_source_rvs`, eRVS |
| 2612.04042 | Epoch RVS spectra and RVs (Blomme+) | Epoch RVS | eRVS |
| 2612.06128 | Deblending the RVS spectra (Seabroke+) | RVS deblending | eRVS |
| 2612.02866 | Statistical parameters for RV, vbroad and GRVS time series (Lobel+) | RVS time-series statistics | `vari_rad_vel_statistics` / `all_source_rvs` |
| 2612.03817 | External calibration of BP/RP (Montegriffo+) | XP calibration | mean XP |
| 2612.05304 | Synthetic photometry, GSPC (Bellazzini+) | XPSP | mean XP |
| 2612.04802 | The astrophysical parameters (Creevey+) | Apsis overview | all AP, OA/UCA SOMs, `ap_xp_epoch`, `ap_rvs_epoch` |
| 2612.04247 | Validation of APs (Heiter+) | AP validation | AP, DIB, OA, `ap_xp_epoch` (a few UCD examples) |
| 2612.03724 | GSP-Spec (Palicio+) | RVS abundances | `ap_rvs`, `ap_chem` (abstract only) |
| 2612.06096 | Emission-line stars, RVS and Apsis (Frémat+) | ELS | `ap_emission`, eRVS, mean XP |
| 2612.05842 | General variability detection (Gavras+) | GVD | `vari_summary`, `vari_gvd_classifier_feature`, `spurious_signal` |
| 2612.02893 | Supervised classification (Chornay+) | 36 classes | `vari_classifier_result`, EP |
| 2612.03624 | Neural network view of 100M variables (Huijse+) | VaDE latent space | `vari_unsupervised`, EP, mean XP/RVS, `spurious_signal` |
| 2612.05281 | MACCHININOS (Monti+) | ML classification of RR Lyrae | `vari_rrlyrae` |
| 2612.03525 | RR Lyrae SOS (Clementini+) | RRL | `vari_rrlyrae`, EP, eRVS |
| 2612.03559 | Cepheid SOS (Ripepi+) | Cepheids | `vari_cepheid` |
| 2612.03531 | Classical pulsators PVP (Clementini+) | Milky Way structure | `vari_cepheid`, `vari_rrlyrae` |
| 2612.06074 | Third LPV catalogue (Mowlavi+) | LPVs | `vari_long_period_variable`, EP, eXP/RP |
| 2612.03491 | YSO variability (Audard+) | YSOs | `vari_yso` |
| 2612.03994 | Pre-main-sequence oscillators (Leccia+) | PMS pulsators | `vari_pms_oscillator`, eRVS/eXP |
| 2612.03528 | Symbiotic star candidates (Merc+) | Symbiotics (468) | EP, classifier |
| 2612.02744 | Galactic census of magnetic activity (Distefano+) | Rotation, cycles, **flares** | `vari_rotation_modulation`, `vari_flaring_star` |
| 2612.03385 | Transiting planet candidates (Binnenfeld+) | Transits | `vari_planetary_transit`, EP |
| 2612.02681 | Second variable-AGN catalogue (Carnerero+) | AGN | `vari_agn` |
| 2612.02659 | Time delays in lensed quasars (Raiteri+) | Lensed QSOs | EP |
| 2612.05683 | Sources around quasars, lensing (Galluccio+) | GravLens | `grav_lens_*`, eXP |
| 2612.06165 | Global patterns in quasar proper motions (Klioner+) | CRF4, glide | `gaia_crf4` |
| 2612.04044 | Microlensing with lens masses (Wyrzykowski+) | Microlensing | `vari_microlensing`, EA, EP |
| 2612.04279 | Dormant black holes in binaries (Mazeh+) | BHs | `bh_two_body_orbit`, NSS |
| 2612.04623 | Astrometric binary processing (Arenou+) | NSS astrometric | NSS (incl. **`nss_vim_fl`**) |
| 2612.05719 | Astrometric processing of resolved pairs (Dsilva+) | Resolved pairs | `nss_resolved_pair`, `optical_pair`, `nss_multiplicity` |
| 2612.02782 | Line integral analysis of RVS for astrometric binaries (Bashi+) | LIA | `rvs_two_body_orbit`, eRVS |
| 2612.02820 | Astrometric orbits for exoplanets (Sahlmann+) | Exoplanets | EA, NSS |
| 2612.06171 | Brown-dwarf desert and architectures (Ségransan+) | Substellar companions | NSS |
| 2612.03650 | Mass-luminosity relation (Babusiaux+) | Masses | `resolved_pair_orbit`, NSS |
| 2612.04293 | Multiplicity of massive and intermediate-mass stars (Mahy+) | OB binaries | NSS, eRVS |
| 2612.03619 | Dynamics of the nearest stars (Kervella+) | <10 pc | `nearest_stars_dynamics`, EA |
| 2612.03434 | Bottom of the main sequence (Sarro+) | GBMS | `gbms*`, SEA |
| 2612.03738 | Star clusters (Castro-Ginard+) | OCs/GCs | astrometry, variability |
| 2612.04025 | Magellanic Clouds to M31/M33 (Jiménez-Arranz+) | Local Group | `lmc_smc_members`, CF |
| 2612.05482 | SSO photometry (Cellino+) | Asteroid shapes and spins | `sso_*` |
| 2612.04628 | Small bodies from epoch astrometry (Tanga+) | SSO orbits | `sso_observation` |
| 2612.04578 | Asteroid families (Spoto+) | SSO families | `asteroid_family_proper_elements` |
| 2602.20906 | PSF drift-scan effects (Rowell+) | Calibration | none (internal) |
| 2607.00264 | FLAME masses and ages (Creevey+) | Masses and ages | `ap_xp`/`ap_rvs` FLAME |

### 1.2 DPAC-member papers outside the Special Issue

| arXiv | Title | Products |
|---|---|---|
| 2612.06217 | Microlensing BHs from DR4 (Kaczmarek, Wyrzykowski+) | EA, EP, SEA; suggests **`epoch_image`** analysis as future work |
| 2612.04329 | New SPB stars from DR4 + TESS (De Smedt, Aerts+) | variability classes, EP |
| 2611.24561 | Science-alert microlensing events verifiable in DR4 (Wicker+) | `science_alerts` (pre-release) |
| 2605.23388 | Performance of extragalactic classifications in DR4 (Jamal+) | DSC/`ap_class` |

### 1.3 Special Issue papers cited by 2612.06191 but not found on arXiv (unverified)

None of these appeared in any arXiv search I ran:
- Tentative parallax-bias recipe
- Brightest stars from non-nominal observations
- BP/RP spectra calibration and catalogue
- BP/RP preprocessing
- Photometric calibrations and catalogue
- Gaia-CRF4
- DPAC processing and operations
- RV outlier filtering with ML
- SB2 RVs and orbits
- **Compact companions through ellipsoidal modulation (Pawlak+, 6,224 candidates)**
- Single-lined SBs and multiple systems
- SSO astrometric quality, orbits and dynamical model
- Properties and validation of the RVs
- Continuous gravitational waves in astrometric residuals
- Summary of the variability processing
- Galaxy and QSO-host surface-brightness profiles
- **Second EB catalogue (two papers)**
- Validation of line broadening
- Monitoring the basic angle
- A Gaia view of massive and intermediate-mass stars
- Exoplanet orbits with RV constraints

The list is in `scratch/dr4_si_refs.txt`. In that file, "2310.06051" is a false match: it is the FPR LPV RV time-series paper.

### 1.4 External (community) papers using DR4 data (posted 2026-12-01..03)

| arXiv | Title | Group | Products | Topic |
|---|---|---|---|---|
| 2612.06296 | DR4 reveals coplanarity of giant-planet pairs (Lammers, Winn) | Princeton | EA + RV | exoplanets |
| 2612.06266 | CLS-Gaia II, mutual inclinations (Handley, Howard) | Caltech | EA + RV | exoplanets |
| 2612.05617 | Magnetic WD merger orbiting nearest BH, Gaia BH27 (El-Badry) | Caltech | EA | BHs |
| 2612.04725 | Massive BH in AS 386 (Wen, Liao) | SHAO | EA + RV | BHs |
| 2612.04724 | LB-1 revisited with EA (Wen+) | SHAO | EA | BHs |
| 2612.04307 | Cluster-dynamical origin of DR4 BHs (Marín Pina, Mapelli) | Heidelberg | `bh_two_body_orbit` | BHs |
| 2612.02630 | Dark-companion mass limits from partial orbits (Çetin) | indep. | EA (method) | BHs |
| 2612.06135 | Beas stellar stream (Shipp+) | DELVE | PM + DELVE | streams |
| 2612.06229 | Vertex deviation of young giants (Funakoshi, Kawata) | UCL | astrometry + RV | Galactic dynamics |
| 2612.06011 | C-MetaLL XI, Cepheid PW relations (Ripepi+) | INAF | parallaxes | distance scale |
| 2612.04810 | Radio-optical frame tie stability (Wu+) | SHAO | EA of 3,112 QSOs | reference frame |
| 2612.04723 | DR3/DR4 frame at bright/faint mags (Xu+) | SHAO | astrometry | reference frame |
| 2612.03621 | SGWB with DR4 quasar PMs (Akhmetov+) | INAF | QSO PMs | GWs |
| 2612.04516 | Bar kinematic diagnostic (Pandey+) | | simulations, DR4 forecast | Galactic bar |
| 2612.01029 | Hierarchical calibration, metallicity and binarity (An) | | XP (DR3) | method |

### 1.5 Pre-release forecasts and tooling (Jun-Nov 2026; selected)

**Exoplanets and substellar companions (about 15 papers).**
- Forecasts and case studies: 2611.41873 (Gaia-4 resoeccentric degeneracy, used DR4 *prerelease* EA), 2611.40217 (CLS-Gaia I), 2611.40732, 2611.15537 (Gaia-4b EA), 2611.14714 (Gaia-3b), 2611.31057, 2611.31419, 2611.22454 (mutual inclinations), 2611.12841 (G23H), 2610.02783.
- Simulated benchmarks: 2611.06915 (simulated EA "epochalypse" benchmark, 5M stars).
- Orbit-fitting tools: 2611.31357 (orbitize! v4), 2611.35085 (harv), 2611.34753 (periapsis), 2611.13770 (ExoPlanetLab).

**Compact objects (about 10 papers):** 2611.36976 (WD+NS/BH astrometric mass function), 2611.23372 (dormant NS predictions), 2610.18601 (dynamical BHs), 2610.07152, 2610.00454 (Gaia NSs), 2609.35999, 2608.24998, 2607.22814, 2606.18419.

**Microlensing:** 2611.40017, 2611.24561, 2609.10705, 2609.28420.

**Systematics and epoch-data methods:**
- 2611.08282 (scan-induced systematics; applies the method to DR4 prerelease EA)
- 2611.14690 and 2608.30641 (VIM modelling and red-giant photocentre wobble)
- **2611.21510 (Shahaf, Hogg, El-Badry: scene reconstruction from DR4 1D window profiles at 0.1")**

**Galactic and GW:** 2611.25039, 2611.23411, 2608.24556 (wide-binary gravity protocol for DR4), 2612.00258 (GW forecast).

**FPR papers** (the Gaia Focused Product Release of Oct 2023): 2310.06051 (LPV RV time series), 2310.06175 (DIBs), 2310.06295 (lensed QSO environments), 2310.06551 (omega Cen SIF), 2310.14699 (asteroid orbits). Community FPR follow-ups: 2504.03303, 2502.17755, 2502.11667, 2401.09531, 2411.09750, 2503.13375, 2605.22702.

---

## 2. Coverage matrix: DR4 product -> attention -> what was done -> what is left

"Papers" counts full texts (of the 68 I downloaded) that mention the product at least 3 times outside the reference list, plus dedicated papers I know of from section 1. It measures attention, not quality.

| DR4 product | Papers | Science done | Explicitly left to the community (quote/paraphrase, source) |
|---|---|---|---|
| Epoch astrometry (EA) | 23 | AGIS; exoplanet orbits; BHs; nearest stars; microlensing; SSOs; QSO frame tie; LB-1, AS 386, BH27 | "lays the foundation for subsequent astrometric orbit exploration by the scientific community"; "the scientific community will be able to search for exoplanets in a parameter space not covered by this pipeline" (2612.02820). **Astrometric orbits with P < 10 d "were not explored"** (2612.04623). **Crowded with external groups.** |
| NSS orbits (`nss_two_body_orbit`, accel/jerk) | 6-10 | 3.6M orbits, 3.3M accel/jerk, BHs, brown-dwarf desert, M-L relation, OB multiplicity | The BH paper "did not consider astrometric accelerations, spectroscopic trends, multiple orbits, or resolved pairs" (2612.04279). The 0.5M "bonus" poorly constrained solutions are of low reliability (2612.04623). **Crowded.** |
| `nss_vim_fl` + VIMO/VIMA (variability-induced movers) | 2 (DPAC only) | ~4,100 solutions: VIMF 2,841, VIML 934, VIMO 200, VIMA 127 (2612.04623, Table) | No science paper. Only the pipeline paper uses them. |
| `nss_resolved_pair` / `nss_multiplicity` | 5 | 23M resolved pairs, triples, M-L relation | Chromaticity correction "left for the next processing cycle" (2612.05719). |
| `optical_pair` (~10M chance pairs) | 1 | Byproduct of the resolved-pair pipeline | Nothing done with it. |
| Epoch photometry (G/BP/RP) | 12 | All vari_* papers | Transit paper: "per-CCD photometry ... may help identify short dimming events"; "statistics sensitive to recurring dimming without corresponding brightening ... could support community searches in DR4" (2612.03385 §6.4). |
| `vari_unsupervised` (18-d latent space, 101.8M) | 2 | Organising variables, recovering gamma Dor stars | "enabling the community to explore the latent space for astrophysical discovery, including the identification of sources that fit no supervised class" (2612.03624). **No outlier search done.** |
| `vari_gvd_classifier_feature`, `vari_summary` | 2-3 | GVD | "expected to be useful for new, standalone classification efforts by the community"; 34M VARIABLE sources with no best class "could be spurious ... treated with caution" (2612.05842). |
| `vari_short_timescale` | **0** | none found on arXiv | Size not verified. |
| `vari_flaring_star` | 1 | Flares inside the activity census | "We did not attempt a quantitative comparison of the flare amplitudes measured by Gaia and by TESS or K2" (2612.02744). |
| `vari_compact_companion` (6,224) | 0 on arXiv (Pawlak+ not posted) | Ellipsoidal BH/NS candidates | Unknown. Competitors exist from the FPR era (Rowan+ 2401.09531). |
| `vari_planetary_transit` | 1 | New transit candidates | "We encourage the community to independently examine these sources" (2612.03385). |
| `vari_yso`, `vari_pms_oscillator`, symbiotics | 3 | Catalogues | Symbiotics: "scientific exploitation ... is left to the community"; 83 non-symbiotic classifier picks "may nevertheless be of interest ... unusual properties" (2612.03528). YSO: epoch XP around H-alpha planned **for DR5**, so it is not in DR4 (2612.03491). |
| LPV, Cepheid, RRL, AGN | 6+ | Large catalogues | LPV: confirmation "left to the scientific community at large" (2612.06074). RRL binarity "largely unexplored" (2612.03525). |
| `vari_rad_vel_statistics` / `all_source_rvs` time-series stats | 1 (Lobel) | 47 statistics for 40.0M stars with GRVS < 14; **8.6M candidate RV variables (p < 0.05), of which only 1.4M are in NSS tables** | "Future works should extend the outlier transit detection ... and exploit the longer baseline" (2612.02866). **No population study of the ~7M RV-variable, non-NSS stars.** |
| Epoch RVS spectra and epoch RVs | 11 (mostly DPAC pipeline) | ELS, LIA, deblending | "We urge the astronomical community to explore this rich dataset"; the pipeline "explored only a limited number of possibilities" for combining spectra (2612.04042). |
| Epoch XP spectra | 7 (incidental) | Lensed-QSO confirmation, LPV C/O, UCD epoch APs | No population-level use. |
| `ap_xp_epoch` (8,796 UCDs, Teff + H-alpha EW) | 2 (DPAC) | A few examples (Heiter+) | Our Track D. |
| `ap_rvs_epoch` (>8,000 Cep/RRL) | 1 | Epoch Teff/logg/[Fe/H] | Not exploited. |
| OA outlier SOM (`ap_class` neuron_oa_*, `oa_neuron_*`, 139M sources) | 2 (overview mentions) | SOM published, plus the GUASOM tool | Per-source `neuron_oa_dist`, `neuron_oa_dist_percentile_rank` and `classlabel_oa` exist (2612.04802 §4.2). **No paper ranks or inspects OA outliers.** |
| `gaia_source_environment` (SEAPipe) | 9 | 19M new sources; 110M multiple-point-source scenes; **6.6M "Extended" primaries + 0.7M extended + companions** | "Users are thus encouraged to determine their own astrometric uncertainty estimates for SEAPipe secondaries" (2612.03779). GBMS: "We encourage the catalogue users to explore possibilities to recover main sequence sources with SEAPipe astrometry" (2612.03434). |
| Residual images / diffuse light (DataLink; ~7M bright stars per kb/00) | 2 dedicated | 373 visually inspected diffuse-light candidates; a binary classifier with no catalogue | "Our significance restrictions mean that our list of candidates is not exhaustive"; a binary-candidate catalogue "lie[s] beyond the scope of this paper" (2612.03891). |
| Crowded-field tables + epoch photometry (~20M sources in 9 fields) | 2-3 | CF astrometry; Magellanic Cloud kinematics | No variability study of CF epoch photometry. |
| Epoch images (SM/AF windows) | 2 + 1 external | AGIS; scene reconstruction method (2611.21510) | Microlensing: "image-level processing of Gaia DR4 epoch_image data" named as future work (2612.06217). **Hogg/El-Badry group is racing here.** |
| `science_alerts`, `alerts_mixedin_sourceids` | 1 (pre-DR4 microlensing) | none at population level | Not used with DR4 epoch data by anyone I found. |
| `onboard_detection_af_xp`, `onboard_detection_rvs` | 2 (overview, AGIS) | Example around NGC 6543 (detections trace nebula features) | Not exploited. |
| `spurious_signal` | 2-4 as tool | Filters (Huijse; NSS) | Tool only. |
| `bam_observation` | 1 dedicated | Basic-angle variations | Engineering data. |
| SSO tables, binary asteroids | 4 DPAC | Orbits, families, shapes | "left to the community to produce other solutions"; non-gravitational accelerations need "further investigation" (2612.04628). |
| QSO/CRF4/galaxy morphology | 8 | PM patterns, GW limits, AGN variability | Moderately crowded (GW: 4 papers). |
| `interstellar_medium_*` (DIB) | 3 | DIB maps | Low attention, but outside our discovery focus. |

---

## 3. Least-exploited products with discovery potential (laptop-feasible)

These are ranked roughly by (low attention) × (chance of a real new object) × (feasibility on our laptop). Access notes:
- **TAP** means ADQL on `gaiadr4.*` with server-side filtering. Remember the silent row caps of 2,000 and 50,000 rows (see `progress.md`).
- **DataLink** means per-source downloads: 50 sources per call anonymously, 5,000 when registered.

### 3.1 RV-variable bright stars with no NSS solution (`vari_rad_vel_statistics` / `all_source_rvs`)
- **Why under-used:** There is only one descriptive DPAC paper (2612.02866). It reports 8.6M stars with rv_chisq_pvalue < 0.05, of which only 1.4M are in NSS tables, and nobody has studied the remainder.
- **Size:** 40.0M stars (GRVS < 14). The candidates are about 7M before quality cuts.
- **Access:** TAP, all columns server-side. Epoch RVs come from DataLink only for a shortlist.
- **Caveats:**
  - For GRVS ≳ 12.5-13, template mismatch and incomplete outlier rejection inflate amplitudes and drive p to the numerical floor (2612.02866).
  - M stars produce spurious multimodal RVs.
  - The `has_epoch_rv` flag is wrong, so require `external_apparent_grvs < 14` ([known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues)).
  - `rvs_two_body_orbit` has 111k unreliable LIA rows (known issues).
- **Competition:** Short-period SBs with dark companions are a BH/NS hunting ground (El-Badry, Shahaf, Mazeh), so frame the search as "unexplained RV variability", not BH hunting.
- **Search idea:** select GRVS < 12, `rv_nb_stat_transits_robust` ≥ 15, `rv_amplitude_robust` > 30 km/s, no NSS entry, photometrically quiet (`vari_summary` absent or low amplitude). Then rank by `rv_amplitude_robust`/`rv_mean_of_errors_robust` and look for correlated vbroad/GRVS behaviour (SB2 blends, pulsators, hidden companions).

### 3.2 Apsis OA outliers (`ap_class`.neuron_oa_*, `oa_neuron_information`)
- **Why under-used:** 139M XP "outliers" are mapped onto a SOM with per-source distance percentiles. DPAC published neuron templates, and nobody has ranked individual sources. The earlier kb/00 note that OA gives "no per-source ranked list" is partly wrong: `neuron_oa_dist_percentile_rank` exists per source.
- **Size:** 139M sources; neurons number in the thousands (unverified exact count).
- **Access:** TAP, filtered server-side. Prototype spectra are in `oa_neuron_xp_spectra`.
- **Caveats:**
  - Blends and crowding; M-star XP normalisation problems (2612.04802).
  - The Magellanic Clouds and scanning-law artefacts dominate DSC outliers.
  - 71,213 sources have wrong gaia_source APs (known issues).
  - 77,437 sources are missing from ESP-ELS (known issues; an extra file is provided).
- **Search idea:** take sources in neurons labelled 'unknown' or with poor `quality_category` and `neuron_oa_dist_percentile_rank` > 0.99, require parallax_over_error > 5, RUWE < 1.4, G < 17 and no SEAPipe multiple flag. Then HDBSCAN the mean XP coefficients to find families of odd spectra with no SIMBAD type.

### 3.3 Variability-induced movers (`nss_vim_fl`, VIMO in `nss_two_body_orbit`, VIMA in `nss_acceleration_astro`)
- **Why under-used:** About 4,100 solutions, and only the pipeline paper (2612.04623) uses them. A VIM says which component of an unresolved pair varies and where it sits. For us, that could identify the *dimming* star in a blended pair.
- **Size:** about 4.1k rows, which is tiny.
- **Access:** TAP.
- **Caveats:**
  - Spurious VIMs at faint magnitudes and large separations, which is why DPAC applied a magnitude cut (2612.04623).
  - `ref_flux_g` is always null in `nss_two_body_orbit` (known issues).
  - The `non_single_star` flag misses some solution types (known issues).
- **Search idea:** join `nss_vim_fl` to `vari_classifier_result` and our dimming scores, and keep VIMs whose variable component shows dips or long fades. Those are candidate disk-eclipse companions, or wrongly attributed variables in published catalogues.

### 3.4 SEAPipe "extended primary" sources (`gaia_source_environment`, env flag 2/3)
- **Why under-used:** 7.3M point-like Gaia sources were classified as *extended* by SEAPipe, which is new in DR4. Only DPAC (and the GBMS paper) touch it.
- **Size:** 6.6M extended primaries and 0.7M extended with companions. There are also 19M SEAPipe-only new sources.
- **Access:** TAP with filters, then cross-match WISE via IRSA TAP.
- **Caveats** (all from the known issues page):
  - 942 spurious SEAPipe sources.
  - 21,584 sources with zero pm or parallax.
  - The `matched` flag is wrong for 7.97M sources (use `all_source_match`).
  - Secondary astrometric errors are underestimated.
  - Galaxy hosts bias QSO parallaxes (also flagged by `sea_env_flag`).
- **Search idea:** take extended-flagged stars with parallax_over_error > 10, classified as stars by DSC/UCA (not galaxies), with AllWISE W1-W4 excess. These are candidate compact nebulae, disks or outflows around nearby stars. Then check the residual image for the brightest.

### 3.5 Residual images / diffuse light around bright stars (DataLink `ResidualImage`)
- **Why under-used:** DPAC inspected a conservative subset and published 373 candidates. They state the list "is not exhaustive". They also showed that residual-image statistics find nearly resolved binaries, but released no catalogue (2612.03891).
- **Size:** about 7M bright stars (per kb/00; number not re-verified in the HTML).
- **Access:** DataLink per source. This is only feasible for a targeted list of a few thousand stars.
- **Caveats:**
  - 51 residual images are empty (known issues).
  - Very red sources have systematic residuals.
  - Moving neighbours and PSF deficiencies create fake structure (2612.06191 §6).
  - Errors may be underestimated.
- **Search idea:** for AllWISE IR-excess stars within 300 pc that are *not* among the 373, download residual images and compute DPAC's bar fill-fraction statistic. Visually inspect the top 1%.

### 3.6 Per-CCD and short-timescale photometry for dimming events (`vari_short_timescale`, per-CCD epoch photometry)
- **Why under-used:** I found no arXiv paper on `vari_short_timescale`. The DPAC transit paper explicitly suggests per-CCD photometry and "recurring dimming without corresponding brightening" statistics as community work (2612.03385 §6.4). This fits our long-dimming track directly.
- **Size:** `vari_short_timescale` row count not verified. Per-CCD data come only through DataLink.
- **Access:** TAP for the table, then DataLink for shortlisted light curves.
- **Caveats:**
  - Epoch photometry errors need renormalisation (known issues).
  - 16-30% of periodic signals are scan-law artefacts (known issues; use the `spurious_signal` filter from kb/00).
  - CF epoch photometry flags are wrong (known issues).
- **Search idea:** in `vari_short_timescale` ∪ GVD VARIABLE sources, compute a dip-asymmetry statistic (skewness of the G light curve toward faint values, number of ≥3σ faint excursions versus bright ones) after the spurious_signal filter. Rank non-periodic dippers outside known YSO regions.

### 3.7 Science alerts inside the DR4 window (`science_alerts`, `alerts_mixedin_sourceids`)
- **Why under-used:** No paper revisits the alert population with the now-public DR4 epoch photometry, XP and astrometry. The only paper is the microlensing subset (2611.24561). Gaia17bpp-like discoveries came from alerts.
- **Size:** all alerts from 2014-07-25 to 2020-01-20, on the order of 10^4 (unverified).
- **Access:** TAP, plus DataLink for the epoch data of alert sources.
- **Caveats:**
  - Some alerts mix transits from several sources (`alerts_mixedin_sourceids`).
  - Many alerts are already classified on TNS or in the literature.
- **Search idea:** keep alerts whose published class is unknown or "candidate", require DR4 G-band *fading* rather than brightening, and use DR4 epoch XP to test colour-neutral (grey) versus reddened dimming.

### 3.8 Epoch RVS / epoch XP for line-emission variability beyond UCDs
- **Why under-used:** DPAC built epoch APs only for 8,796 UCDs and about 8,000 Cep/RRL. The YSO paper *defers* epoch-XP H-alpha work to DR5 (2612.03491). The epoch RVS paper urges the community to explore it (2612.04042).
- **Size:** eRVS covers about 40M stars (GRVS < 14). eXP exists for most sources.
- **Access:** DataLink, targeted.
- **Caveats:**
  - Epoch XP is only partially calibrated and has no XP model calibration per epoch (2612.06191 §7).
  - ap_xp_epoch timestamps are OBMT, not TCB, and its EWs are zero (fix file provided; known issues).
- **Search idea:** extend our Track D method to the `ap_emission` ELS candidates (T Tauri, Be, symbiotic; a few thousand at G < 17). Measure epoch-to-epoch RP flux in the H-alpha pixels relative to the continuum and look for one-off outbursts.

### 3.9 Crowded-field epoch photometry (`crowded_field_source`, `crowded_field_epoch_photometry`)
- **Why under-used:** About 20M sources in 9 dense regions (bulge windows, globular clusters such as omega Cen, the Magellanic Clouds). Nobody has published a variability search on them.
- **Access:** TAP for sources, DataLink for epoch photometry.
- **Caveats:**
  - `has_epoch_photometry` is always false, but the data exist (known issues).
  - 87,970 CF/SEAPipe duplicate pairs are in gaia_source (known issues).
  - Blending is severe. HST, OGLE and VVV already cover many of these fields, so novelty checks are essential.
- **Search idea:** in globular-cluster CF fields, rank sources by robust variability amplitude/error and cross-match against the Clement catalogue and OGLE to find uncatalogued variables in the cores.

### 3.10 On-board detection logs (`onboard_detection_af_xp`, `onboard_detection_rvs`)
- **Why under-used:** These tables hold every on-board detection, including data that were lost or deleted. They were used only for illustration (2612.06191, NGC 6543) and in AGIS. They are the only record of detections that never became catalogue sources.
- **Size:** very large (unverified). Use cone searches only.
- **Caveats:**
  - Spurious detections on PSF spikes of bright stars.
  - SSOs (cross-match `onboard_sso_af_detection`).
  - High-proper-motion stars.
- **Search idea:** in small cones around nearby stars, nebulae and galaxies, find clusters of on-board detections that match no `gaia_source` or SSO entry and repeat at a fixed position. These are candidate transients or faint variables that the catalogue dropped.

**Already ours, and still open:**
- The `vari_unsupervised` latent-space novelty search. DPAC explicitly left it to the community (2612.03624), and I found no competitor paper.
- Track D, `ap_xp_epoch` H-alpha.

---

## 4. Where outside groups are already racing (avoid)

| Area | Evidence (arXiv) | Verdict |
|---|---|---|
| Dormant BHs / NS in binaries | DPAC 2612.04279 plus 5 community papers in 48 h (2612.05617, .04725, .04724, .04307, .02630), ~10 forecasts (2611.36976, 2611.23372, 2610.18601, 2610.00454, 2609.35999 …). El-Badry, Mazeh/Shahaf, SHAO (Liao), Mapelli groups. | **Avoid** |
| Exoplanets / substellar from EA | DPAC 2612.02820, .06171, .03385; Lammers/Winn 2612.06296; CLS 2612.06266; ~15 forecasts; four orbit-fitting codes ready on day 1 (orbitize!, harv, periapsis, ExoPlanetLab). | **Avoid** |
| Microlensing | DPAC 2612.04044; Kaczmarek 2612.06217 (an isolated BH); Wicker 2611.24561. Warsaw group owns it. | **Avoid** |
| Streams, clusters, Galactic dynamics | DPAC 2612.03738, .04025; Beas 2612.06135; spiral/bar 2612.06229, .04516; many DR3-based papers continuing. | **Avoid** |
| Binaries / NSS statistics | 6+ DPAC papers, multiplicity, mass-luminosity, LIA; APOGEE follow-up 2612.04310. | **Avoid** (except VIMs, see 3.3) |
| Reference frame / GW background | 2612.06165, .04810, .04723, .03621, 2612.00258. | Avoid (not discovery-oriented) |
| Window/epoch-image scene reconstruction | Shahaf, Hogg, El-Badry 2611.21510 (method ready before release). | Avoid head-on competition; use DPAC SEAPipe/residual products instead |
| Classical pulsators, LPVs, RRL, Cepheids | Large DPAC catalogues plus the C-MetaLL group. | Low novelty per hour |
| Solar-system objects | 4 DPAC papers; mature SSO community. | Outside scope |

## 5. Implications for our plan

1. Our current tracks sit in low-attention areas: long dimming via epoch photometry and the latent space, and Track D (UCD H-alpha epochs). The one DPAC statement that directly invites dimming searches (2612.03385 §6.4) supports this.
2. The cheapest new tracks, entirely on TAP, are:
   - 3.1, RV-variable stars with no NSS solution
   - 3.2, OA outlier ranking
   - 3.3, VIM × dimming
   Each needs at most a few TAP queries and gives an independent route to "objects nobody has looked at".
3. Expect the window to close fast. In 48 hours, outside groups posted about 15 DR4 papers, all in the crowded areas of section 4. Re-run `scratch/dr4_fetch2.py` every few days and diff against `scratch/dr4_arxiv.json` before claiming novelty on any track.
