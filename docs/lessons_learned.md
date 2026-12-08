# Lessons learned, days 1-3 (2026-12-08)

Updates `review_2026-12-07_retrospective.md` (trials #1-#43) with trials #44-#60. Every number points to
`docs/trial_log.md`. Each lesson is a rule we now follow.

## 1. Results so far
| Track | Best result | Status |
|---|---|---|
| Fading stars (alerts, #1-#43) | 6 tier-A leads (Gaia20dhm, Gaia20emj, Gaia23btd, Gaia19dpn, Gaia19bis, Gaia20bwc) | written up in `candidates.md`; no new work since day 2 |
| RV binaries (#44) | 5 new SB1 Keplerian orbits with no DR4 NSS solution (#44h) | done |
| Rare classifier classes (#49-#52) | 140 new hot-subdwarf candidates (67 composite); 8 WR candidates absent from the WR catalogue | done, need spectra |
| **Dark companions (#54-#63)** | **584 massive (1.3-2.2 Msun) dark-companion candidates; 28 whose Gaia RVs follow the astrometric orbit's phase, shape and dark-companion amplitude (permutation-tested, Bonferroni over 318); 0 ADS papers for any; 3798169910636154368 also confirmed by LAMOST and DESI** | strongest track; follow-up list in `followup_targets.md` |

## 2. What works (keep doing)
| Practice | Evidence |
|---|---|
| **One physical formula before any ML.** | The astrometric mass function f = (alpha/parallax)^3 / P^2, one line, recovered Gaia BH1-3 within 15% and 7 of DPAC's 26 DR4 black holes (#54b), and 34 of 50 El-Badry+2024 neutron-star systems (#54c). No model was trained. |
| Copying a validated published method, then adding one new observable | El-Badry+2024 RV validation -> #55; Shahaf+2019 triple argument -> #57; Price-Whelan's Joker linear trick -> #44h. Each worked on its first controls. |
| Positive controls and ordinary-object baselines in every test | Caught: missing G_RVS rule (#55 v1, controls 14/29), a validation design flaw (#57), weak GALEX test (#56 baseline scatter 0.44 mag). |
| Pre-registering thresholds, logging failures | 60 trials logged, including 6 failed validations; nothing is claimed that its own pre-registered test did not support. |
| Independent instruments decide | One DESI spectrum and three LAMOST nights did more than three Gaia-only checks (#58, #60). |
| Using two independent Gaia instruments against each other | With the right reference epoch, the astrometric orbit predicts the RV curve's phase and shape; 51/53 binaries and all 17 candidates match (abs(r) > 0.9, #61). That turns "RVs vary at the right period" into a near parameter-free test. |
| Targeted extraction instead of bulk download | 63,211 DESI stars x Gaia in 2 minutes through a server-side crossmatch (NOIRLab); DR4 NSS tables kept locally (5.9M rows). |
| Root-causing "outages" | DataLink (DR3 parameters), NOIRLab (missing anonymous token), CADC (moved domain), VizieR China-VO (http only), SIMBAD (different host name). None was really down. |

## 3. What did not work (stop doing)
| Problem | Cost | Rule now |
|---|---|---|
| **A 400-day time-conversion bug** (MJD - 54797 instead of MJD - 55197) in new code | A false 8-sigma "DESI contradiction"; the best candidate was demoted for a day (#58) | One tested conversion (`src/gaia_time.py`). A surprising cross-instrument mismatch is first checked for time and unit bugs (`candidate_checklist.md` #8). |
| Choosing a threshold after seeing the controls | 15 of 17 dark companions rest on the exploratory G_RVS <= 12.5 limit (#55) | Exploratory limits must be re-tested on fresh data (#59 does this). |
| Physics labels before the population test | "611 neutron stars" (#54b) became "584 massive compact companions" once the mass distribution showed no gap (#54c) | Population shape before class labels. |
| Validation rules that test the wrong branch of a model | #57's smallest-R rule failed on ordinary binaries | Write the validation from the physics of the control objects, not of the candidates. |
| Unsupervised anomaly scores as a gate | Gaia20dhm at the 67th weirdness percentile (#41) | ML ranks within a channel; it never removes objects alone. |
| Summary statistics as selection | 315/372 red-dwarf hits had no real fade (#37) | Summary statistics pre-select; epoch data decide. |
| Photometric proxies for mass | Photometric mass ratio did not predict massive companions (2.5% vs 2.6%, #53) | Drop proxies that fail their first baseline. |
| Process handling | Stopping a terminal left `bg.py` children running; a stale run nearly overwrote fresh results | Check and kill child PIDs; print per-item progress in long loops. |
| **Carrying a DR3 convention into DR4** (t_periastron reference epoch J2016.0; DR4 uses J2017.5) | #55's periastron comparison failed even for controls and was shelved as "unresolved" for a day | When a comparison fails for the controls too, scan the suspected constant (#61 found J2017.5 in one run). Every release-dependent constant lives in `gaia_time.py`. |
| Tests that cannot fail | #59 passed 113/113, but with K ~ 10 km/s and tolerance 14 km/s a random phase passes 98% of the time | Pre-register an informativeness requirement (chance agreement < 50%) next to the pass rate. |

## 3b. Day 4 (trials #64-#65): depth beat breadth, and our own code was again the main risk
| Finding | Evidence | Rule now |
|---|---|---|
| Re-running a validated test on an untested population is the cheapest yield we have | #62's phase-locked test on 2,159 WD-mass candidates: 345 survive the null, 197 new (#64), one new ~100-line file | Before a new channel, list which validated tests have not seen their full population |
| Deepening summary-statistic channels gives little | FGK dimmers: 804 more light curves added ~16 pool rows (#47b) | Spend compute on channels whose test has high purity |
| Three silent "no match" paths in one day, all ours | VizieR "Table or Catalog not found" parsed as empty; Shahaf PIII thresholded at 50 on a 0-1 column; SIMBAD matched J2017.5 positions against J2000 (5/6 UCD flare sources falsely "new") | Every novelty check gets a positive control from the same sample; units are read from data |
| ADS lags arXiv by days | Zhao+2026 (posted 12-05) had our best NS candidate | arXiv HTML id extraction is part of novelty |
| A cheap re-check of old lists after a fix | After the SIMBAD fix: sdB 140, NS 584, dark 28 stay new (0 now in SIMBAD) | Re-run old lists after any fix to a shared helper |

## 3c. Day 4 evening (trials #66-#71): what the last ten trials taught
| Finding | Evidence | Rule now |
|---|---|---|
| A test validated on one population can be blind on another | Phase-locked RV test on giants: 1,464 "dark" detections, because a faint MS companion next to a giant also gives ratio ~1 (#67 R) | Before re-using a test, write down what its observable is sensitive to in the new population; add the missing discriminator (#67b triple exclusion, control 0/18) |
| Count external coverage with one query before building a test | LAMOST: only 4/3,427 stars had >= 3 nights (#66) after the pipeline was built | One coverage count first |
| Speed fixes can change science results | ATLAS +-800 d requests changed 4/39 verdicts and saved 11% of images; the delay was the queue (#70) | Test a speed change on cached data against the old output before using it |
| A verdict must not depend on an arbitrary analysis choice | 3 ATLAS CONFIRMS flip when the baseline is cut to +-500 d (#70) | Stability re-test; unstable verdicts are not counted |
| Signed quantities in physical formulas | Signed K gave NaN companion masses for 9/23 (#64h); the earlier 184 had K > 0 only, so it went unseen | abs() where physics needs magnitudes; look at NaN counts in every output table |
| Novelty must include the DR4 papers and DPAC's own tables | Gaia BH10 (DPAC DR4 BH table, 2 papers) sat in our 59 "new" hot subdwarfs: the sdB check asked SIMBAD and 6 sdB catalogues, not the BH table (#71). 2 of 584 astrometric NS candidates are in a DR3 follow-up paper (#71) | Every list is checked against: SIMBAD (J2000), ADS full text, arXiv HTML ids, DPAC DR4 BH table |
| Fast alternatives can replace slow services if they pass the same null | NOIRLab NSC DR2: 3 s per star, null 4/230 (#69); tier A 20 -> 26 | When a service is slow, look for a survey covering the same sky and run the same null |
| Shell and tool failures are not data failures | Several "missing" output files today were a wedged terminal, not crashed scripts | Long work runs through `tools/bg.py` with logs; results are read from files, never from terminal echo |

## 3d. Day 4 night (trials #73-#76)
| Finding | Evidence | Rule now |
|---|---|---|
| Selecting on a noisy input biases that input | Stars picked for M2_dark > m1 have M_G-mass / DPAC m1 = 1.18, ordinary binaries 0.93 (#74c) | Every selection threshold on an estimated quantity gets a baseline from unselected objects, and a re-test at the estimate's upper bound (m1_upper) |
| A baseline turned a worry into evidence | Candidates sit 0.57 mag fainter at fixed colour than ordinary astrometric binaries (#74d): no companion light | Compare to an ordinary population, not to a model locus alone |
| Our twin-triple exclusion is stricter than Shahaf's | 9/21 Shahaf class III excluded by us, 3/52 non-III (#74a) | Report it as a conservative tier, not as the definition of "dark" |
| Column names do not carry across releases | DR4 `gaia_source.grvs_mag` is mostly empty; `all_source_rvs.external_apparent_grvs` is the G_RVS we used in #55 (#76 first run kept 2/4,465) | An implausibly empty selection is a bug until proven otherwise; print each cut's count |
| A population test from the literature caught what per-star tests missed | Known WD companions (1,159 Shahaf class III in DR4) are 46% circular; our 184 "new" are 8%, like ordinary binaries (#77b). Every per-star test (phase-locked RVs, null, novelty) had passed | Every candidate list gets one population-level comparison with the published population of the class it claims, with a control large enough to discriminate (n = 21 could not, #77) |
| Copy the published selection, then add one population test: the pattern that produced most candidates | AMRF on DR4 (#78, #78d) gave 8,154 new WD-companion candidates with recall 84% and WD-like eccentricities; El-Badry's mass cut (#83) gave 111 NS candidates with NS-like eccentricities; the same AMRF on ASB1 orbits failed its eccentricity test and was closed | Start every channel from the paper that defined the class; keep the list only if its population signature matches |
| Reproducing a known relationship is a cheap validation of a new data product | Spin-orbit synchronisation edge at 10-30 d reproduced with 455k DR4 binaries (#84); Lurie's 0.87 sub-synchronous peak not reproduced (#84b) | Before mining a new DR4 table for anomalies, reproduce one published result with it |
| Anomaly flags must beat the chance rate of their own bin | 132 SYNC_LONG flags occurred at exactly the shuffled rate (#84) | Every flag list is compared with a shuffle null before it is called anomalous |
| Service row caps hide in dense sky regions | HVS chunk 28 returned exactly 50,000 rows (#80); tap.query stops on this by design | Chunked scans split a capped chunk recursively instead of failing |
| DR4 RUWE is NaN for stars with an NSS orbit | 5,924/6,000 (#76c) | Never use RUWE as a feature for NSS stars; never let NaN count as False in a fraction |
| Re-using validated physics on a never-tested Gaia product is still the best yield | ASB1 (#75): 70 new from one script, 25 published candidates recovered blind; but #77b then showed the 70 are triple-like in eccentricity | Candidate yield is cheap; purity is the bottleneck. A channel counts only after its population test |

## 4. Where simple beat complex in our own work
- The one-line astrometric mass function matched DPAC's dedicated black-hole pipeline on 7 of their 26 systems and reproduced published masses within 15% (#54b).
- A linear least-squares grid (The Joker's trick) gave Keplerian orbits that matched DR3 on 3 of 4 controls (#44h) without MCMC.
- A fixed-period sinusoid/Keplerian with two linear parameters was enough to confirm 17 orbits from Gaia RVs (#55).
- RF "weirdness" (the only ML ranker we tried at scale) was the weakest selector we used (#41).
So far no task needed a model more complex than least squares. ML stays available for a problem where a
simple baseline has been measured first and found wanting.

## 5. Principles, re-graded
| # | Principle | Day 2 | Day 3 | Change |
|---|---|---|---|---|
| 1 | Unexplored first | B | A- | DR4 astrometric orbits are 6 days old; no public dark-companion triage of them exists. |
| 2 | Discovery probability | C | B+ | Moved effort to the track with the best yield per hour. |
| 3 | Resources | A | A | NOIRLab server-side crossmatch; local NSS tables. |
| 4 | Learn from others | B | A- | Every dark-companion step copies a published method. |
| 5 | Rigor | A- | B+ | Pre-registration held, but the time bug reached a written verdict before it was caught. |
| 6 | AI/ML | C | C | Deliberately: simple physics models beat the ML we tried. |
| 7 | Question assumptions | B | B+ | NS label rejected by our own population test. |
| 8 | Biases, look-elsewhere | B | B | 2-sigma robustness and baselines, but no formal FDR over the 584. |
| 9 | Curiosity | D | C+ | WR, sdB, BLAP, SB1 channels opened; fading leads paused. |
| 10 | Repetition | A | A- | Reusable modules; the time conversion was duplicated by hand (fixed). |
| 11 | Timeframe | B | B | Day 3 of ~14; one well-supported candidate and a ranked list of 17. |

## 6. Day 4 (2026-12-09): what worked, what did not
What worked: **host-class x DR4 orbit** channels with a physical population test. Take a published, well-defined
host catalogue (Gentile Fusillo WDs, Culpan hot subdwarfs, DR4 Cepheids), match it to the DR4 NSS orbits, and
ask whether the orbits look post-interaction (circular). WDs (#88c, median e 0.16 vs 0.33) and hot subdwarfs (#89b,
0.15 vs 0.26) passed; Cepheids (#90b) recovered 8 literature orbits at the right periods. Each gives hundreds of
first orbits for known objects in an hour.

What did not work:
- Small populations: cluster WD+MS orbits (8, #92) and compact-companion ellipsoidals with SB1 orbits (25, #91)
  are too few for a population test. Check n before building the test.
- DPAC derived fields without a sanity check: resolved-pair invisible-companion limits reach 5e5 Msun (#94).
  Look at the quantiles of any DPAC-derived quantity before selecting on it.
- Rule bugs caught by the output itself: #90 counted Pulsation rows as orbits. Always print solution types.
- Topics already covered in < 2 weeks: DR4 microlensing (DPAC paper + a BH paper), LSPs. A 5-minute arXiv search
  before each new channel saved hours.
- Tooling: a foreground command that outlives its timeout keeps running and blocks the shell; later commands queue
  behind it. Launch everything through `r.bat` (background) and keep foreground commands short.
