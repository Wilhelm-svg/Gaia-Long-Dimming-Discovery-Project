# Vetting log (leads -> verdicts, with evidence)

Each entry follows `docs/candidate_checklist.md`. Verdicts: **REJECTED** (explained as artefact or known), **INCONCLUSIVE** (cannot be confirmed or refuted with available data), **CANDIDATE** (passed all checks; none so far).

## 190648242448991872 (TYC 2909-718-1), track A rank 1: REJECTED, instrumental
- Gaia DR4 G light curve flat: 5-95% range 0.019 mag over ~45 epochs. BP and RP ranges 0.52 and 0.41 mag (`results/bright_n40_s12_candidates_lc.csv`; plot `results/lc/190648242448991872.png`).
- RUWE 2.24, so a close companion or neighbour is likely.
- Mechanism (documented): BP/RP windows are 3.5" x 2.1" vs 0.35" x 2.1" for G (Riello+2021, arXiv:2012.01916), so neighbour light enters BP/RP depending on scan direction.
- Lesson: the latent space (built partly from XP spectra) flags XP-contaminated sources as "novel". A real-bogus filter was added to `score_mm.py` (Semenikhin+2024 approach).

## 3496224947994441984, track A rank 33: REJECTED, instrumental
- Same signature: G range 0.012 mag; BP 0.41, RP 0.32 mag.

## 190305847655407872, track A rank 32: INCONCLUSIVE (low priority)
- Gaia DR4: a single eclipse-like dip of 0.24 mag at BJD ~2457968 (2017.6), present in G, BP and RP at the same epochs. DR4 `vari_eclipsing_binary`: model TWOGAUSSIANS, P = 95.36 +- 0.20 d, eclipse duration ~0.92 d, 44 G epochs.
- Not in VSX within 30"; SIMBAD unchecked (mirror timing out); no Gaia alert.
- **Independent test (ASAS-SN V3, 4140 good detections 2012-2026):** epochs falling in the Gaia-predicted eclipse windows (allowing 3 sigma period uncertainty) show no dimming: median relative mag +0.001 in-window vs 0.000 out. Faint epochs in-window: 4 (>4 sigma) and 14 (>3 sigma), vs a random-window null of 4.6 and 16.3 (p = 0.72 and 0.88).
- An earlier version of this test ignored the period uncertainty (windows too narrow). It was corrected before drawing conclusions.
- Interpretation: ASAS-SN does not support a 95.4 d eclipse of 0.24 mag. ASAS-SN noise (robust sigma g 0.074 mag) would show a 0.24 mag eclipse at ~3 sigma per point, so with ~1000 in-window points a real eclipse should appear. **Either the Gaia period is wrong (one eclipse constrains the period poorly) or the dip is not periodic.** Not pursued further unless more data appear.

