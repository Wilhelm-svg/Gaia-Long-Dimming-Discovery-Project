# Progress log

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
