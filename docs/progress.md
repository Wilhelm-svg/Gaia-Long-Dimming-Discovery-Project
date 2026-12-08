# Progress log

## 2026-12-08, session 23: deepening existing pipelines (decision: depth first, new data only through validated code)
- **Novelty hit:** Zhao+2026 (arXiv 2612.09075, posted 12-05) lists 3798169910636154368, our best NS-mass dark
  companion. ADS had not indexed it. Novelty checks now include source_ids pulled from recent arXiv HTML.
- **#64: the #62 phase-locked RV test, unchanged, on 2,159 WD-mass (M2 > M1) dark-companion candidates:** 374
  DARK_CONFIRMED, 345 survive a 200,000-permutation null with Bonferroni over 2,148. **197 are new** (not in
  SIMBAD, not DR3 class III in Shahaf+2023, not in Zhao+2026); 22 recovered DR3 class-III candidates. 27 of the
  new ones also exclude an inner twin-MS triple (#64c). `results/wd_dark_final.csv`.
- **Two of our own bugs caught before they reached a claim:** VizieR's "Table or Catalog not found" was read as
  "no match" (fixed in `vizier.cone`; all 16 catalogue ids used earlier exist), and Shahaf's PIII (0-1, labelled
  %) was thresholded at 50 (fixed to 0.5, checked on the matches).
