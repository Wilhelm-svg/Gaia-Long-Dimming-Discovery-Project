# Fading-alert census: first results (2026-12-06)

Code: `src/alert_census.py` (selection, matching, features, triage), `src/shortlist.py` (second stage). Data: `results/alert_census.csv` (277 rows), `results/census_shortlist.csv` (11 rows). Rules are unit-tested in `tests/test_fades.py` (18 tests).

## Population

- Gaia Science Alerts dated 2014-07-25 to 2020-01-20 whose comment says fade/dim/dip/decline/drop/decrease, AlertMag - HistoricMag >= 0.5, and no extragalactic word in the comment or class: **277**. All 277 have a DR4 source within 1".
- Alert class: 245 `unknown`, 32 YSO, 3 CV, 1 RCrB, 1 LBV, 1 dM, 1 star. That is, 88% of this population has no class in the alert index.

## Triage (G band, alert light curve 2014 to end of mission)

| Label | Count | Meaning |
|---|---|---|
| REPEATER | 159 | Two or more faint episodes separated by a return to near baseline |
| LONG_STATE | 46 | Faint at a light-curve edge or for most of the time; needs a pre-Gaia baseline |
| SINGLE_EVENT | 40 | One fade from a stable level, then recovery |
| SYMMETRIC_VAR | 26 | Varies both ways about its median (Cody+2014 asymmetry abs(M) <= 0.25) |
| NO_FADE_IN_LC | 6 | Fewer than 3 epochs 0.5 mag below baseline |

The first run labelled 169 REPEATER because noise around the faint threshold split single events; the episode rule now requires a return to within 0.2 mag of baseline (test `test_noise_at_the_threshold_does_not_make_a_repeater`). The counts above are after that fix.

**Sanity check against manual vetting.** Gaia17akq → SINGLE_EVENT (expected one event); Gaia19apf → REPEATER (several low states); Gaia19dss → LONG_STATE (5-yr low state still faint at the end of the Gaia light curve); Gaia19axx → REPEATER (fades in 2018-19 and 2020-22). 4 of 4 agree. Gaia18dhi → NO_FADE_IN_LC disagrees with the alert comment (4-month decline); its alert light curve has the faint points within 0.1 d, so the fade is poorly sampled in the alert record. Gaia17bpp is not in the census because its alert comment does not match the fade words.

## Shortlist (fixed rule, applied before looking at colours or SkyMapper)

SINGLE_EVENT, depth >= 1 mag, not in the blue sub-main-sequence (CV-like) corner, DR4 class not LPV/YSO: **11 sources**.

| Alert | VSX | DR4 class | G | M_G | dec | Depth | Fade span (d) | Colour (DR4) | Status |
|---|---|---|---|---|---|---|---|---|---|
| Gaia19cvt | NL/VY: | – | 16.6 | 1.8 | -66.3 | 4.5 | 1485 | GREY | Known tentative class (VSX) |
| Gaia19cbi | DY Per (V487 Vel) | RCB | 7.6 | -4.0 | -54.0 | 4.1 | 1601 | GREY | Known |
| Gaia19epi | ZAND: | SYST | 16.1 | 2.6 | -27.5 | 3.3 | 1717 | NA | Known symbiotic XRB; later fade unstudied |
| **Gaia19bis** | VAR | – | 17.3 | 3.3 | -45.8 | 2.1 | 1676 | DUST_LIKE | **Lead** |
| Gaia18cdk | YSO: | – | 19.0 | – | 30.9 | 1.8 | 613 | GREY | Probable YSO |
| **Gaia17akq** | VAR | – | 18.3 | 3.5 (kb/07) | -42.5 | 1.7 | 567 | PARTIAL | **Lead** (vetting_log) |
| Gaia19aow | VAR | SOLARLIKE | 17.6 | 4.4 | +13.4 | 1.7 | 98 | GREY | **Published**: Tzanidakis+2025 dipper table (ZTF18aaypgug) and their contaminant list (possible PN) |
| **Gaia19dpn** | `*` | SOLARLIKE | 17.4 | 8.1 | -44.9 | 1.6 | 184 | GREY | **Lead** (isolated red dwarf, b = +14.7; SkyMapper i/z confirm a grey fade) |
| Gaia19fir | – | AGN | 19.8 | – | -68.6 | 1.3 | 801 | PARTIAL | Probably extragalactic (b = -34.5, DR4 AGN class) |
| Gaia19ddq | YSO (NSV 13919 blend) | – | 16.5 | 6.8 | +47.2 | 1.2 | 556 | NA | Known YSO, blend warning |
| Gaia19ddg | – | AGN | 18.9 | – | +77.3 | 1.1 | 852 | GREY | Probably extragalactic (b = +39.8, DR4 AGN class) |

