# Strategy review 2026-12-06 (b): what works, what doesn't, what we change

Inputs:
- Our own evidence: `docs/trial_log.md` and `docs/vetting_log.md`.
- An independent audit: `docs/internal_audit_2026-12-06.md`.
- Three research reports:
  - `docs/kb/03-dr4-landscape.md` (competition)
  - `docs/kb/04-trackD-ucd-halpha-science.md` (track D physics and methods)
  - `docs/kb/05-what-works-anomaly-discovery.md` (what has worked elsewhere)
- Re-read: `Gaia Discovery Project.txt` (11 principles), the four steering files, `Machine Learning resources.txt` and `Astronomy Theory.txt`.

## 1. What is working (keep)

| Item | Evidence |
|---|---|
| Small-data access: indexed HEALPix queries, cache with ADQL provenance, row-cap guard | 481 cached queries, 302 MB total. The row-cap guard caught a silent 50,000-row truncation. |
| Testing our own filters on known objects | Caught the parallax cut (v2 recall 0/5) and the class veto (audit). |
| Data-hygiene checks before analysis | Caught the all-zero DR4 H-alpha EWs and the wrong time stamps (DR4 known issues). |
| Cheap-to-expensive vetting chain | 120 leads triaged automatically. ZTF DR24 statistics confirmed the one real dipper. |
| BP/RP-contamination real-bogus rule | Removed the top two track-A leads, with a documented mechanism (Riello+2021 window sizes). |
| Pre-registration and an honest trial log | Failed tests stay failed (T1, T2, D2). |
| ZTF light curve plus g/r colour slope | Identified 423817344029845632 as a dust dipper (dg/dr 1.25). |

## 2. What is not working (fix, freeze or kill)

| Problem | Evidence | Action |
|---|---|---|
| **Silent ID corruption.** Float64 ids broke SIMBAD lookups. | 41/54 ids wrong; 0/117 lookups with corrupted ids found anything. | **Fixed** at the source. Ids now come from the exact parquet cache. Regression test in `tests/`. |
| **The dimming selection dropped its own archetype.** | Class veto removed Gaia17bpp (LPV) and OGLE-LMC-ECL-11893 (ECL). | **Fixed** (`class_keep`). Recovery test is now end-to-end. |
| "Known" decided per object, not per phenomenon | Any SIMBAD type killed a lead. | **Fixed.** KNOWN_VAR vs known_obj. |
| No independent validation of track B | Cuts were tuned on the 5 test objects. | **V1 pre-registered:** 148 human-flagged fading Gaia alerts (trial_log #23). |
| Too many tracks, none finished | A, A+, B, C, D all open; Principle 11 graded D. | **C killed. A/A+ frozen. D frozen** until DataLink works. **B is the focus.** |
| Code sprawl | 3 scoring generations, 7 verification scripts, 257 scratch files. | 9 modules moved to `src/archive/` with a README. |
| External service failures | SIMBAD down (Sesame workaround). DataLink fully down today (0/287 light curves). VizieR all-catalogue cone fails 8/8. | Design around TAP-only data. Use per-catalogue VizieR queries. Retry DataLink later. |
| No southern verification channel | The novelty gap (dec < -30) is exactly where ZTF is blind. | NEOWISE (IRSA TAP) and ASAS-SN V3 for NO_ZTF leads. |

## 3. What the industry tells us

**Competition (kb/03).** About 74 DPAC DR4 papers and about 15 outside papers have appeared in 48 hours.
- **Crowded, avoid:** black holes/neutron stars, exoplanets/substellar companions (4 orbit-fitting codes ready on day one), microlensing (Warsaw group), streams/clusters, binary statistics, classical pulsators.
- **Empty or near-empty:**
  - RV-variable stars without a binary solution (8.6M variable, 1.4M with solutions).
  - OA outlier ranking (139M).
  - Variability-induced movers (about 4,100).
  - Source-environment "extended" flag (7.3M).
  - Residual images beyond DPAC's 373.
  - `vari_short_timescale` (no paper found).
  - Revisiting 2014-2020 science alerts with DR4 data.
  - Epoch H-alpha beyond UCDs.
  - Crowded-field epoch photometry.
- **Direct invitation:** the DPAC transit paper (arXiv:2612.03385, §6.4) invites community dimming statistics. That is track B's territory.

**What has worked elsewhere (kb/05).**
- Base rates: SNAD found 68% bogus, 24% known and 8% new among 277 outliers. Our rate is in line.
- Active learning (PineForest/AAD, `coniferest`, about 200-400 labels) roughly doubles hits per inspection over a static isolation forest.
- A real-bogus score as a feature cut artefacts from 27 to 3 per 100. Random forest, XGBoost and CatBoost were equal (AUC 0.93-0.95), so the simple model is enough.
- Every published dimmer (Gaia17bpp, VVV-WIT-08, ASASSN-21qj) needed **at least two instruments, colour behaviour in the dip, an SED and a long-baseline uniqueness check**. That is our minimum evidence package.
- Expected yield: about 300-400 inspections should give about 5-30 objects new to catalogues and 0-2 truly unusual ones.

**Track D physics (kb/04).**
- Our 9 events at |z| >= 10 per 281k epochs is about 1,000 times below the published M7-M9 flare duty cycle (about 3%; Hilton+2010).
- Gaia epoch H-alpha only sees extreme events. It is a methods note, not a discovery engine, unless it is combined with simultaneous photometry (needs DataLink).

## 4. Decisions (in order)

1. **Track B is the main line.** It has a clear gap (giants, the south, 2014-2018), an explicit DPAC invitation and a known evidence package.
   - Run V1 (independent recall) before anything else.
   - Then scale from 80 to about 400 sky pixels, vet with the fixed chain, and deep-vet the top 10-20.
2. **Adopt the simplest proven ML improvements.** Only after B has a vetted list:
   - Random-forest real-bogus score from our own labelled leads (KNOWN/CROWDED/BPRP_ONLY vs real) as a ranking feature.
   - PineForest-style active learning if inspection becomes the bottleneck.
   - No new deep models.
3. **Evidence package for any claim:** two instruments, dip colour (Gaia BP/RP ratio and/or ZTF g/r), IR (AllWISE/NEOWISE), crowding check, catalogue check at the event level, and an expected false count.
4. **Park, don't open:** the RV-variable-without-orbit search and alert revisits are the best next tracks once B has a result. The alert list we just built for V1 is directly reusable for the revisit.
5. **Stop rule:** if about 400 pixels give no survivor, report the null result with measured recall. That is still a result.
