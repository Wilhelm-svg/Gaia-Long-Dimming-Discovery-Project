# Internal audit, 2026-12-06 (independent reviewer)

Scope: the project documents ('Gaia Discovery Project.txt', the steering files, the ML and astronomy reading lists), `docs/*.md`, `docs/kb/*.md`, `src/*.py`, and selected `results/`. I ran local Python checks against cached data only, with no network jobs. The check scripts are outside the repo (`%TEMP%\audit_chk*.py`), and every number below comes from them or from the logs cited.

**Bottom line.** After about 1,800 dimming hits, about 100,000 scored variables (73k training + 27k holdout), 1,454 EBs and 8,262 UCDs, the project has **no candidate**. The only uncatalogued astrophysical object is a probable YSO dipper (423703952591102848) of low value. The logging and pre-registration discipline is good and better than most amateur efforts. However, two silent bugs undermine the vetting numbers that the strategy rests on. The project also runs four tracks at once while none of them has an end-to-end validated pipeline.

---

## 0. Two defects found in this audit (fix before anything else)

### 0a. Source IDs are corrupted by float conversion, so Sesame/SIMBAD lookups silently fail
- Candidate CSVs store `dr3_source_id` as float64 because the column has NaNs. On disk the value is written as, for example, `6.026084758431974e+18`. A 19-digit Gaia ID cannot survive float64 (exact only to 2^53, about 9e15).
- `known_check.run()` and `vet_chain.main()` call `int(dr3_source_id)` and send that corrupted ID to Sesame. The lookup returns "Nothing found", which the pipeline treats as "not in SIMBAD".
- Measured from `data/cache/sesame/*.json` (the exact IDs that were queried):

| file | lookups with corrupted ID | found in SIMBAD (correct ID) | found in SIMBAD (corrupted ID) |
|---|---|---|---|
| dimming_review_pool_candidates | 41/60 | 5/19 | 0/41 |
| bright_n40_s12_candidates | 30/60 | 20/30 | 0/30 |
| mm_pool_joint_candidates | 26/40 | 10/14 | 0/26 |
| mm_pool_rv_high_candidates | 20/40 | 20/20 | 0/20 |

- **117 of 200 lookups were invalid. Across these four pools the hit rate was 55/83 (66%) for correct IDs and 0/117 for corrupted ones.** The two files where the column was int64 (rv_low, astro_high) are unaffected.
- Consequences:
  - The `vet` verdicts in `results/dimming_review_pool_candidates_vet.csv` and `results/bright_n40_s12_candidates_vet.csv` are wrong for the rows whose `vet` is not KNOWN. In the dimming pool that is 12 NO_ZTF, 6 CROWDED, 2 ZTF_CONFIRMED and 1 ZTF_FLAT.
  - Two of the five dimming "ZTF_CONFIRMED" leads (4293959907174202624, 4294135176191539968) were never really checked in SIMBAD.
  - The "about 70% known or artefact" base rate in `vetting_log.md` and `progress.md` is a **lower bound**.
  - 423703952591102848 was queried with its correct ID, so its "no SIMBAD entry with a Gaia id" status stands. Sesame is still a weak test (see §3).
- Side note: in the cached `dr3_neighbourhood` matches, the DR4 ID equals the DR3 ID for 347/353 sources (98.3%). Falling back to the DR4 ID is therefore acceptable, and the bug is purely the float conversion.

### 0b. The dimming pipeline end-to-end rejects the archetype it was designed to find
- `results/recovery_test.csv` only tests `dimming.py` cuts, which recover 5/5.
- `dim_select.py` then drops every source whose DR4 `best_class` is in `ORDINARY`, and also drops `in_vari_long_period_variable`.
- **Gaia17bpp is classed LPV and OGLE-LMC-ECL-11893 is classed ECL**, so both are removed before review. End-to-end recall on the in-window set is **3/5, not 5/5**, and the lost one is the project's namesake.
- This also explains why the review pool contains only **2 giants**. The v3 run has 323 giants among its 1,774 hits, but giants that vary are mostly classified LPV. The "giants in the gap" strategy (kb/01) is therefore not being executed. The review pool is NONE 29, S 15, YSO 15, RCB 1, with 13 flagged as star-forming fields.

---

