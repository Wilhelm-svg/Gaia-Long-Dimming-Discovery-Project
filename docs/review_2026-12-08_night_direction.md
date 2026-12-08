# Recap and direction, end of day 4 (2026-12-08, 22:30)

Every count was re-read from the result files by `scratch/_recap_audit.py` and `_recap_audit2.py`
(outputs `scratch/_recap_audit*.txt`), not copied from earlier docs.

## 1. Where we are
- 72 logged trials (#1-#72), ~10 of ~14 days left.
- Data touched: all 3,664,586 DR4 astrometric orbits (NssTwoBodyOrbit, local), 4,323,300 NssMasses rows,
  ~13,000 Gaia alert light curves (5,083 cached), DR4 vari_summary all-sky selections, ESP-HS whole sky,
  DR4 epoch RVs for ~6,000 stars, 63,211 DESI x Gaia, cross-checks in 10+ external surveys. 2.72 GB on disk.
- About 1,146 unique candidates, **0 confirmed new discoveries**. The one candidate confirmed by two
  independent spectrographs (3798169910636154368) was published by Zhao+2026 three days before us.

## 2. Recount: what the docs say vs what the files say
| Claim (discoveries.md) | Files | Verdict |
|---|---|---|
| WD-mass dark companions: 184 new, 22 twin-excluded | wd_dark_final: NEW 184, NEW & TWIN_EXCLUDED 22 | matches |
| WD FDR tier: 23 new | wdfdr_new_vet: 23 NEW, 1 twin-excluded | matches |
| NS-mass: "27 phase-locked; 582 astrometric-only" | dark28 (28) is a **subset** of ns_candidates_new (584) | ambiguous wording: 582 unique objects in total, 27 of them phase-locked. Not additive |
| dark28 / ns_new adjusted for Zhao+2026 and 2608.06453 | files still hold the 3 known ids; adjustment lives only in docs | fix: add a `known_ref` column |
| sdB: 140 (variability) + 58 (XP) | 3 ids in both lists | 195 unique, not 198 |
| Fading tiers A 26 / B 22 | candidates.md built 18:22, before the #70 ATLAS stability rule; ATLAS job died at 75/150 (no DONE), the `atlas2` re-score never ran | **tiers are stale**; 21 of 26 tier-A use ATLAS, and 19 of them have only 2 confirming instruments, so each drops to B if its ATLAS verdict is UNSTABLE |
| #73 ASB1 informativeness check | crashed on the 50,000-row cap; re-sliced, never re-run | relaunched 22:30 (`logs/asbratio3.out`) |

## 3. What works and what does not (yield per unit of effort)
Works: one physical formula (astrometric mass function) + a validated, published test (El-Badry RV
validation, Shahaf AMRF triple argument) + phase-locked RVs + permutation null + controls. Re-running a
validated test on a new population gave 184 candidates from ~100 lines of code (#64).
Does not: summary-statistic selection (fading), unsupervised ML ranking (#41), photometric mass proxies
(#53), new external-RV pipelines built before counting coverage (#66 LAMOST: 4/3,427).
Our own code caused every surprising result so far (time conversion, J2000, VizieR mirror, PIII units,
stale cache, signed K). Controls caught all of them.

## 4. The honest gap
We are good at producing candidates and weak at turning them into findings. Verification by
independent instruments is close to impossible for the dark-companion lists (APOGEE 0/582, LAMOST 4/3,427,
DESI 1/582). Meanwhile the DR4 dark-companion field is the obvious DR4 topic and the scoop risk grows each
week (Zhao+2026 already took our best object).

## 5. Direction (recommended)
Mostly depth, one bounded breadth bet:
1. **Truth fixes first** (hours): finish the ATLAS re-score or drop ATLAS from the tiers; one master
   catalogue with unique ids, channel membership and known-reference columns; coverage count of
   independent spectra (LAMOST LRS/MRS, DESI, APOGEE, GALAH, RAVE) for the 184 + 23 + 28 + 28.
2. **Measure purity, not only recall**: a false-"dark" rate from a negative-control population run
   through the exact pipeline, and a triple-contamination estimate from published AMRF work.
3. **Write up the dark-companion catalogue** (methods, controls, nulls, novelty checks) while it is new.
4. **One breadth bet, same physics**: #73, AstroSpectroSB1 (253k solutions not yet tested). It has a
   pre-registered informativeness check that can close it within an hour if DPAC's joint fit forces R ~ 1.
5. Fading track: no new work beyond the re-score.
6. ML: none needed yet. The only candidate use is ranking for follow-up, and it starts with a logistic
   regression baseline against a simple rule.
