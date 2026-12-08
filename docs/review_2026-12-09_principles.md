# Critical review against "Gaia Discovery Project.txt" (2026-12-09, after trials #1-#79)

Every number cites a trial in `docs/trial_log.md`. Purpose: decide what to keep, stop and change.

## 1. What we do well (keep)
| Practice | Evidence | Principle |
|---|---|---|
| Pre-registering rules and logging every trial, failures included | 79 trials; nine pre-registered validations failed and were reported as failures (#55 v1, #57, #61, #62a, #74a, #77, #78 V3 nominal, ...) | 5, 8 |
| Copying published physics | mass function recovered Gaia BH1-3 (#54); Shahaf AMRF recovers 84% of the 1,045 DR3 class-III stars in DR4 (#78) | 4 |
| Simple models | nothing more complex than least squares and a permutation test; the only ML ranker (URF, #41) was our weakest selector | user's simplicity principle |
| Targeted access instead of bulk | 3.66M DR4 orbits and 4.3M NssMasses rows local; server-side crossmatches; 2.7 GB total | 3 |
| New DR4 products first | astrometric orbits (#54), ASB1 (#75), multi-solution sources (#79): none existed in DR3 at this scale | 1 |

## 2. What we did wrong (change)
| Mistake | Evidence | Principle broken | Change |
|---|---|---|---|
| **Inventing our own selection rule when a published one existed** | our "M2 > M1" rule gave 184 "WD" candidates with the eccentricities of ordinary binaries (median 0.30, 8% circular) instead of known WD companions (0.11, 46%) (#77b). The published AMRF rule on the same data gives a WD-like population (#78) | 4: "not to reinvent existing scientific methods blindly" | Before any new channel, find the published selection for that class and run it first; our own variant only as a measured comparison |
| **Validating stars one at a time, never the population** | per-star tests (phase-locked RVs, permutation null, novelty) all passed the 184; only a population comparison with the published class caught them (#77b) | 5, 8 | Every list gets one population-level test against the published population of the class it claims, with a control big enough to discriminate (n = 21 could not, #77) |
| **Counting candidates as success** | lists were added up (27 is a subset of 582); 184 + 70 later downgraded | 5 | Report expected true positives (purity x count), not raw counts |
| **Our own code is the biggest error source** | at least 12 incidents: MJD offset (#58), DR3 periastron epoch (#61), J2000 positions (#64b), VizieR mirror (#49d), PIII units (#64b), stale cache (#64f), signed K (#64h), grvs_mag (#76), RUWE NaN (#76c), missing G_RVS rule (#55), wrong luminous rule branch (#57), NaN counted as False (#76c) | 5 | Root-cause fix: every new script prints, for each column it uses, the null fraction and range (`src/colcheck.py`), and stops when a column is > 50% null unexpectedly |
| **Too narrow lately** | ~25 of the last 30 trials are binaries | 9 | Keep one slot for a non-binary DR4 product per day |

## 3. What the yield numbers say (candidates per trial, honest purity)
| Channel | Candidates | Purity evidence | Status |
|---|---|---|---|
| DR4 AMRF class III (#78) | 9,487 not in Shahaf+2023 | recall 84%, specificity 96%, eccentricity WD-like; ~60% WD by mixture; of 370 with an independent SB1 solution, 73 show companion light and are removed (#78c) | **best channel** |
| DR4 multi-solution triples (#79) | 2,829 (~2,750 with no catalogued tertiary) | no scanning-law pile-ups; eclipsing-inner triples show the published coplanarity signature (43% vs 27% near edge-on, p 1.6e-29), SB1-inner control flat (#79c) | **second channel; also a population result (orbit alignment)** |
| NS-mass dark companions (#54-#63) | 582 (27 RV phase-locked) | e cannot test NS | keep |
| WD-mass M2 > M1 (#64) | 184 -> 22 twin-excluded | failed e test except twin-excluded | downgraded |
| Fading stars (#1-#47) | 48 tier A/B | 64% of the pool already known | stopped |

### Update after #78b-#84 (same evening)
| Channel | New | Validation that could have failed |
|---|---|---|
| AMRF WD companions, FGK hosts | 7,819 (6,992 with no DR3 orbit) | recall 84%, specificity 96%, WD-like e |
| AMRF WD companions, M-dwarf hosts | 335 | recall 40/40, specificity 19/19, e median 0.077 |
| AMRF NS candidates (El-Badry selection) | 111 | 17 El-Badry DR3 NS recovered; eccentric as published NS |
| Triples from two-solution sources | ~2,750 (72 in DPAC's multiple-orbit tables, 78 in MSC) | coplanarity signature, SB1 control flat |
| Long-period eclipsers with an independent orbit | 80 | edge-on inclinations 9/14 vs 19% |
| AMRF on ASB1 orbits | 0 (closed) | failed the eccentricity test, as pre-registered |
Running: high-velocity stars (#80, non-binary), spin-orbit synchronisation (#84, relationship between two products).
Lesson confirmed again: copying the published selection and adding one population test that can fail is what works.

## 4. Decisions
1. AMRF DR4 class III becomes the main catalogue; novelty (#78b) separates DR4-only orbits (no DR3 orbit, so in no DR3 list).
2. Triples (#79) are the breadth bet: a relationship between two independent Gaia measurements, new in DR4.
3. Root-cause tool `colcheck` for every new script.
4. Next non-binary slots: DR4 products unused so far (VariEclipsingBinary model parameters, OrbitalPoorlyConstrained, acceleration solutions), each starting with the published method for it.