## 1. Status per track and per tool

| Item | Status | Evidence | Scientifically useful output? |
|---|---|---|---|
| **A: latent-space novelty** (`score.py`, `score2.py`) | PARTLY | Rare-class AUC 0.82-0.84 (trial #3, #4, #6). This test is partly circular: rare means low density (acknowledged in the devil's-advocate review). Top 15: 14 known. Vetting of 60 leads: 42 KNOWN (mostly VSX), 2 rejected as BP/RP contamination, 1 inconclusive (190305847655407872, which ASAS-SN does not support: p = 0.72/0.88). | No. One useful by-product: the BP/RP-contamination real-bogus rule. |
| **A+: multimodal** (`score_mm.py`) | PARTLY / NOT USEFUL YET | T1 **FAIL** 0.623; T2 **FAIL** 0.612; T1' PASS 0.889, but T1' was chosen after the per-bit diagnostic on the training data and is circular (DPAC fitted SB orbits from the same RVs). T3 PASS 0.774 (circular as in A). Pools are too big to vet: rv_high 1,412, astro_high 2,735. rv_low 81, of which 64 ECL; Sesame finds 32/40 known (23 EB*). | No. The RV z-score is calibrated (robust SD 1.004 / 1.021), but nothing shows it finds new physics. |
| **B: dimming** (`dimming.py`, `dim_select.py`) | PARTLY | v2 recall 0/5 (good catch). v3 5/5 tuned on test (acknowledged), **3/5 end-to-end (§0b)**. 1,774 hits in 80 pixels (2.6% of sky), 75% at abs(b) < 5. Pool of 60: 29 KNOWN, 15 NO_ZTF, 8 CROWDED, 5 ZTF_CONFIRMED, 3 ZTF_FLAT (with §0a errors). Real dippers found: 423817344029845632 (known, Lata+2021 V55) and 423703952591102848 (uncatalogued, probably YSO). | Marginal. One new low-value YSO dipper, plus a characterisation note on a known PMS star (2.6 mag event in 2025). |
| **C: RV-deficit EBs** (`eb_rv.py`) | NOT WORKING (as a discovery engine) | 1,269 usable EBs. **2 flagged, both known contact binaries** (589144993319723520, VSX 89339, vbroad 189 km/s; 984455913547030656, VSX 631273). S1 PASS is close to automatic: EBs with SB orbits are by construction those with measurable RV amplitude. Untested assumptions: M_tot = 1.5, q = 0.5, and no check for the factor-2 period ambiguity in EB periods. | No. **Kill.** |
| **D: UCD epoch H-alpha** (`fetch_ucd.py`, `ucd_halpha.py`, `ucd_vet.py`, `ucd_d4.py`) | PARTLY | Strong data hygiene: the all-zero archive EWs were caught, and the DPAC fix and OBMT conversion were applied. D1 PASS 0.747, but this is mostly a brightness confound (0.53-0.64 within RP bins). **D2 FAIL 0/6.** D3 PASS. The 5-sigma tails are pure noise (160 emission vs 167 absorption). At z <= -10: 9 events from 4 sources: LHS 2065 / LP 666-9 (known flare star, positive control); 6 events from 6242819219114445696 (known Upper Sco disk star, Esplin+2018: accretion, not novel); 6105361848823945600 (EW -44 Å but G flat, +0.027 mag, and BP fainter: physically odd for a flare, artefact not excluded); 6851924437285662592 (BP 2.3 mag fainter, flat G: artefact-like). **D4 never ran to completion** (no `results/ucd_d4_events.csv`; DataLink). | No discovery. At most a methods note ("Gaia epoch H-alpha is sensitive only to events with abs(z) >= 10"). |
| **vet_chain.py** | PARTLY | The architecture is right (cheap to expensive). Defects: (1) the ID bug of §0a; (2) `results/*_vet.csv` were written at 12:30-12:31, before the plain-`*` fix at 12:38, and were never regenerated; (3) "ZTF_CONFIRMED" only means `magrms > 3 x medmagerr`, i.e. *variable*, not a *dimming* confirmation, and the false-positive rate on constant stars was never tested; (4) KNOWN means "has any SIMBAD otype other than `*`/`**`", so PM*, LM*, BD*, Em*, IR or a VSX hit all make a lead KNOWN, which conflates "object catalogued" with "phenomenon known" (§3). | It produced the 5 ZTF_CONFIRMED leads, one of them real. |
| **deep_vet.py** | PARTLY | The ZTF light-curve part works (it gave the NGC 281 dipper analysis, dg/dr 1.25). **The VizieR all-catalogue step failed in 8/8 JSONs** (`vizier_error` in every file in `results/deep/`). The vetting log already knows the cone times out (504), yet the step was never replaced. | Yes: the ZTF part did the decisive vetting of 423817344029845632. |
| **xverify.py** | PARTLY | ZTF DR24 object stats via IRSA TAP work and are fast. The PS1 part is untested on any lead in the logs. The docstring is confused about above/below mean. There is no validation of the "variable" rule. | Feeds vet_chain. |
| **known_check.py / novelty.sesame()** | PARTLY (validated on 1 positive only) | One positive control (423817344029845632 resolves to V*). No negative control, no ID round-trip assertion (hence §0a), and it is blind to SIMBAD objects without a Gaia DR3 identifier (older or cluster-paper entries, and every source whose DR3 ID differs). `novelty._vsx()` takes `objs[0]` within 5" with no nearest-object sort and no magnitude check, although the devil's-advocate review (4f) asked for both. In the Galactic plane, where 75% of B hits sit, that risks false KNOWN through a neighbour variable. | Necessary while SIMBAD TAP is down, but each verdict carries uncertainty. |

**Has anything scientifically useful come out?** Not as a discovery. The useful outputs are methodological:
- the recovery test that exposed the v2 filter (0/5);
- the BP/RP-contamination real-bogus rule;
- the detection of the DR4 H-alpha known issue and its fix;
- the empirical null-tail FDR for epoch H-alpha.

The only uncatalogued astrophysical object is 423703952591102848 (probable YSO dipper).

---

## 2. Wasted effort

1. **Four tracks in parallel, none finished.**
   - C added nothing and should be killed.
   - D was opened after B's vetting bottleneck rather than after B was finished.
   - A+ produced about 4,150 pool members (1,412 rv_high + 2,735 astro_high) that are too many to vet.
   - Principle 11 says to be "exceptionally selective". The record shows the opposite.
2. **Redundant or superseded scripts in `src/`.** Import analysis shows these are entry points nobody else imports, and their roles overlap:
   - Scoring: `score.py` -> `score2.py` -> `score_mm.py` (three generations; only the last one is maintained).
   - Verification: `verify.py`, `vet_one.py`, `review.py`, `vet_chain.py`, `deep_vet.py`, `xverify.py`, `dip_search.py` (seven scripts for one job; only `vet_chain` and `deep_vet` are current).
   - ZTF access: `ztf.py` (slow light-curve API), `xverify.ztf_stats`, `deep_vet.ztf_lc` (three paths).
   - One-offs: `assemble.py`, `competition.py`, `fetch_latent.py` (one-off, done). Keep the results and move the scripts out of `src/`.
   - Track C: `eb_rv.py` (kill).
3. **`scratch/` holds 257 files** (44 .py, 193 .txt). The real tests (`scratch/test_novelty.py`, `test_sesame.py`, `test_asassn.py`, `test_lc.py`) sit among the clutter and are not run as regression tests. There is no `tests/` directory, so the golden rule "write tests that reproduce bugs" is not met (§0a would have been caught by a one-line round-trip test).
4. **Stale outputs.** The `*_vet.csv` and `*_sesame.csv` files reflect older rules and the ID bug, but the logs quote them as current.
5. **Over-built vs under-built.**
   - Over-built: multimodal pools, the competition map, and repeated principle audits. `principles_audit.md`, `direction_review`, the devil's-advocate review and now this audit are four self-reviews in roughly two days.
   - Under-built: end-to-end tests, ID hygiene, an independent validation set, and a southern-sky verification channel.
6. **Manual vetting while SIMBAD was down** (`manual_vetting_results.md`) cost time and was superseded within hours by Sesame. That is acceptable once, but do not repeat it.

---

## 3. Methodological weaknesses

**Validation**
- *Tuned on test.* B v3 thresholds were tuned on the 5 in-window recovery objects (acknowledged), and there is **no fresh validation set and no injection-recovery for any track**. kb/01 and principles_audit both list injection tests as required, and none was built.
- *End-to-end vs stage testing.* The recovery test covers one stage. `dim_select` silently removes 2 of the 5 (§0b). Every recall test must run the full chain, from query through select and vet.
- *Circular tests.* A and A+ T3 (rare is low density) and T1' (SB orbits come from the same RVs) are plumbing checks. C's S1 is close to automatic. None of these shows that a pipeline finds *unknown* objects. The logs mostly say so, but `progress.md` still reports "PASS" without that caveat.
- *Post-hoc test choice.* T1' was defined after a training-set diagnostic that showed the spectroscopic bit at 0.897. The holdout pass is genuine but only confirms what was already seen. The NSS bit order (0 astrometric, 1 spectroscopic, ...) is **still an unverified assumption** (trial #11a), and both `score_mm.py` T1' and `eb_rv.py` S1 depend on it.

**Novelty and "known" status**
- *Sesame by Gaia ID* finds only SIMBAD objects that carry a Gaia DR3 identifier. Cluster-variability papers (exactly the Lata+2021 case) are often in VizieR only. A miss is "unknown to this check", not "new".
- *Plain `*`* is treated as not-known, which is right, but the reverse error is not handled: PM*, LM*, BD*, Em*, Or* and V* are all KNOWN, so any star that SIMBAD lists becomes uninteresting. For track B the question is whether **the dimming event** is known, not whether the star is. A known Em* star with an unreported 2-mag, 300-day dimming is a result. Sesame otypes in the cache: EB* 31, Mi* 18, `*` 12, LP* 10, Em* 6, PM* 5, ...
- *VSX 5" first match* has no magnitude check, in plane fields. The result is possible false KNOWN.
- Candidates in star-forming regions need cluster-catalogue checks. This lesson is logged but not automated (`deep_vet` VizieR fails 8/8).

**Selection effects in B**
- 75% of hits are at abs(b) < 5, and 56% are in 4 pixels. Crowding, extinction and blends dominate.
- The 3"/G+1 crowding cut does not match the BP/RP window (3.5" x 2.1"), so chroma is unreliable in crowded fields.
- The giant flag uses raw parallax with no zero-point and no extinction correction. 1,131/1,774 hits have plx_snr < 5 and 193 have parallax <= 0, so "giant" is unreliable exactly where the targets are (distant, reddened). Extinction pushes giants towards fainter M_G, so they are missed, and reddening pushes hot dwarfs past BP-RP > 0.8.
- **The verification gap collides with the novelty gap.** The chosen gap (dec < -30, 2014-2018) is the region where ZTF cannot verify (NO_ZTF 15/60). ASAS-SN covers only bright stars (Gaia17bpp is not in V3). No southern verification channel was set up for faint stars: NEOWISE works and is barely used for B, and the Gaia epoch BP/RP light curves depend on DataLink.

**Track D statistics**
- The "absorption tail is unphysical" null is only approximately right. For strong emitters (for example 6242819219114445696, median EW -6 Å), a drop in activity gives a positive z that is real, so the null is contaminated.
- A single s0 is used across all RP magnitudes, while noise depends on RP. The per-bin calibration table is printed but is not used to rescale.
- The OBMT-to-TCB conversion was not checked against an independent timestamp. The photometry at the same `transit_id` would give one, and D2's 0/6 could partly be a timing problem.
- The z <= -10 list (9 events) was compiled after the pre-registration, so it is a post-hoc slice.

**Look-elsewhere**
- The trial log counts configurations (good), but no candidate list carries an FDR or expected-false-count estimate, except D's null-tail estimate.
- Top-of-ranking leads are treated as interesting without re-measurement in most cases, although the winner's curse is acknowledged.

**Record keeping**
- The trial log is out of order (#5 after #16, #19 after #21). D4 (#21) is "pending" with no outcome entry.
- `direction_review` says "end of day 1", while the project is at about day 5. Dates and days are hard to reconcile.

---

## 4. Principle scorecard

| Principle | Grade | One line |
|---|---|---|
| 1 Unexplored first | B | Good gap analysis (Tzanidakis+2025 forced B into giants, the south and pre-ZTF years; D is a DR4-only product). However, §0b means the giant gap is filtered out in practice. |
| 2 Max discovery probability | C | The direction scoring table exists, but effort went to 4 tracks, and the highest-yield step (vetting a short, correct list) is still broken. |
| 3 Realistic scale | A | About 107 MB of cache, indexed HEALPix queries, ADQL provenance, and row-cap detection in `tap.py`. Exemplary. |
| 4 Learn from others | B+ | Solid kb notes with links; SNAD base rates, El-Badry and Huijse used correctly. The ATLAS, VVV and NEOWISE verification paths that earlier work used are not set up. |
| 5 Rigour / verification | C | Honest verdicts (REJECTED/INCONCLUSIVE). However, verification tools carry silent errors (ID bug, VizieR 8/8 fail, stale vet files), and "ZTF_CONFIRMED" overstates what was checked. |
| 6 Exploit ML | C+ | Simple kNN/IsoForest, used correctly. But the ML tracks (A/A+) produced nothing vettable, and the useful results came from cuts and vetting, as the devil's-advocate review predicted. No active learning or labelled real-bogus model yet. Neither is needed now. |
| 7 Question assumptions | B | The recovery test caught the parallax cut, and the all-zero EWs were caught. Untested assumptions remain: the NSS bit order, the class veto in `dim_select`, Kepler masses in C, and the Sesame ID equality. |
| 8 Biases / statistics | C+ | Pre-registration, holdout and trial log are good. There is no injection-recovery, tuning on test, no end-to-end recall, post-hoc slices in D, and an unquantified plane selection effect. |
| 9 Curiosity | B | Unexpected objects are logged (the NGC 281 2025 event). |
| 10 Automate / remove repetition | B- | Caching and chains are good. Seven verification scripts and 257 scratch files are the opposite of "solve once". |
| 11 Two-week timeframe | D | About 5 days in, zero candidates, 4 open tracks, and the primary track not validated end-to-end. |
| GR1 Think before coding | B | Assumptions are usually stated. Some (ID equality, class veto) are not tested. |
| GR2 Simplicity | C+ | Each file is small, but the system has too many parallel parts. |
| GR3 Surgical changes | B | Changes are logged and traceable. |
| GR4 Goal-driven / verified | C | Success criteria are pre-registered, but there are no regression tests, and old outputs are quoted as current. |
| GR5 Root cause | B | Good root-cause work (sampling, row caps, EW zeros). The ID bug was missed because only one positive case was tested. |
| GR6 Small increments | B- | Increments are small, but many are open at once. |
| GR7 Industry standards | C | No test suite, and 64-bit IDs are handled as floats, a classic data-engineering failure. |
| GR8 Playbooks | B | `candidate_checklist.md` and the vetting chain exist. |
| GR9 Karpathy | B- | The binned-median baseline beat the GBM choice (good). But "become one with the data" was skipped on the final candidate tables (dtype). |
| GR10 Windows / "DONE" | A | Compliant. |

---

## 5. The 8 most important changes (ranked by impact per unit of effort)

1. **Fix the ID bug and regenerate vetting.** About 30 minutes.
   - Read every ID column as `Int64` or `str`: `pd.read_csv(..., dtype={"source_id": "int64", "dr3_source_id": "Int64"})`, and write CSVs with nullable ints.
   - Add an assertion in `known_check.run` and `vet_chain.main`: `str(id_used)` must be a 15-19 digit integer equal to the parquet value.
   - Re-run `known_check.py` and `vet_chain.py` on all six pools and replace the stale `*_vet.csv` / `*_sesame.csv`.
   - Update the base-rate claim in `vetting_log.md` / `progress.md`.
   - Add `tests/test_ids.py` (round-trip) and move the four `scratch/test_*.py` files into `tests/`.
2. **Fix `dim_select.py` so it stops vetoing whole classes.** 1-2 hours.
   - Keep LPV and ECL when the long-event branch fires (`g_abbe < 0.05 & g_range > 1`), or when the DR4 period is longer than about half the baseline or absent.
   - Make `recovery_test.py` run *query -> dimming -> dim_select*, and report end-to-end recall. The target is the namesake object (Gaia17bpp) in the pool.
3. **Build one independent, pre-registered validation set for B before any more tuning.** Half a day.
   - Use Gaia Science Alerts inside the DR4 window whose alert comments describe long fading or dimming (`gaiadr4.science_alerts` is already queried; see `data/cache/alerts_dimming_review_pool.*`), plus published dippers not used for tuning (the 81 new Tzanidakis+2025 dippers, Hu+2026).
   - Freeze the v3 cuts, write the expected recall first, then measure.
   - Optional and cheaper than injection into summary statistics: inject box/ramp dips into cached constant-star epoch light curves (`data/lc/`), recompute skew/Abbe/range, and see whether they pass.
4. **Make "known" phenomenon-level and two-sided.** Half a day.
   - Split the verdict into KNOWN_VARIABLE (a SIMBAD variable otype, or VSX nearest within 5" with abs(dmag) < 1.5) and CATALOGUED_STAR (`*`, PM*, LM*, BD*, Em*, IR, and similar, which stay in vetting).
   - For survivors, replace `deep_vet`'s failing all-catalogue VizieR cone with per-catalogue `asu-tsv` queries (the method that works per `vetting_log`), covering YSO and cluster-variable catalogues.
   - Retry a SIMBAD cone (TAP) when available.
   - Rename ZTF_CONFIRMED to ZTF_VARIABLE, and require ZTF faint-state evidence (`n_faint_3sig`/`consec_faint_3sig`) for "dimming seen".
5. **Kill C and freeze A/A+.** 15 minutes.
   - Archive `eb_rv.py`, `score.py`, `score2.py`, `review.py`, `verify.py`, `vet_one.py`, `ztf.py`, `assemble.py`, `fetch_latent.py` and `dip_search.py` into `src/archive/` with a README of what each produced.
   - Do not vet the rv_high (1,412) or astro_high (2,735) pools.
   - Keep `score_mm.py`'s BP/RP-contamination rule and port it into `dim_select.py`.
6. **Set up a southern / faint verification channel for B.** Half a day.
   - NEOWISE W1/W2 epoch light curves (IRSA TAP works) for every NO_ZTF lead, checking for IR brightening or dimming at the Gaia event epoch.
   - ASAS-SN V3 for G < ~17.
   - Gaia's own BP vs RP epoch depth ratio (chromaticity) when DataLink allows 10-ID chunks (it worked for ucd_vet).
   - Without this, the novelty gap (dec < -30) is the region where no lead can be confirmed.
7. **Scale B only after 1-3 pass.** Run the fixed pipeline on about 300-600 pixels (10-20% of the sky) instead of 80. It is server-side and cheap, and it gives a real giant and south sample to vet. Report expected false counts from the validation recall and the null rate.
8. **Time-box D to half a day, then freeze.**
   - Validate the OBMT-to-TCB conversion against epoch photometry times at the same `transit_id`.
   - Run D4 with 10-ID DataLink chunks once. Record the outcome in `trial_log.md` (#21).
   - Write a 1-2 page methods note covering the DPAC fix, s0, the null-tail FDR, the positive controls and the 4 sources at abs(z) >= 10. Make no discovery claim.

### Recommended focus for the next 3-4 days

| Day | Work | Exit criterion |
|---|---|---|
| 1 (AM) | Changes 1, 2 and 5. Regenerate vetting. | Correct `*_vet.csv`; end-to-end recall reported; Gaia17bpp in pool. |
| 1 (PM) - 2 | Change 3 (fresh validation set, pre-registered) and change 4. | A recall number with a confidence interval on objects never used for tuning. |
| 2 - 3 | Changes 6 and 7. Run B over 300-600 pixels and vet with the fixed chain. Deep-vet the top 10-20 survivors (NEOWISE, ASAS-SN, chromaticity, per-catalogue VizieR, ADS name search). | Each survivor gets a verdict under `candidate_checklist.md`. |
| 4 | Write up. Either "N candidate long-dimming events in giants or the southern sky, with these checks", or a documented null result with measured recall. Do change 8 (D note) only if time remains. | A deliverable a referee could check. |

**Stop rule.** Do not open a new track before B has a measured end-to-end recall on independent objects and one fully vetted survivor list. If the fixed pipeline over about 500 pixels yields zero survivors, that is the result, and it should be reported as one.
