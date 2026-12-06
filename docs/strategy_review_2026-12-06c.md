# Strategy review 2026-12-06 (c): what works, what doesn't, what we change

Inputs:
- Our own evidence: `docs/trial_log.md` (#1-#27), `docs/vetting_log.md`, `docs/manual_alert_vetting.md`, the internal audit and strategy review (b).
- Three new research reports written this session:
  - `docs/kb/06-competition-update-2026-12-06.md` (who is working on what, since 2026-12-03)
  - `docs/kb/07-fading-event-physics.md` (how to tell RCB, CV low states, YSOs, LPVs, disc occultations and artefacts apart, applied to our three best leads)
  - `docs/kb/08-dimming-search-methods.md` (13 published dipper/fader searches read in full: what worked, how they vetted, what to copy)
- Re-read: the 11 principles, the steering files, `Machine Learning resources.txt` and `Astronomy Theory.txt`.

Every number below was measured from the cited file or script. The research reports' key claims about our leads were re-checked against raw data (`scratch/check_17akq.py` reproduces Gaia17akq's dRP/dG = 0.895 ± 0.031 and d(BP-RP)/dG = 0.28 ± 0.11 from the DR4 epoch photometry).

## 1. The one-paragraph verdict

The all-sky summary-statistic search (track B) works as an instrument but has a poor yield: roughly 1,800 hits, about 120 leads vetted, and one uncatalogued object (a probable YSO dipper of low value). The alert route has a much better yield: of 10 long-fading Gaia alerts checked by hand, 3 had no follow-up of any kind and 2 were uncertain, and the physics review turned one of them (Gaia17akq) into a credible disc/dust-occultation candidate. No one has published a population study of fading Gaia alerts. So the main line moves to **a systematic census of the fading alerts inside the DR4 window, measured with DR4 epoch photometry**, with the all-sky search kept as the secondary track.

## 2. What is working (keep)

