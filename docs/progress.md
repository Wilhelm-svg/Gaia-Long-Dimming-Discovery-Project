# Progress log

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