- **RV-binary channel:** epoch-RV check on 200 stars instead of 40: 105 ORBIT_CANDIDATE, 81 with unknown binarity
  (was 12). Keplerian fits running; top-1000 run queued (#44i).
- Running: FGK dimmers 1,107/1,107 light curves (#47b) then evidence chain; ESP-HS hot subdwarfs (#65,
  212,792 hot compact XP fits before the parallax cut); UCD flare test D4; RV top 1000.
- **Later the same session:** SIMBAD matching now moves DR4 positions to J2000 (root cause of 5/6 "new" UCD flare
  stars); WD-mass result after the fix and the G <= 15 extension: **184 new, 22 also twin-excluded** (#64d).
  D4 PASS (15 vs 0 two-channel flare events, all on known UCDs). ESP-HS sdB selection has purity 0.24 (#65a);
  a box chosen on the known members (purity 0.75) leaves 61 to check (#65b, running). RV channel complete:
  591 ranked stars, 360 ORBIT_CANDIDATE, 290 binarity unknown; Keplerian fits running. LAMOST + Gaia
  phase-locked test for 3,427 untestable candidates running (#66). 39 "luminous M2 > M1" systems failed their
  per-object check (#64e).
- Shell lesson: long one-line commands are echoed many times (token cost); write text with files, keep
  commands short; `Start-Sleep` blocks the shell for its duration.

## 2026-12-08, session 22: our "DESI contradiction" was our bug; the candidate is confirmed twice
- **#58 retracted.** The DESI mismatch for 3798169910636154368 came from converting MJD to Gaia time with
  MJD - 54797 instead of MJD - 55197 (400 days). With the right time, DESI (2022) sits on the Gaia orbit
  (residual -1.8 km/s, tolerance 13.4). `src/gaia_time.py` now holds the only conversion, with tests.
- **#60: LAMOST DR6 medium-resolution spectra (2018, 3 nights, 32 spectra) also sit on the Gaia orbit**
  (3/3, offset -6 km/s, the usual LAMOST zero point). The combined Gaia + LAMOST + DESI periodogram peaks at
  48.637 d, the astrometric period (FAP 1e-15).
- So 3798169910636154368 is an M dwarf (0.62 Msun) orbited every 48.6 d, nearly circularly (e = 0.07), by a
  dark 1.34-1.41 Msun companion, with the orbit confirmed by Gaia astrometry, Gaia RVs, LAMOST and DESI.
  No paper mentions it (ADS, #56); no hot WD in GALEX (#56); a twin-M-dwarf inner pair is excluded (#57).
- New bulk source: 63,211 bright Gaia stars with single-night DESI DR1 spectra (`data/desi_dr1_bright.parquet`,
  2 min via NOIRLab); 2,105 of them have quality DR4 astrometric orbits. Used as a baseline in #59.
- How the bug was caught: a second independent instrument (LAMOST) gave an absurd +42 km/s zero point.
  Lesson: when a result surprises, suspect units and time systems first; one tested conversion function.
- **#59 DESI baseline: 113/113 ordinary binaries consistent, but the test is weak** (their K ~ 10 km/s is below
  the 14 km/s tolerance; only 8 informative cases, all consistent). No evidence against Gaia epoch-RV orbits
  up to G_RVS 13, but no proof either.
- **#61: second root cause found. DR4 t_periastron is counted from J2017.5, not J2016.0.** A scan of the
  reference epoch put 51/53 binaries' RV curves on their astrometric orbits (abs(r) > 0.9) at exactly J2017.5.
  All 17 candidates match in phase and shape, not only period. This unlocks #62: a 2-parameter, phase-locked
  RV test that artefacts cannot pass, applied to all 584 candidates with no brightness cut.
- **#62/#63: 28 dark companions now pass the phase-locked test** (318 candidates had >= 8 RV epochs). All 28
  survive a 20,000-permutation false-alarm test with Bonferroni over the 318 (controls 12/12). 14 of them are
  new (fainter than the #55 limit); all 14 have 0 ADS papers. Masses 1.30-1.59 Msun, periods 11-1460 d.
  `results/dark28.csv`, `docs/followup_targets.md`.
- Honest limit: the controls fail validation (a) above G_RVS 12.5 (2/18) by *non-detection*, never by a wrong
  amplitude, so the test is conservative there: real dark companions among the fainter candidates are missed,
  but the 28 that pass are not made up.

## 2026-12-07, session 21: DataLink fixed; triples ruled out for 11 of the 17 dark companions (#57)
- **Gaia DataLink works.** Root cause was our DR3-style request; DR4 needs `RELEASE=Gaia DR4`, bare source_ids
  and `DATA_STRUCTURE=DATAMODEL_GAIA`. Its epoch RVs are identical to the bulk-CDN copies for 17/17 stars.
  It is ~2000x lighter (~25 kB vs ~20 MB per star) but slower per star (~12 s with 3 threads vs ~3 s), so it
  is the route for tens of stars and for products awkward in bulk. `src/datalink.py`.
- Two more mirrors: VizieR China-VO over plain http, SIMBAD at simbad.cfa.harvard.edu. NOIRLab TAP gives 502
  (server side). Restored CDS services (HiPS2FITS, MocServer, Sesame/IDIA) added to the service matrix.
- **#57: a twin main-sequence inner pair cannot reproduce the photocentre orbit for 11 of the 17
  RV-confirmed dark companions, even with the orbit size lowered by 2 sigma** (Shahaf+2019 argument; the twin
  is the faintest way to hide the mass). DPAC's flux ratios for all 17 are ~0, independent support.
- The pre-registered validation failed for a design reason (the smallest-R rule picks the wrong of two
  solutions for luminous binaries). The post-hoc check that matters passed: with DPAC flux ratios, the
  RV-to-astrometry amplitude ratio follows f/|f - beta| (90% within 2 sigma). My simple light model cannot
  predict beta for single binaries, so RV-based triple exclusions are not used.
- Lesson: a baseline of ordinary objects caught a flaw before it became a claim, again (#55 v1, #57).
- **NOIRLab Data Lab unlocked** (REST + public anonymous token; TAP is 502): DESI DR1, NSC DR2 multi-epoch
  photometry, Legacy Surveys, DELVE, SkyMapper, VHS and precomputed Gaia DR3 crossmatches. **CADC was never
  down: it moved to nrc-cnrc.gc.ca** (found through the registry).
- **#58: first independent-instrument RV for a dark-companion candidate fails.** DESI DR1 observed
  3798169910636154368 in 2022; its RV misses the Gaia orbit extrapolated 25 cycles by 58 km/s (8 sigma).
  A DESI control (96 RV-constant stars, sigma 4.3 km/s) makes a DESI error unlikely. The star is demoted.
  Note: 15 of the 17 were confirmed only under the exploratory G_RVS <= 12.5 limit (#55); only
  2828547783337411200 and 390469736170792832 pass the pre-registered G_RVS <= 12.

## 2026-12-07, session 20: the 17 RV-confirmed dark companions characterised (#56)
- Two independent masses (photocentre orbit; RV amplitude + inclination) agree for most; **9 have both >= 1.3 Msun**.
- GALEX shows no hot white dwarf in any of the 11 with UV data; ADS has no paper on any of the 17.
- Ranking for spectroscopy: eccentric long-period systems (NS-like, after El-Badry+2024) first; the three
  near-circular 40-84 d systems are most likely massive post-mass-transfer white dwarfs, still unusual.

## 2026-12-07, session 19: Gaia's own RVs test the massive compact companions (#55)
- The astrometric orbit predicts the RV amplitude of a star with a dark companion, with no free parameter.
  DR4 epoch RVs check it. The first run failed its validation (14/29 controls) because I forgot the known
  G_RVS <= 12 artefact rule; with it, controls pass 6/6.
- **17 candidates with astrometry-only DR4 orbits now have independent RV confirmation that the companion is
  dark and 1.3-1.55 Msun** (`results/cc_dark_confirmed.csv`); 5 have periods of 12-84 days.
- New data source: SDSS DR17 APOGEE through the SkyServer SQL web service (positive control OK). None of our
  SB1, WR, BLAP or f(M) leads are in APOGEE; LAMOST has one epoch for TYC 4797-1158-1 (consistent with its orbit).

## 2026-12-07, session 18: the "611 NS candidates" re-examined (#54c)
- The companion-mass distribution of 316k DR4 orbits around solar-type stars declines smoothly through
  1.3 Msun with no gap, so Gaia alone cannot separate neutron stars from ultramassive white dwarfs. The claim
  is downgraded to **584 new massive compact-companion candidates (126 robust at 2 sigma)**.
- Positive control: the method recovers 34 of 50 El-Badry+2024 DR3 NS-candidate systems that have DR4 orbits.
- Novelty sources added: Shahaf+2023 full DR3 triage table (VizieR IDIA, 101k ids) and El-Badry+2024 (arXiv HTML).

## 2026-12-07, session 17: compact-companion channel closed honestly; literature check; astrometric triage
- **#53/#53b compact companions:** Gaia's own epoch RVs fold at the photometric period with the right phase
  (40/42 significant K within 15 deg) and reproduce DR4's spectroscopic orbits (median K error 3%, P 19/19).
  But the photometric mass ratio does not predict a massive companion (2.5% vs 2.6%), as in DR3. Only 2 bright
  stars have f(M) >= 1 Msun and both already have DR4 SB1 orbits; 3401898906303342848 (red giant, P 35.65 d,
  f(M) 3.4 Msun) is a lead for a luminous-companion vs dark-companion test.
- **ADS novelty check (`src/ads_check.py`, control Gaia BH2: 18 papers):** 0 papers for all 8 WR, 5 SB1, the BLAP,
  the f(M) lead and all 140 sdBs; dimming leads have only their TNS alert reports (8 DR4-only ones have none).
- **DR3 cross-checks now that ESA TAP is back:** none of the 8 WR candidates had a DR3 ESP-ELS label (the WR
  classification is new in DR4); 1 of 660 #53 stars was in the DR3 compact-companion list.
- **DR4 NSS orbits local (5.9M) and NssMasses (4.3M):** none of our 18 RV orbit candidates has a DR4 orbit.
- **Hot subdwarfs (#49c):** with the full dust column as maximum extinction, 67/140 new candidates are
  sdB + cool-star composites (known sdBs: 21/200) and 50 are consistent with single sdBs. The novelty is a
  selection effect: composites are redder and fall outside the colour windows of existing catalogues.
- **Astrometric dark-companion triage (#54, #54b), 3.66M DR4 orbits:** validation 3/3 (BH1-3); 7 of our 10
  clean BH candidates are in the Gaia Collaboration's 26-BH list, recovered independently. The 3 others are
  artefact suspects (P 85-89 d, all within 13 deg of the ecliptic poles). **611 new neutron-star-mass
  dark-companion candidates (144 with M2 >= 1.5 Msun)** around main-sequence stars, none in DR4 papers or SIMBAD.
- **Data access fixed today:** small bulk files are read with one GET instead of per-column range requests
  (30x faster: NssTwoBodyOrbit in 6 min instead of ~2.5 h); `tap.query`'s 2,000-row cap guard misfired on a
  2,000-id IN list (chunks are now 1,999); IRSA from Python works (the earlier TLS EOF was transient).

## 2026-12-07, session 16: blocked sources reopened; orbits fitted; a new DR4 channel
- **Wolf-Rayet (#51c, #51d):** the Sheffield WR catalogue block was a TLS certificate mismatch; plain HTTP serves
  it (718 stars). Controls 186/193 matched; 1 of our 9 candidates is known (WR 111-6), **8 remain absent**. Their
  2MASS/WISE colours sit in the known-WR range and none looks like a dusty YSO. No LAMOST spectra (outside the
  footprint); ARI has no DR3 astrophysical_parameters table, so DR3 ESP-ELS labels could not be checked.
- **Keplerian orbits (#44h):** a Joker-style grid plus least squares, eccentric model only if BIC drops by > 10.
  Pre-registered validation PASS 3/4 against DR3 SB1 orbits (P within 0.013%, e within 0.02, K within 1%).
  **5 new SB1 orbits with unique periods**: TYC 6191-151-1 (15.571 d, M2,min 0.94), BD-06 5173 (5.718 d, 0.75),
  TYC 4797-1158-1 (10.507 d, 0.66), TYC 2363-1395-1 (50.51 d, e 0.82, 0.71), HD 314256 (6.065 d, 0.27).
- **New-in-DR4 products surveyed (`docs/kb/13-dr4-new-products.md`):** microlensing, transits, flares, LPVs,
  SB1s and black-hole binaries already have DR4 papers; the ellipsoidal compact-companion table (6,224 stars)
  has none. **#53** tests those candidates with Gaia's own epoch RVs (running; 477 of 660 bright ones are RV
  variable).
- **Data access:** DR4 Gaia tables exist only at ESA and ARI (10 TAP services searched); ARI's "too busy" 503
  now gets 30-240 s waits; service-matrix false negatives (ADS, MAST, AIP) fixed; DR4 NSS orbits being reduced
  to a local table for all future novelty checks.

## 2026-12-07, session 15: independent Gaia modules as a second opinion
- **Hot subdwarfs:** DR4 ESP-HS gives the new candidates the same median Teff as known sdBs (25,985 vs 25,300 K; 59 with data).
- **Wolf-Rayet (#51b):** 9 candidates where the DR4 variability classifier and ESP-ELS (XP spectra) both say WR, none in SIMBAD or 4 WR catalogues. The rest of the 1,925 WR-class sources are mostly young emission-line stars.
- **BLAPs (#46d):** an alias-tolerant two-band rule (null FP 0.03, recovery 0.67, controls 16/28) plus an edge test leaves 1 new candidate, 4124383293997895552 (P = 58.2 min); 1 more is ambiguous with SX Phe, and 1 was an edge artefact.
- **Recap numbers** from disk: `logs/recap.out`.

## 2026-12-07, session 14: second data-access pass; 140 new hot-subdwarf candidates
- **Hot subdwarfs (#49b): 140 new candidates.** DR4 SDB class, not in SIMBAD and in none of 6 published hot-subdwarf catalogues (controls 29/30 found), with a GALEX UV excess. Composite or reddened single sdB: to be decided by DR4 ESP-HS/GSP-Phot (#51, running).
- **BLAP period test v3 passes** injection-recovery (two-band agreement: null FP 1%, recovery 0.60). Now running on 25 candidates plus 44 known BLAPs as controls (`logs/blap46d.out`); the bulge controls do have ZTF data (the earlier failures were transient IRSA errors).
- **Data access:** the bulk CDN also holds ApXp/ApHot/ApEmission (which ARI lacks) and the Science-Alerts-to-DR4 map; `gaia_bulk` reads them. `rd_census` falls back to DR4 photometry when an alert light curve is unavailable (pre-2020 alerts, #52: 21 new pool rows, mostly known variables). The VizieR multi-table parser, the GALEX -999 sentinel and transient mirror failures (more patient retries) are fixed. ESA TAP is intermittent, DataLink returns empty bodies, gsaweb refuses connections: all routed around. `results/service_matrix_history.csv` logs every probe.

## 2026-12-07, session 13: data access fixed at the root where possible, routed around where not
- **Service matrix (#50, `docs/kb/12-data-sources.md`):** 29 endpoints tested. VizieR works through the IDIA and CfA mirrors (the earlier "all down" was our astroquery override never applying, plus a heavy all-catalogue query). The IVO registry on GAVO DC finds any catalogue by keyword. LAMOST DR6 multi-epoch RVs and RAVE are on GAVO DC. SIMBAD CfA mirror name fixed. Silent ERROR-as-"no match" fixed in the SIMBAD batches.
- **Still down, routed around:** ESA Gaia TAP (bulk CDN + ARI primary keys), CDS (mirrors), TAPVizieR (ASU cones), reg.g-vo.org (dc.g-vo.org).
- **Catalogue checks now possible (`src/catalog_check.py`):** 0 of the 18 new RCB-class sources are in Tisserand+2020 or J/AJ/156/148 (controls 17/30 match). 0 of the 18 RV stars are in SB9/SBX/LAMOST-SB/APOGEE (bright-star catalogues, so weak). The SDB check against 6 hot-subdwarf catalogues is running.
- **FGK-dwarf dimmers (#47 R1):** 300 DR4 light curves, 51 dipping events in the pool; tiers now A 16, B 28, C 150, X 9. ZTF and ASAS-SN on all A/B/C rows are running (`logs/chain_surveys.out`).
- **BLAP ZTF test v2 (#46c):** no threshold meets null FP <= 0.05 with recovery >= 0.6 (best: power 0.20, FP 0.042, recovery 0.57), so it is not usable as pre-registered. The two-band agreement test (v3) is running.

## 2026-12-07, session 12: rare-class scan, UV test, physics check of the RV candidates
- **Rare DR4 classes (#48), whole sky via bulk files:** 8,578 non-WD sources; not in SIMBAD: WR 1,925 (faint, reddened, \|b\| < 2: purity unknown), SDB 344, BLAP 62, RCB 18 (mostly too faint for RCB), ACYG 3.
- **GALEX UV test (#49, MAST):** 161 of the 166 new SDB-class sources with GALEX show a strong UV excess. They are optically redder than single sdBs, so they are candidate hot subdwarfs with cool companions. The pre-registered method check failed as written (known sdBs -2.09, target < -3, because the FGK relation was extrapolated), but the test separates the reference sets 59/64 vs 1/36.
- **RV candidates (#44f):** the ~1-day "brown dwarf" periods conflict with low line broadening (synchronisation), so those periods are uncertain. The longer-period ones need dark companions of 0.5-0.9 Msun (candidate white dwarfs, IK Peg-like). GALEX shows no hot companion for the 6 with data.
- **BLAP ZTF test (#46c v1) failed:** 37% null false positives at FAP < 1e-4 (daily-alias and slow-trend leakage), so the earlier "4 confirmed" BLAPs are withdrawn. v2 (10-day detrending, alias mask) is running (`logs/blap_inject3.out`).
- **Services:** VizieR is unreachable on every mirror tried (CDS 404; CfA, IUCAA, NAO time out), so earlier VizieR novelty checks returned nothing silently and are void. GALEX now comes from MAST.
- **FGK-dwarf dimmers (#47):** the v5 rule over all 402.8M vari_summary rows (10.7 GB read) gives 202,802 hits, 69,098 after the gaia_source clauses, and 1,107 FGK dwarfs after the scan-angle filter (859 ECL). Light curves and evidence are running (`logs/chain_fgk.out`).

## 2026-12-07, session 11: first non-dimming candidates; ARI bottleneck bypassed
- **Tiers after the 60-star ATLAS batch: A 16, B 27, C 125** (was A 7, B 31, C 136). About half of the A list carries a DR4 class (YSO, LPV, CV, ECL) that may explain the fade; the strongest unexplained ones are Gaia20dhm, Gaia20emj, Gaia21foy, Gaia19bis, Gaia23btd and Gaia19and.
- **RV channel (#44e): 12 new single-lined binary candidates.** Ranking by amplitude gave 30/30 bad transits. Ranking by robust scatter gave 18 orbit-like stars. 4 of them have Gaia DR3 SB1 orbits, and our periods match 3 of those to < 0.1% (the fourth at 2P), which is an independent check of the method. Three candidates have ~1-day periods and minimum companion masses of 0.07-0.11 Msun (brown-dwarf desert). Side finding: those 4 DR3 orbits have no DR4 NSS solution.
- **Root cause of the slow ARI queries:** vari_* range queries take ~600-900 s however small the range (a full scan each). Fix: read the public bulk parquet files column-wise (`gaia_bulk.scan`). A classifier test read 8 files in 8 s (0.01 GB); VariSummary is 135 GB on disk but only ~2.5 GB in the needed columns. This unblocks the rare-class search (#48) and the FGK-dwarf dimmer search (#47).
- **Running:** full classifier scan, then `blap_channel.py` (`logs/rare_scan.out`, `logs/rare48_after.out`); v5 vari_summary scan, then the FGK population cut (`logs/v5_after.out`); ZTF injection-recovery for the BLAP period test (`logs/blap_inject2.out`).
- Review: `docs/review_2026-12-07_session10.md`.

## 2026-12-07, session 10: three non-dimming channels tested; two stopped by their own checks, one redirected
- **RV anomalies (#44c, #44d):** the first population (G_RVS < 13) was mostly a pipeline artefact that the DPAC paper documents (Lobel+2026 §2.4.1: faint-star template mismatch, spurious ±200-300 km/s amplitude shoulders). We had not read that section before setting cuts. Cut moved to G_RVS <= 12; BH1 is lost as a control, BH2 kept. New epoch-RV verifier from the bulk CDN (`src/rv_epochs.py`, 6/6 tests). It rejects single bad transits using the field-of-view pair 106 min apart, and recovers BH1's 185-d period from DR4 epochs alone. BH1's own DR4 summary amplitude (266.7 km/s) is set by one bad transit; its true peak-to-peak is ~135 km/s.
- **VIMs (#45): stopped.** The pre-registered validity test failed (VIM axes vs resolved neighbours: 0.31 aligned, random 0.33). The test itself was poorly designed: VIM companions are usually unresolved. Recorded so it is not retried.
- **Short-timescale table (#46, #46a): raw search stopped.** The rule built from 94 SIMBAD BLAPs returns ~470k hits all-sky, dominated by artefacts (frequency pile-up at 67-68 /d, 40% blended). While checking the controls we found that **DR4 has a new BLAP class**; it labels 30 of 41 known BLAPs. Channel redirected to vetting DR4 BLAP-class sources that are not yet known (#46b): SIMBAD, quality, HR position, independent ZTF period (`src/blap_ztf.py`, validated on known BLAPs first).
- **FGK-dwarf dimmers (#47, pre-registered):** the v5 rule over all-sky FGK dwarfs; Tzanidakis+2025 covered this class with ZTF only (Dec > -30, 2018 onwards). Queries on ARI take ~600 s per chunk, so the plan is being profiled (`scratch/fgk_probe.py`).
- **Infrastructure:** `gaia_bulk` now reads any bulk product (`product="rv_single"`); `tap.py` treats ARI's 100,000-row sync cap as truncation; `rv_anomalies` splits chunks that time out.

## 2026-12-07, session 9: retrospective, root-cause data access, first non-dimming channel
- **Retrospective against the 11 principles:** `docs/review_2026-12-07_retrospective.md`. Main finding: all leads so far are fading stars (Principles 2 and 9 graded C and D), while DR4 products that DPAC "left to the community" (kb/03 §3) were untouched.
- **Data access root causes fixed:** DR4 epoch photometry from the ESA bulk CDN (#42), ATLAS task resume, as_completed batches, persistent TAP failover, cached neighbour queries. Playbook: `docs/kb/10-data-access-playbook.md`.
- **Red-dwarf channel (#37 R1):** 372 DR4 light curves; 3 tier B, 14 tier C. Highest priority: DR4_2241990009599974656, a nearby M dwarf fading by 1.8 mag through 2014-2020.
- **First non-dimming channel (#44, running):** single-lined RV variables with > 40 km/s amplitude, no NSS solution, photometrically constant. The controls Gaia BH1 and BH2 pass the revised cuts (#44a). Queries run as 192 sync chunks on ARI (`logs/rv44.out`).
- **Running in background:** ZTF on new tier rows (`logs/chain_slow2.out`, then report and the #43 before/after comparison), ATLAS batch (`logs/chain_atlas.out`).

## 2026-12-07, session 8: automated evidence chain at scale; new lead Gaia20dhm; two new search channels

**Verification is now a batch job, not a manual playbook.** `src/evidence.py` checks every lead in the pool (759 alerts) against SkyMapper, NEOWISE, SIMBAD, VSX, ADS and Gaia neighbours in about 30 s from caches. The slow surveys (ZTF, ATLAS, ASAS-SN) run only on the novel tiers (`src/survey_batch.py`, `src/atlas_batch.py`). `src/report.py` writes the tiered list `docs/candidates.md`.

**Current tiers (pool 759):** A 3, B 11, C 128, X 1, crowded 67, known 504, extragal 45. The extragalactic tier is new (trial #38): 15 of the first 28 A/B rows were DR4-classified AGN.

**New lead, Gaia20dhm** (G 15.3 G-type dwarf, Teff 5590 K, d ≈ 1.1 kpc, b -7). It had a ~4-yr dimming (2017.75-2022.0) with a slow 0.6-mag ingress, a 1.7-mag core in late 2020 and recovery by 2022. Four instruments show it: Gaia, ASAS-SN (3,456 epochs, 4 cameras), NEOWISE (W1 +0.40 at the core) and SkyMapper. **Correction (same session):** Gaia DR4 epoch BP/RP from the bulk CDN shows a strongly *chromatic* ingress, d(BP-RP)/dG = 0.77 ± 0.04 against 0.50 for ISM dust, which suggests small grains. The core still dims W1 by about half the G depth, which ISM dust cannot do. So there are two occulter components, and the earlier "grey" label was wrong. It has been flat since 2022 (ASAS-SN to 2026.75). It is not in SIMBAD, VSX or ADS. It lies south of ZTF's footprint, so the Tzanidakis+2025 ZTF dipper search could not have seen it. The closest published analogues are ASASSN-21qj (Kenworthy+2023 Nature, collision debris) and ASASSN-24fw (Forés-Toribio+2025; Zakamska+2026, achromatic, optically thick circumsecondary disc). Details are in `docs/vetting_log.md`.

**New channels**
- **ASAS-SN Sky Patrol V3** (`src/asassn.py`, trial #39). V2/pyasassn was retired on 2026-12-01; V3 resolves Gaia DR4 ids. First batch: 3 confirmations, 0/14 null false confirmations.
- **All-sky DR4 red-dwarf dimmers** (`src/rd_dimmers.py`, trial #37). This is the v5 rule over the whole sky for off-plane M_G > 6.5 dwarfs: 48 queries, 1,093 hits (899 after the scan-angle filter), 527 of them YSOs. Gaia19dpn is recovered. Light curves for the 372 non-YSO hits wait on ESA DataLink.
- **Comment-free alert scan** (`src/alert_scan.py`, trial #36). Without the comment filter, LONG_STATE alerts are mostly outbursts. Fixed with the Cody M > 0.25 dipping cut, which keeps all 7 controls. The cached-only run over 5,082 alerts gives 86 new fading alerts.

**Defects found and fixed this session**
- **NEOWISE blending (#40):** a neighbour within 3" was mixed into the light curve (Gaia23btd's W1 alternated 11.1/15.1). Now only the nearest detection per exposure is kept, plus a blend flag. On re-run, 5 of 762 stars are blended and all 79 earlier NEOWISE confirmations still stand (1 is now reported as BLENDED).
- **Gaia20dhm's apparent 12 µm excess** (AllWISE W3 S/N 7.2) was **rejected** on the image: a PSF-matched check gives 1.1σ against the field's own background.

**Unsupervised RF anomaly ranking (#41, Baron & Poznanski 2017 method; `src/weirdness.py`).** The ranking was run on 4,018 cached alert light curves without our labels. It puts 5 of our 7 leads in its top 7% (median 95th percentile), and its score does not track sampling (rho -0.09). Of the 13 dippers in its top 2%, 12 are already in our census. So the census is close to complete for the cached alerts, and more alerts will not produce many more candidates. The remaining large, unexplored population is the 372 non-YSO DR4 red-dwarf hits (#37), which wait on ESA DataLink.

**Current tiers (pool 832, with the scan scope):** A 4 (Gaia20dhm, Gaia21ban, Gaia23btd, Gaia20emj), B 25, C 127, X 2, crowded 74, known 553, extragal 47.
- **Atomic CSV writes** (git "short read" while a job was writing); **UTF-8 job output** (a paper title crashed a job under cp1252); **ASAS-SN HTTP 429** (serialised requests with Retry-After); **gsaweb timeouts** (offline mode for cached alert light curves); **LOG10 on negative parallax** in ADQL.

**Service status at the end of the session:** ESA TAP and DataLink return 503 (ARI Heidelberg failover works for gaia_source; ARI has no epoch photometry). gsaweb is not answering. IRSA, SkyMapper, ASAS-SN, ADS and SIMBAD (IDIA) work. The ATLAS queue is slow.

## 2026-12-07, session 7: root causes fixed (services, shell), novelty check done, new red-dwarf leads

**Root causes and fixes**
| Problem | Root cause (verified) | Fix |
|---|---|---|
| SIMBAD "down all week" | CDS Strasbourg offline since late Oct 2026 after a cybersecurity incident (CDS notice); not Gaia traffic | IDIA mirror (0.8 s) with Harvard fallback in `novelty.simbad_tap`; live tests with positive controls (`tests/test_services.py`) |
| Gaia TAP 503s | ESA archive overloaded | automatic failover to ARI Heidelberg (`tap.GAIA_MIRRORS`), verified on DR4 `gaia_source` |
| VizieR | TAPVizieR at CDS/IDIA not answering | `asu-tsv` at IDIA or Harvard (both verified) |
| Shell freezes | long or console-attached commands lose output and block the queue behind them | `tools/bg.py` (DETACHED_PROCESS, logs in `logs/`) and `tools/status.py`; `.ps1` blocked by execution policy, so Python |
| Scripts crashing when imported | `dimming.py` parsed `sys.argv` at import | parse only under `__main__` |
| SkyMapper false confirmations | single faint epochs on variable stars; the null is contaminated by real fades between Gaia epochs (#33a) | two-filter rule (#33: false rate 0.12 to 0.09, sensitivity 0.90 to 0.62); tuning stopped; ATLAS takes over as the second instrument |
| No second instrument at dec -45 before 2020 | ZTF does not reach; ASAS-SN too shallow | ATLAS forced photometry client `src/atlas.py` (token in git-ignored `.env`); first queue run in progress |

**Results**
- **Novelty (trial #32):** SIMBAD has no object within 10" of Gaia19dpn, Gaia19bis or Gaia17akq. The same check links Gaia19aow to Tzanidakis+2025, so it would have caught a published event.
- **Census cross-matched with SIMBAD:** DR4 window 277 alerts: 174 known variables, 80 not in SIMBAD. Post-2020 window 554 alerts: 304 known variables, 192 not in SIMBAD.
- **Novelty-first pool** (single events, depth >= 1 mag, not in SIMBAD): 14 (DR4 window) + 29 (post-2020), in `results/novel_pool*.csv`.
- **Red-dwarf faders** (M_G > 7.5, (BP-RP)0 > 1.5): 26 of 831 alerts, most of them known YSOs. Two new single-event red dwarfs that SIMBAD does not list:
  - **Gaia20emj:** M_G 9.0, flat for 5.5 yr, then about 1 mag down for about 2 yr (2020.5-2022.5) and back. VSX has only a tentative "EA:" (eclipsing) label.
  - **Gaia20eil:** M_G 10.4, flat 2014-2019, then erratic fading 2019.5-2022.5.
  - Both checked with `src/lead_check.py` (the Gaia19dpn playbook, automated). **Gaia20emj is now the second strong lead:** isolated (nothing within 6"), confirmed by ZTF (904 r epochs: ~1.1 mag down 2020.4-2021.8, recovered by 2023), and **grey** (dg/dr 1.01 ± 0.06 vs 1.40 for ISM dust). It is an M dwarf, so it is outside the Tzanidakis+2025 FGK sample. Details in `docs/vetting_log.md`.
- **Still running when the session ended (detached; results land in `data/atlas/`, `scratch/atlas_leads.txt`, `logs/neowise_emj.out`):** the ATLAS forced photometry for Gaia19dpn, Gaia19bis and Gaia17akq (a shared queue of ~1,100 tasks), and NEOWISE for Gaia20emj.
- **Still open:** an ADS full-text search (needs an ADS API token) for papers that mention a lead without SIMBAD linking it.

## 2026-12-07, session 6: Gaia19dpn evidence package, post-2020 census

- **Gaia19dpn (best lead) now has three independent instruments.** NEOWISE W1 is +0.59 mag (15.7 robust sd) mid-event and at baseline in the visits before and after (trial #31). Together with Gaia and SkyMapper, the extinction is nearly grey from 0.6 to 3.4 µm.
- **Corrections from re-checking:**
  - Gaia19dpn is not over-luminous: a dereddened M_G had been paired with a reddened colour. It is a K9V/M0V field dwarf with no youth indicators (kb/09). `alert_census.py` now uses the dereddened `bp_rp0` for its CMD flags.
  - kb/09's hour-scale structure was reproduced (17 of 24 in-event same-day pairs > 5 sigma; 0 of 17 outside).
  - Occulter limits were re-derived: a limb-darkened single edge on a circular orbit leaves only 5.3 < P < 6.9 yr, which predicts a repeat in 2024.5-2026.9. ATLAS forced photometry is the test.
- **Tests that failed and are recorded:**
  - TESS simple aperture photometry is inconclusive: the background is biased at this faint level (#30). New `src/tess.py`.
  - DR4 ESP-ELS H-alpha misses the known VY Scl HV And, so it cannot test the census faders for CV emission (#29).
- **Census extended** to alerts after the DR4 window (`alert_census.py post`, 557 alerts), so published post-2020 dippers such as Gaia21bcv are in scope. Test added.
- **Environment:** the kb/09 agent's `banyan_sigma` install downgraded numpy, scipy, pandas and astropy in `.venv`. It restored them (20/20 tests pass) and moved BANYAN to `scratch/_banyan_venv`. Rule: install new packages into a separate venv.

## 2026-12-06, session 5: what works, industry research, pivot to the fading-alert census

- **Review:** full read of docs, KB, code and results. Decisions in `docs/strategy_review_2026-12-06c.md`.
- **Research added (three parallel reports, key numbers re-checked against raw data):**
  - `docs/kb/06-competition-update-2026-12-06.md`: no new DR4 papers since 12-03; no population study of fading Gaia alerts exists; Tzanidakis/Davenport are the nearest competitors.
  - `docs/kb/07-fading-event-physics.md`: decision guide (RCB, VY Scl, symbiotic, YSO/UXor, LPV, disc occultation, artefact) applied to Gaia17akq, Gaia19apf, Gaia19dss.
  - `docs/kb/08-dimming-search-methods.md`: 13 published dipper/fader searches read in full; six copyable improvements.
- **New measurements:**
  - v5 on real alert dimmers: 91/148 = 0.61; test half 52/85, same as v4 (trial #26b).
  - Gaia17akq is the best lead: one ~2.5-yr, 1.8-mag event of a reddened G-type star at dec -42, chromatic but about half as red as ISM dust (dRP/dG 0.895 ± 0.031, reproduced independently), no pre-event IR excess. Most consistent with a disc/dust occultation.
- **Bugs found and fixed:**
  - The case-insensitive exclusion regex matched "Ia" inside "Gaia" and "SN" inside "ASASSN", silently dropping every "Gaia source ..." alert. The census now uses a unit-tested pattern (277 alerts instead of 171). V1/V2 keep their frozen results with a population caveat (trial #23c).
  - DataLink: 25-id requests timed out at 90 s and crashed a run. Now 10-id chunks, 300 s timeout, failed chunks skipped.
- **New code (16 tests pass, `tests/test_fades.py`):** `src/alert_census.py`, `src/alert_lc.py` (alert light curves; DataLink is too slow for hundreds of sources), `src/skymapper.py` + `src/validate_skymapper.py` (southern 2014-2021 verification channel, pre-registered as trial #27).
- **Not done:** v6 all-sky selection (asymmetry branch) is designed but waits for a larger injection set. No git commits exist yet; recommended to the owner.

## 2026-12-06, session 4: review, research, fixes, first independent validation

- **Research added:**
  - `docs/kb/03-dr4-landscape.md` (about 74 DPAC and about 15 outside DR4 papers mapped)
  - `docs/kb/04-trackD-ucd-halpha-science.md`
  - `docs/kb/05-what-works-anomaly-discovery.md`
  - `docs/internal_audit_2026-12-06.md` (independent audit)
  - `docs/strategy_review_2026-12-06b.md` (synthesis and decisions)
- **Bugs fixed (both verified first):**
  - Float-corrupted Gaia ids. 41/54 were wrong, so SIMBAD checks silently failed.
  - Class veto that removed Gaia17bpp.
  - Regression tests are in `tests/` (4 pass).
- **Focus:** track B (dimming). C is killed; A/A+ and D are frozen (D waits for DataLink, which is down). Nine modules moved to `src/archive/`.
- **First independent validation:** 148 human-flagged fading Gaia alerts.
  - v3 recall 0.41 (FAIL).
  - v4 was tuned on a dev half only and evaluated once on the untouched test half: recall **0.61 vs 0.39**, criterion PASS. The vetting-cost criterion is still pending (80-pixel run in progress).
- **Vetting chain:** event-level novelty (KNOWN_VAR vs known_obj), ZTF_VARIABLE renamed, and a NEOWISE channel added for the south.

## 2026-12-06, session 3: verification bottleneck fixed; new track D (UCD epoch H-alpha)

**Verification tools built and tested**
- `novelty.sesame()` and `known_check.py`: SIMBAD lookups by "Gaia DR3 <id>" through Sesame (Harvard mirror). This works while SIMBAD TAP and the web pages are down, and it was validated on a known variable.
- `vet_chain.py`: one pass per lead in the order SIMBAD/VSX known -> Gaia neighbour within 3" brighter than G+1 (crowding) -> ZTF DR24 stats. Verdicts are KNOWN, CROWDED, ZTF_CONFIRMED, ZTF_FLAT or NO_ZTF.
- `deep_vet.py`: ZTF light curve plus same-night g/r colour slope during dips.
- `tap.py` now refuses to cache results of exactly 2,000 or 50,000 rows, because those are silent archive row caps (found when the UCD download came back truncated).

**Leads.** The top dimming lead (423817344029845632) is a real YSO dipper in ZTF, but it was already published (Lata+2021, NGC 281 V55). In both pools about 70% of leads turn out to be known or artefacts, matching the SNAD base rate. 423703952591102848 is an uncatalogued dipper near NGC 281, probably a YSO and so of low value.

**Track D (new, low competition).** DR4 `ap_xp_epoch` gives per-transit H-alpha EWs for 8,796 ultracool dwarfs. The sub-agent literature check found only validation examples (Heiter+2026, 6 sources) and no population study.
- The archive EWs are all zero (a DR4 known issue). We use the DPAC fix file and the DPAC OBMT time conversion.
- Pre-registered tests: D1 PASS (AUC 0.75) but mainly a brightness confound; D2 FAIL; D3 PASS. The 5-sigma tails are noise (emission 160 vs absorption 167), while |z| >= 10 gives 9 emission vs 0 absorption events.
- Positive controls recovered: LHS 2065 (a known flaring M9) and Heiter's new detection 6087055289459376256.
- Open events: 6105361848823945600 (PM*, 1 SIMBAD ref, 47 pc, EW -44 on 2016-03-04) and 6851924437285662592 (LM*, 3 refs).
- 6242819219114445696 is a known Upper Sco M6 with a disk (Esplin+2018), showing recurrent strong H-alpha (likely accretion).

## 2026-12-06, session 2: principles review, research round 2, pipeline v2

**Review.** I re-read `Gaia Discovery Project.txt` and the steering files, and audited the prototype against them (`docs/principles_audit.md`). The biggest gaps were Principle 1 (track B was not placed against prior searches), Principle 5 (no independent verification yet) and Principle 8 (no holdout and no ground-truth recovery test).

**Research round 2** (`docs/kb/01-research-round2.md`). The finding that most changes the plan: Tzanidakis et al. 2025 already searched 63M main-sequence FGK stars in ZTF for dippers. The open space for dimming events is therefore **giants, the southern sky (dec < -30) and 2014-2018**, and only Gaia DR4 covers all three. Other inputs:
- Anomaly-detection lessons: combine models, score per population, use active learning, test recovery on known objects.
- Verification channels: ASAS-SN (all-sky), NEOWISE/AllWISE (IR excess and IR brightening), and colour during the dip.
- Contaminants: RCB stars (WISE colours), YSOs, AGN, and Gaia spin-harmonic artefacts at 11.5-12.5 /d.

**Pipeline v2 changes**
- `score2.py`: model agreement, a population-stratified kNN score and a class-misfit score. The stratified score keeps rare-class AUC at 0.82 while removing the magnitude dependence (rho 0.15 -> 0.01). PASS.
- `review.py`: fixed the "uncatalogued" bug (pandas string NaN), flags spin-harmonic artefacts, and caps external calls per run.
- `dimming.py` v2: excludes AGN and galaxies (DSC probabilities, `vari_agn`) and applies parallax S/N > 3, RUWE < 1.4, no IPD multi-peak, G < 19 and the scan-angle filter. It adds chromaticity (BP/RP range ratio) and a giant flag.
- `recovery_test.py`: checks whether published dimmers (Gaia17bpp, Gaia21bcv, Gaia20ehk, and others) pass the cuts.
- `verify.py`, `wise.py`, `asassn.py`: independent ASAS-SN, NEOWISE and AllWISE checks. IRSA TAP and ASAS-SN were checked as reachable; the ZTF API is very slow from here and Gaia DataLink is still dropping connections.

**Operational lessons.** Queries got stuck on long retry loops, so default timeouts are now 180 s with 4 retries, and HTTP 400 (a bad query) fails fast. Old copies of processes were left running and duplicating load. Status checks now go through quick process listings.