## 5876039904137191040, dimming pool rank 2: REJECTED, crowding (unverifiable)
- Gaia: G ~18.2 baseline, one deep dip (2.7 mag) in 2019 at BJD ~2458659.
- Field: l = 321.5, b = -2.3 (Galactic plane). **9 Gaia sources within 5"**, including G = 17.23 at 2.69" and G = 18.23 at 2.54", both as bright as or brighter than the target.
- Not in ASAS-SN V3 (faint, crowded). NEOWISE W1 constant (13.4-13.5 every year), but the WISE beam (~6") blends all neighbours, so it is not diagnostic.
- Verdict: likely mis-assigned or blended photometry in a crowded field; it cannot be verified with public time series. **Lesson: add a neighbour-brightness cut to the dimming selection** (e.g. no neighbour within 3" brighter than target + 1 mag).

## 423817344029845632, dimming pool rank 23: REJECTED as novel. Known PMS variable (Lata+2021 V55, NGC 281); signal is real
- Gaia: G ~17.8, several dips up to ~1.4 mag (deeper in BP than RP, so a chromatic, dust-like signature), at BJD ~2457517 and ~2458052. Not classified by DR4; not in VSX within 30"; not in ASAS-SN V3.
- **ZTF DR23+ light curve** (IRSA API, 1913 clean epochs, 2018-06 to 2025-10, `data/ztf/423817344029845632.csv`, plot `results/ztf_423817344029845632.png`): r median 17.74, irregular dips of 0.5-1.6 mag lasting about 1-7 d, recurring every season (zr faint fraction 8.5%), plus a deep, long event in Aug-Oct 2025 (r to 20.34, about 2.6 mag, about 27 d). Same-night g/r pairs (368): dg/dr = 1.25, and g-r reddens from 1.3 to 1.8 in dips. This is a classic YSO "dipper" (variable circumstellar dust extinction).
- Context: 10.8' from NGC 281 (Sh 2-184, HII region; Sesame/SIMBAD centre 13.1046 +56.5650). Gaia distance ~3.05 kpc is consistent with the published NGC 281 distance (~2.8 kpc). ALeRCE: ZTF18acujept, 509 alert detections, unclassified.
- **Novelty check (SIMBAD via Sesame, Gaia DR3 id):** `V*`, identifiers [LPP2021] V55 and [KLB2021] 1576. VizieR J/MNRAS/504/101 (Lata+2021, "228 variable stars in NGC 281"): V55 at 0.995", class PMS, amplitude 0.296 mag, periods 0.511/1.020 d.
- Verdict: known pre-main-sequence variable. Lata+2021 report a 0.3 mag periodic variable; the dipper behaviour and the 2025 deep event (2.6 mag) are not in that catalogue. This is a characterisation gap in a known object, not a discovery. Logged as a minor note.
- **Lessons:**
  1. The VSX/ASAS-SN "not found" result was misleading. Small cluster-variability papers sit in VizieR/SIMBAD, not VSX.
  2. Sesame (Harvard) reaches SIMBAD when TAP is down; added as `novelty.sesame()`.
  3. Star-forming-region membership predicts "known YSO" well, so dimming leads within ~30' of an HII region/young cluster need cluster-variability catalogues checked first.

## Gaia17akq (Gaia DR4 5959498364248569088), alert long dimmer: LEAD, event confirmed by a second instrument
- Event (alert + DR4 epochs): baseline G 17.93; decline from 2016-01; minima G 19.46 (2017-02) and 19.74 (2017-07); recovered by 2019; flat to 2023. One ~2.5-yr, 1.8-mag event (`docs/kb/07` §3.1).
- Colour (DR4 epochs, reproduced by `scratch/check_17akq.py`): dRP/dG 0.895 ± 0.031, d(BP-RP)/dG 0.28 ± 0.11. ISM dust on this sightline predicts 0.775 and 0.522, grey predicts 1 and 0: chromatic, about half as red as ISM dust.
- **Second instrument (SkyMapper DR4, `scratch/sm_17akq.txt`, manual reading):** on 2016-08-28, inside Gaia's decline (Gaia G 18.79 thirteen days later), SkyMapper i = 17.85/17.86 and z = 17.25/17.26, against non-event medians i 17.43 and z 16.985 from 2014-08, 2019-04, 2020-03 and 2021-09. Fade 0.42 mag in i (~6 sigma including ~0.06 mag epoch scatter) and 0.27 mag in z (~3.3 sigma). The 2016 epochs carry SExtractor flags 3 (neighbours/blended); the 7.2" G = 15.8 neighbour is the likely cause. The automated `skymapper.compare` verdict is SM_NO_OVERLAP because the earlier bracketing Gaia epoch (122 d before) was only 0.30 mag down; the rule is kept as pre-registered (#27).
- Calibration (trial #27b): a single SkyMapper epoch >= 0.2 mag fainter occurs in ~12% of null trials on variable plane stars, so this is supporting evidence, not proof. Two filters (i and z) at the same epoch, both faint, and a 0.42-mag i fade at ~6 sigma against the star's own SkyMapper scatter make chance less likely than the 12% single-epoch rate, but that combination has not been calibrated.
- What this supports: the event is not a Gaia artefact. What it does not establish: the colour of the dimming in i/z (Gaia G at that date is uncertain across a 135-d gap, and the epochs are blend-flagged).
- Still missing for the evidence package: IR during the event (unWISE time-resolved coadds; NEOWISE single exposures have no detection), a literature/SIMBAD check once CDS is back, and an occulter model with size and speed limits.

## Census shortlist, second look (2026-12-06; `scratch/look_leads.txt`, `scratch/ztf_aow.txt`, `scratch/_lit_grep.txt`)

### Gaia19aow (Gaia DR4 4319330107178019200): REJECTED as novel, already published
- ZTF (3,416 good epochs) confirms the fade: r 17.6 to 18.6 in early 2019 (max 19.26), g to 21.0, then back to baseline through 2025; same-night dg/dr 0.83.
- **Tzanidakis+2025 (arXiv:2508.03964) list this source** (ZTF18aaypgug, "also reported as Gaia19aow") in their main-sequence dipper table, and again in their Table 4 of potential contaminants as a possible planetary nebula with H-alpha excess.
- Lesson: the full texts of competitor papers in `scratch/lit/` must be grepped for every lead's ids and coordinates before any time is spent on it. Added to the shortlist routine as the first step.

### Gaia19dpn (Gaia DR4 6099341507268272384): LEAD, strongest so far
- Star: red dwarf, Teff 3900 K (GSP-Phot), parallax 1.767 ± 0.068 mas (26 sigma; d ≈ 566 pc), M_G 8.05, RUWE 1.01, ipd_frac_multi_peak 0, **no Gaia source within 6"**. b = +14.7, dec -44.9 (outside ZTF).
- Light curve (alert, 2014-2024): flat at G 17.41-17.46 for 2015-2018 and again 2020-2024 (quarterly medians within ±0.02 mag). **One event: decline from early 2019, deepest G 19.23 (2019.6), back to baseline by early 2020.** About one year, 1.8 mag. No other event in ~9 years.
- Colour (DR4 epochs): baseline BP-RP 2.04; during the fade BP-RP mostly 2.0-2.4. Fitted slope 0.18 ± 0.05 against an ISM expectation of 0.52 (ratio 0.35): weakly chromatic, much greyer than ISM dust.
- **Second instrument (SkyMapper, manual reading):** 2019.27, 7 d after a Gaia point at G 17.87: i = 17.14 vs baseline 16.70-16.81 (2015-2021), z = 16.78 vs 16.34-16.46. Fade 0.39 mag in i and 0.38 in z, each > 10 sigma against the epoch errors and > 5 sigma against the star's own SkyMapper scatter. Equal fades in i and z also point to grey extinction.
- Not in VSX beyond the alert ("*"). No hit in the 13 competitor full texts or the 68 DR4 full texts.
- Why it matters: a grey, year-long, 1.8-mag single occultation of an isolated M dwarf, with a flat baseline before and after. Grey extinction implies large grains or an opaque body. Known look-alikes to rule out: a YSO dipper (would need youth and IR excess; M_G 8.05 is ~1 mag above the main sequence at this colour, which young age or binarity could explain), an eclipsing companion with a disc (one event constrains P > ~5 yr), or contamination (no neighbours within 6").
- Next: AllWISE/CatWISE colours for an IR excess, NEOWISE through 2019, a literature/SIMBAD check when CDS is up, and kinematic youth tests (Gaia proper motion vs nearby young associations).

### Gaia19bis (Gaia DR4 5952026151942675328): LEAD, dust extinction event
- Star: Teff 5435 K, G 17.3, parallax 0.280 ± 0.081 (3.5 sigma), M_G ≈ 3.3 (uncertain), no Gaia neighbour brighter than G 19.8 within 6". dec -45.8, b -5.6.
- Light curve: baseline 17.2-17.4 (2015-2017); slow decline from 2018.0; minimum G 19.4 at 2019.5 (2.1 mag); partial recovery to 17.6-17.95 by 2021-2023, **still not back to the 2016-17 level at the end of the Gaia light curve.**
- Colour: DR4 BP-RP rose from 1.24 to 2.2-2.4 at depth, i.e. ISM-like reddening (census label DUST_LIKE).
- **Second instrument (SkyMapper, manual reading), 2019.29 vs 2016-17:** r 17.24 → 19.18 (1.94), i 16.86 → 18.16 (1.30), z 16.67 → 17.70 (1.03). Ratios r : i : z = 1 : 0.67 : 0.53, against 1 : 0.74 : 0.55 for R_V = 3.1 dust (Schlafly & Finkbeiner 2011 PS1 coefficients; band-system mismatch approximate). Strongly confirmed, and dust-like.
- Most likely classes (kb/07): YSO/UXor-type extinction event or a small-grain dust cloud crossing the line of sight; an RCB decline is unlikely (the decline took ~1.5 yr, not days to weeks). Next: WISE colours (Class II excess? RCB cut?), star-forming-region membership.
- The frozen SkyMapper rule (#27) missed this confirmation because a long fade moved the median Gaia baseline: root cause fixed and re-tested as trial #28.

## Batch vetting with `vet_chain.py` (2026-12-06): Sesame/SIMBAD, then Gaia 3" crowding, then ZTF DR24 stats
- Dimming pool (60): KNOWN 29, NO_ZTF (dec < -30) 15, CROWDED 8, ZTF_CONFIRMED 5, ZTF_FLAT 3 (`results/dimming_review_pool_candidates_vet.csv`).
- Stratified track-A leads (60): KNOWN 42, CROWDED 6, NO_ZTF 5, ZTF_FLAT 5, ZTF_CONFIRMED 2 (`results/bright_n40_s12_candidates_vet.csv`). This run counted plain SIMBAD `*` entries as KNOWN; that rule has since been fixed.
- Base rate: about 70% of the leads the scorers surface are known or artefacts before any human looks. This matches the SNAD experience (68% bogus, 24% known).
- **423703952591102848** (RA 12.4362, Dec +55.8372, G 18.25): ZTF dipper (zr median 18.22, faint > 0.5 mag in 15% of epochs, dips to 20.07; same-night dg/dr = 1.17, mild reddening). It has no SIMBAD entry carrying its Gaia id and it is not in VSX. It lies 0.9 deg from NGC 281, in the Cas OB region. Most likely a YSO dipper (a known class): an individual new object of low scientific value. Plot: `results/deep/423703952591102848.png`.
- 4293959907174202624: ZTF flags it variable, but its light curve has almost no faint states (zr faint fraction 2%). Low priority.
- The VizieR all-catalogue cone (Harvard mirror) times out (504); per-catalogue `asu-tsv` queries work.