| Item | Evidence |
|---|---|
| Pre-registration and an honest trial log | Failed tests stay failed (T1, T2, D2, I2, I3). Two definition errors in today's SkyMapper test were caught by unit tests and logged before any real data were compared (#27). |
| Testing our own filters on known objects and injections | Caught the parallax cut (0/5), the class veto, and the sign-invariant v4 branch (27% false positives on brightenings). |
| v5 directional rule | Injection recall 0.76 for >= 1 mag, 100-700 d dips, 1% false positives (#26a). **New today:** on real human-flagged alert dimmers it recovers 91/148 = 0.61, and 52/85 on the untouched test half, identical to v4 (#26b). Removing the bad branch cost nothing on real data. |
| Data hygiene before analysis | All-zero DR4 H-alpha EWs, OBMT time stamps, float-corrupted ids, row caps: all caught. |
| Small-data access with provenance | TAP queries per HEALPix pixel, ADQL cached next to every result. |
| Delegating focused literature/physics work to sub-agents, then checking their key numbers | kb/06-08 were produced in parallel; the Gaia17akq colour slope was reproduced independently. |

## 3. What is not working (fix, freeze or drop)

| Problem | Evidence | Action |
|---|---|---|
| **The all-sky search has a low yield per hour.** | ~1,800 hits in 80 pixels, 75% at abs(b) < 5, dominated by YSO dippers, EBs and LPVs; about 70% of vetted leads known or artefacts; 1 new low-value object. Published searches report the same: ~90% raw contamination (Tzanidakis+2025), 68% bogus (SNAD). | Keep as track 2. Do not scale it until the selection fix below is validated. |
| **skew > 1.2 misses slow fades by construction.** | A box dip covering more than ~24% of epochs cannot reach skew 1.2 (kb/08 §4, our derivation). 21 of the 25 v5 misses among quality-passing alerts have skew <= 1.2. | Queue v6: add the flux-asymmetry statistic M (Cody+2014; server-side proxy (mean - median)/std) as an OR branch, tuned on injections and the dev half only (section 6). |
| **No verification channel where our novelty gap is** (dec < -30, 2014-2018, G > 17). | ZTF starts in 2018 and stops at dec -30; ASAS-SN is too shallow; NEOWISE single exposures do not detect Gaia17akq. | **New: SkyMapper DR4** epoch photometry (public TAP, uvgriz to ~19-20 mag, epochs 2014-2021). Probe on Gaia17akq: 20 good epochs, including 2016-08 during the decline and 2019 after recovery. `src/skymapper.py`, validation pre-registered as #27. |
| **Gaia DataLink was the bottleneck.** | Down all day earlier (0/287). Back now but slow: 3 sources took 127 s; a 25-id request timed out at 90 s and crashed a run. | `lightcurves.fetch` now uses 10-id chunks and a 300 s timeout, and skips a failed chunk instead of aborting. |
| **Too many research and review documents, not enough candidates.** | Five self-reviews in two days (audit graded Principle 11 "D"). | This review replaces the need for another. The next document should be a candidate report. |
| **No version control.** | `git log`: "your current branch 'main' does not have any commits yet". Every file in the repo is untracked. The audit's silent bugs would have been easier to trace with history. | Recommend one initial commit with a `.gitignore` for `.venv/`, `data/`, `scratch/*.pdf`. Not done without the owner's go-ahead. |

## 4. What the industry tells us (kb/06, kb/07, kb/08)

**Competition.**
- No new DR4 papers appeared on arXiv between 2026-12-03 and the latest listing (Fri 2026-12-04); all 77 DR4 papers in the past-week listing are already in our list. Re-scan on Monday (`scratch/dr4_pastweek_scan.py`).
- **No population study of fading Gaia alerts exists.** The closest work assigns YSO probabilities to all alerts (Marton+2019) or predicts CVs among unclassified alerts (Mistry+2022). Hodgkin+2021 report that only about 25% of alerts to the end of 2019 were classified. In the alert index, 652 of the 798 fading-comment alerts inside the DR4 window are class `unknown`.
- None of our six named leads has a TNS classification or a mention in 97 searched full texts. New catalogue hits: Gaia18dhi is a SPICY Class II YSO candidate; Gaia19dss is a ZTF suspected variable.
- The nearest competitor in method is the Tzanidakis/Davenport group (ZTF dippers on main-sequence stars; Gaia17bpp and Gaia20ehk from alerts). They have not covered giants, the south below dec -30, or the 2014-2018 Gaia-only years.

**What has worked in published dimming searches.**
- Simple statistics plus visual vetting. Nobody used Bayesian Blocks, changepoint detection or GP residuals for detection.
- Copyable pieces: the M asymmetry index and Q/M classes (Cody+2014, used unchanged by the DR4 YSO module); ">= 3 points in the dip" and multi-band confirmation (Tzanidakis+2025); counting dips against humps about a continuum as a brightening veto (Schmidt 2019/2022); seasonal-median trend fits for slow fades (Petz & Kochanek 2025); an epoch-overdensity test for instrumental nights.
- A random forest on ~25 summary features reached 68% dipper recall with 22 labels and 86% with 40 (Hedges+2018). That is our ML step once we have 20-40 vetted positives; the DR4 classifier itself is XGBoost, but trees are equivalent at this scale (Semenikhin+2025) and RF is simpler.
- Class labels must be features, never vetoes: an ALeRCE label pre-selection cost Hu+2026 the prototype KH 15D. This matches our own Gaia17bpp lesson.

**Physics we can test with archival data (kb/07).**
- Dust in Gaia bands: for a G/K star, ISM dust gives dRP/dG ≈ 0.77 and d(BP-RP)/dG ≈ 0.52 (from DR4 GSP-Phot extinctions); grey occultation gives 1 and 0. Our earlier prior of A_BP/A_RP ~ 1.7-2 overstated the upper end: the measured ratio is 1.67.
- The most discriminating cheap tests: colour slope during the fade; CMD position (nova-likes sit near M_G 5.6, BP-RP 0.4, below the main sequence); the Tisserand+2020 WISE cut for RCB stars; H-alpha/UV excess for CVs; the NEOWISE/unWISE light curve through the event for disc occultations.

**Our three best leads, after the physics review:**

| Lead | Most consistent class | Evidence | Missing |
|---|---|---|---|
| **Gaia17akq** (dec -42, b -3.3) | **Disc or dust-cloud occultation** of a reddened G-type star (Teff 5530 K, M_G ≈ 3.5, 3.4 kpc) | One ~2.5-yr, 1.8-mag event with two minima, flat 2019-2023; fade chromatic but about half as red as ISM dust; no pre-event IR excess; RCB and CV disfavoured; no X-ray source | Second instrument during the event (SkyMapper has 2016-08 epochs); IR during the event (unWISE time-resolved coadds) |
| Gaia19apf | VY Scl nova-like low states | Repeated 1.8-3.5 mag low states returning to the same level; blue, M_G ≈ 4; ASAS-SN confirms the fade (diluted by a neighbour) | H-alpha (DR4 RP spectra) or a spectrum |
| Gaia19dss | VY Scl nova-like low state (already tentatively labelled so in VSX) | Grey 5-yr low state with full ZTF recovery in 2024-25; H-alpha excess in IPHAS and VPHAS+; 1.1 mag UV excess | A spectrum. Low novelty: the VSX label already says NL/VY: |

## 5. Decisions

1. **Main line: the fading-alert census** (`src/alert_census.py`). For every fading stellar alert inside the DR4 window: match to DR4, fetch DR4 epoch photometry, measure depth, duration, number of episodes, the M asymmetry and the colour slope against the source's own ISM expectation, and place it on the CMD. Triage into NO_DR4_FADE / SYMMETRIC_VAR / LONG_STATE / REPEATER / SINGLE_EVENT and GREY / PARTIAL / DUST_LIKE. Unit-tested on synthetic light curves (`tests/test_fades.py`).
   - Why: alerts are human-vetted, so the artefact cost that sinks the all-sky search is mostly gone; the population is large (hundreds), unclassified (~75-80% `unknown`) and unstudied as a population; DR4 epoch data are three days old.
   - Output: a census table (a publishable catalogue in itself, in the SNAD style with bogus/known/new fractions) and a short list for deep vetting.
2. **Verification: SkyMapper for the south, ZTF for the north**, both validated before use (#27). Then the kb/05 minimum evidence package for any claim: two instruments, colour behaviour, IR, crowding check, event-level novelty check, and the trial count.
3. **Deep-dive Gaia17akq first.** It is the only lead that fits the project's namesake class (Gaia17bpp-like occultation), and it sits exactly in the novelty gap.
4. **Track 2 (all-sky v5) waits for v6.** Pre-register v6 (M-asymmetry OR branch) with thresholds set on a fresh, larger injection set (at least 100 quiet light curves, up from 16) and the dev half; evaluate once on fresh-seed injections and the test half. The test half has now been read three times (V2, the v5 diagnostic, and v6), which the trial log must state.
5. **ML only when labels exist.** After the census gives 20-40 vetted examples per label, train a random forest on the census features (Hedges+2018 precedent). No deep models.
6. **Stop rule.** If the census plus deep vetting gives no candidate that survives the evidence package, report the census itself with measured yield fractions. That is still a result.

## 5b. First census pass (same day; `docs/census_results_2026-12-06.md`)

- 277 fading stellar alerts in the DR4 window; 88% have no class in the alert index.
- Triage: 159 REPEATER, 46 LONG_STATE, 40 SINGLE_EVENT, 26 SYMMETRIC_VAR, 6 NO_FADE_IN_LC; the triage agreed with manual vetting on 4/4 checked objects.
- Shortlist of 11 single events: 6 known (one, Gaia19aow, already in Tzanidakis+2025), 2 probably extragalactic, **3 open leads, each confirmed in two or more SkyMapper filters on the same night**: Gaia17akq (G-type, partially chromatic), **Gaia19dpn (isolated M dwarf at 566 pc, grey, one ~1-yr 1.8-mag event, flat for 9 yr otherwise)** and Gaia19bis (G-type, ISM-like dust event, not fully recovered).
- That is 3 open leads from 11 inspected (27%), against 1 low-value object from ~120 in the all-sky search. The pivot is supported by the yield.

## 6. Principle check (short)

| Principle | Status after today |
|---|---|
| 1 Unexplored first | Improved: the fading-alert population has no published population study (kb/06); Gaia17akq sits in the dec < -30, 2014-2018 gap. |
| 2 Max discovery probability | Improved: effort moves to the route that produced 3 unexplained events in 10 checks, from one that produced 1 low-value object in ~120. |
| 3 Realistic scale | Unchanged (good): ~171 light curves of ~25 kB each. |
| 4 Learn from others | Three new KB reports; the selection fix and the triage rules are copied from published methods (Cody+2014, Tzanidakis+2025, Hedges+2018). |
| 5 Rigour | SkyMapper channel validated before use; key sub-agent numbers re-measured. |
| 6 ML | Deferred by design until labels exist (RF, not deep learning). |
| 7 Question assumptions | The A_BP/A_RP prior was corrected; the skew cut's blind spot was derived rather than assumed. |
| 8 Biases/statistics | Test-half reuse is now counted; injection set to be enlarged from 16 curves. |
| 9 Curiosity | Gaia19epi's later fade (a known symbiotic X-ray binary) is logged as a follow-up opportunity. |
| 10 Automate | Census and SkyMapper check are reusable modules with tests. |
| 11 Timeframe | One main line, one secondary, one deep-dive. No new tracks. |