Yield of this first pass (SNAD-style): of 11 shortlisted, 6 are known or tentatively classified (including Gaia19aow, already in Tzanidakis+2025), 2 are probably extragalactic, and **3 have no class beyond VAR or `*` and no hit in the literature we hold** (Gaia17akq, Gaia19bis, Gaia19dpn). All three are confirmed by SkyMapper on manual reading, and all three are south of dec -42, outside ZTF and before 2020. They are leads, not candidates (`docs/candidate_checklist.md`); details in `docs/vetting_log.md`.

## SkyMapper as a southern check (trials #27b, #28)

With the bright-side baseline (#28): sensitivity 26/29 = 0.90, false confirmation 9/77 = 0.12, coverage 29/90 = 0.32. A single-epoch SkyMapper confirmation is supporting evidence (likelihood ratio about 7.5), not proof. The three leads are stronger than that: each shows the fade in two or more SkyMapper filters on the same night, with the size ordering expected for its colour behaviour (Gaia19bis r > i > z, ISM-like; Gaia19dpn i ≈ z, grey).

## Gaia19dpn against the evidence package (2026-12-07)

The checklist is `docs/candidate_checklist.md` plus the minimum evidence package in `docs/kb/05` §3. Details are in `docs/vetting_log.md`, `docs/kb/09`, and trial log #30-#31.

| Requirement | Status | Evidence |
|---|---|---|
| Seen by two or more independent instruments | **Done (3)** | Gaia G/BP/RP; SkyMapper i, z (2019.27, -0.39 mag, >5 sigma); NEOWISE W1, W2 (2019.54, +0.59 mag, 15.7 robust sd). TESS inconclusive (aperture photometry too crude). |
| Artefacts and blends excluded | **Mostly done** | No Gaia source within 6"; RUWE 1.01; ipd_frac_multi_peak 0; NEOWISE nb = 1, cc_flags clean; same-day changes appear in G, BP and RP together. |
| Host characterised | **Done** | K9V/M0V dwarf on the main sequence; Teff 3900 K, R 0.58 R_sun, d 566 pc; no youth indicators. |
| Colour behaviour | **Done** | Near-grey from 0.6 to 3.4 µm (Gaia slope 0.18 ± 0.05 vs ISM 0.52; SkyMapper i ≈ z; W1 fade 0.57 where ISM dust would give < 0.15). |
| Long-baseline uniqueness | **Partly** | Flat 2015-2018 and 2020-2024 in Gaia (±0.02 mag) and NEOWISE 2014-2024 (±0.04). DASCH/APPLAUSE plates not checked (G 17.4 is near or beyond plate limits). |
| Physical model with size/speed limits | **Partly** | A single limb-darkened edge on a circular orbit needs v >= 12.8 km/s (P <= 6.9 yr), and coverage gives P > 5.3 yr: only 5.3-6.9 yr survives, predicting a repeat in 2024.5-2026.9, which none of our data cover. Clumpy material, an eccentric orbit or an unbound occulter are the alternatives. ATLAS forced photometry can test the repeat. |
| Novelty (SIMBAD, VSX, literature) | **Mostly done** | SIMBAD (IDIA mirror, 2026-12-07): no object within 10"; the same check links Gaia19aow to Tzanidakis+2025, so it would catch a published event (trial #32). VSX: alert entry only. Local full-text grep and arXiv listing search: nothing. Still missing: an ADS full-text search for papers that mention the star without SIMBAD linking it (needs an ADS API token). |
| Trial count stated | **Done** | One of 3 open leads from 11 shortlisted, from 277 census alerts; trial log #26-#31. |

Gaia19dpn is the project's best lead. To call it a candidate, two things are missing: the SIMBAD/ADS novelty check, and a decision on whether its behaviour matches a known class such as ASASSN-24fw-like grey occultations (kb/09 §3).

## Next steps

1. Lead context: Gaia neighbours within 6", ZTF for Gaia19aow (dec +13; the 2019 event overlaps ZTF), and the evidence package for each of the four.
2. Run the same census on the REPEATER and LONG_STATE groups with class-specific questions (CV low states, RCB declines, YSO dippers), since 205 of 277 alerts fall there.
3. Extend the census to alert comments outside the fade words (Gaia17bpp's comment was missed) and to the post-2020 alerts, using the alert light curves alone.
