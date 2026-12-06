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
- **Update 2026-12-07 (kb/09 plus own re-checks):**
  - Correction: not over-luminous. Dereddened BP-RP is 1.71-1.89 (GSP-Phot E(BP-RP) 0.32; `scratch/check_dpn.txt`), so M_G 8.03-8.05 sits on the K9V/M0V main sequence (Mamajek table). The earlier "1 mag above the MS" mixed a dereddened M_G with a reddened colour; `alert_census.py` now derives `bp_rp0` for the CMD flags.
  - No youth indicator found: no H-alpha emission (ESP-ELS EW -0.20 ± 0.46 Å), W1-W2 0.04, no W3/W4 detection, BANYAN Σ field (P = 1.0), v_LSR >= 29 km/s for any RV. No Gaia NSS solution, RUWE 1.01.
  - **Hour-scale structure, reproduced:** within the event, consecutive Gaia transits 0.07-0.25 d apart differ by up to 0.47 mag in G (34 sigma); 17 of 24 same-day pairs exceed 5 sigma. Outside the event, 0 of 17 pairs exceed 2 sigma (max 0.028 mag; baseline sd 0.009). Several jumps move G, BP and RP together (e.g. 2019.467: -0.35, -0.31, -0.31). The occulter is clumpy on a scale crossed in hours.
  - **NEOWISE confirms the event in the infrared (third instrument; `scratch/neowise_dpn.txt`, `scratch/neowise_qual.txt`).** 311 single exposures within 3", all at 0.1-1.1" from the AllWISE position, nb = 1 (no blending in the profile fit), cc_flags clean.
    - 22 non-event visits (2014-2024): W1 median 14.134, robust sd 0.037, largest deviation 0.068.
    - Visit 2019.54 (11 exposures, mid-event): W1 14.724, +0.59 mag = 15.7 robust sd; W2 +0.24 (4.7 sd). Visits 2019.10 and 2020.10 are at baseline (+0.006, -0.002 in W1), bracketing the event the same way Gaia does.
    - Not a frame-quality effect: comparing only qual_frame = 5 exposures, event 14.724 vs non-event 14.150 (n = 124), dW1 = +0.57.
    - Gaia G on the nearest epochs: 17.96-18.04 at 2019.509 (12 d before) and 18.99-19.19 at 2019.627 (31 d after), i.e. dG between ~0.6 and ~1.7 at the NEOWISE epoch. ISM dust would give A_W1/A_G ≈ 0.06-0.08, i.e. a W1 fade under 0.15 mag. A 0.57-mag W1 fade means **the occulter is close to grey from 0.6 to 3.4 µm**: large grains (much larger than a few µm) or optically thick material. The smaller W2 fade (0.24) shows some wavelength dependence between 3.4 and 4.6 µm, or reflects the hour-scale variability within the visit; not resolved.
    - The event is now seen by three independent instruments: Gaia (G, BP, RP), SkyMapper (i, z, 2019.27) and NEOWISE (W1, W2, 2019.54).
  - **TESS (`src/tess.py`, `scratch/tess_dpn*.txt`, `results/tess_gaia19dpn.png`): inconclusive.** Sectors 11 (during the event, 2019-04/05), 38, 65 and 102 exist. The 2x2-pixel aperture flux in sector 11 is 0.53 of sectors 38/65, which is what Gaia's G (0.4-0.9 mag down around then) predicts, but one control aperture shows the same 0.50 ratio and two controls are negative, so the ring background is wrong at this faint level (target 28-54 e/s on a 147-165 e/s background). Simple aperture photometry cannot attribute the drop to the star. Needs Gaia-informed PSF photometry (TGLC, Han & Brandt 2023) or a proper difference-imaging pipeline.
  - **Occulter limits, re-derived independently (`scratch/occulter_dpn.py`):**
    - Steepest same-day change: +0.145 of the baseline flux in 1.78 h (G 18.49 → 18.13, 2019.467). For a single straight edge crossing a uniform disc of R = 0.58 R_sun, dF/dt <= 2v/(πR), so **v >= 14.4 km/s** (kb/09 found 12.8 km/s from a different pair).
    - On a circular orbit around this 0.55 M_sun star that speed means a <= 2.4 au and **P <= 4.9 yr**.
    - Baseline coverage (alert epochs 2015-2024 and NEOWISE visits to 2024.5) excludes any repeat with **P < 5.3 yr** (the 0.79-yr event, 2019.23-2020.01, would have been seen again).
    - For a uniform disc, no single-edge occulter on a circular orbit fits both limits. With linear limb darkening (u = 0.6, Kenworthy & Mamajek 2015 eq. 1, as in kb/09 §4), the bound relaxes to v >= 12.8 km/s and P <= 6.9 yr. That leaves **one narrow window, 5.3 yr < P < 6.9 yr**, which predicts the next event between about 2024.5 and 2026.9.
    - None of our data cover that window: the alert light curve ends 2024.06, NEOWISE ended 2024.5, ZTF does not reach dec -45, ASAS-SN is too shallow (g ≈ 18.5), and TESS sector 102 (2026.24-2026.31) is dominated by scattered light in simple aperture photometry.
    - **Most decisive next test: ATLAS forced photometry (southern units, 2022-2026; free account at fallingstar-data.com) for 2024.5-2026.9.** A second event there would give the period and confirm a bound occulter. No event there leaves clumpy material (more total edge length allows a lower speed, matching the hour-scale structure), an eccentric orbit, or an unbound foreground object.
    - Caveat: the bound assumes one straight edge; many small clumps relax it further.
  - **ATLAS (fourth instrument, 2026-12-07; `logs/atlas_dpn2.out`, `logs/atlas_dpn_repeat.out`).** 2,928 forced-photometry points, 2016.2-2026.7, from all four units, with a per-camera reference correction (`evidence.atlas_lc`). Event window from the noise-scaled Gaia threshold: 2019.225-2020.012. **38 of 39 nights in the window are faint (median +0.89 mag), against 3.4% of 597 baseline nights.** Quarterly medians: +0.18 (2019.0), +0.85 (2019.25), +0.65 (2019.5), +0.02 (2020.0).
  - **The predicted repeat did not happen.** 2024.5-2026.9 has 245 ATLAS nights; only 2 single-exposure nights are > 0.3 mag faint (4 of 245 bins over threshold, below the 4.7% baseline rate). **The single-edge circular-orbit model (5.3 < P < 6.9 yr) is excluded.** What remains: clumpy material (which also explains the hour-scale structure), an eccentric orbit with P > 7.6 yr (no repeat to 2026.7), or an unbound foreground occulter.

### Gaia19bis (Gaia DR4 5952026151942675328): LEAD, dust extinction event
- Star: Teff 5435 K, G 17.3, parallax 0.280 ± 0.081 (3.5 sigma), M_G ≈ 3.3 (uncertain), no Gaia neighbour brighter than G 19.8 within 6". dec -45.8, b -5.6.
- Light curve: baseline 17.2-17.4 (2015-2017); slow decline from 2018.0; minimum G 19.4 at 2019.5 (2.1 mag); partial recovery to 17.6-17.95 by 2021-2023, **still not back to the 2016-17 level at the end of the Gaia light curve.**
- Colour: DR4 BP-RP rose from 1.24 to 2.2-2.4 at depth, i.e. ISM-like reddening (census label DUST_LIKE).
- **Second instrument (SkyMapper, manual reading), 2019.29 vs 2016-17:** r 17.24 → 19.18 (1.94), i 16.86 → 18.16 (1.30), z 16.67 → 17.70 (1.03). Ratios r : i : z = 1 : 0.67 : 0.53, against 1 : 0.74 : 0.55 for R_V = 3.1 dust (Schlafly & Finkbeiner 2011 PS1 coefficients; band-system mismatch approximate). Strongly confirmed, and dust-like.
- Most likely classes (kb/07): YSO/UXor-type extinction event or a small-grain dust cloud crossing the line of sight; an RCB decline is unlikely (the decline took ~1.5 yr, not days to weeks). Next: WISE colours (Class II excess? RCB cut?), star-forming-region membership.
- The frozen SkyMapper rule (#27) missed this confirmation because a long fade moved the median Gaia baseline: root cause fixed and re-tested as trial #28.

## Gaia20emj (Gaia DR4 139780157325418240): LEAD, red dwarf with a grey ~2-yr dimming (2026-12-07)
Sources: `logs/lead_check.out`, `logs/emj_colour.out`, `logs/neowise_emj.out`.
- **Star:** G 18.45, M_G 9.02, (BP-RP)0 2.02 (about M1-M2V), parallax 1.72 mas (d ≈ 580 pc). RUWE 1.03, ipd_frac_multi_peak 0, **no Gaia source within 6"**. RA 42.82, Dec +33.96, b -22.6 (high latitude, no star-forming region). AllWISE W1-W2 0.07 (photospheric), no W3/W4.
- **Novelty:** no SIMBAD object within 10" (IDIA); VSX has only the alert entry with a tentative "EA:" (eclipsing) type; nothing in the local full texts. It is an M dwarf (Teff below 4000 K), so it is **outside the Tzanidakis+2025 sample** (Teff 4000-7220 K, `scratch/lit/tzanidakis.txt` l. 97), although it is in ZTF's footprint.
- **Event, two independent instruments:**
  - Gaia alert G: flat at 18.45-18.49 (half-year medians) for 2015.0-2020.0, 19.3-19.5 from 2020.5 to 2022.0, back to 18.50 from 2023.
  - ZTF (904 r, 401 g, 141 i epochs): r 18.64 baseline; monthly medians step down by 0.8 mag between 2020.2 and 2020.4, sit 0.9-1.3 mag down until 2021.8, then recover gradually through 2022 (0.5 → 0.07 mag). Deepest single epoch 1.57 mag. Inside the minimum the scatter is 0.17 mag against 0.04 at baseline, so the occulter has structure.
- **Colour: grey.** Same-night ZTF slopes dg/dr = 1.01 ± 0.06 and di/dr = 0.88 ± 0.02 (ISM dust ≈ 1.40 and ≈ 0.72; grey 1 and 1). g fades exactly as much as r; i slightly less.
- **Shape:** fast ingress (weeks), roughly flat ~1.5-yr bottom with 0.17-mag flickering, slow ~1-yr egress. The fast-in, slow-out order is the reverse of Gaia19dpn's.
- **Interpretation (not established):** a grey occultation of an isolated, old-looking M dwarf, like Gaia19dpn. VSX's "EA:" means someone read it as an eclipse; a ~2-yr eclipse of an M dwarf with no repeat in 2015-2025 would itself need a very long period and a large dark occulter, which is the disc case.
- **Occulter limit (`scratch/occulter_emj.py`):** the steepest significant night-to-night ZTF change (+0.24 of baseline flux in 0.97 d, 5.1 sigma, during egress) gives v >= 1.35 km/s for R = 0.47 R_sun. That allows a circular orbit out to ~240 au, so unlike Gaia19dpn there is no tension with a bound occulter: a distant, slow disc or cloud fits.
- **Next:** NEOWISE during the event (query running), ATLAS (2015-2026, cadence ~2 d).

## Gaia20dhm (Gaia DR4 5923890272191591680): LEAD, sun-like star with a 5-yr grey-ish dimming (2026-12-07)
Found by the batch chain, tier A (SkyMapper + NEOWISE confirm; `results/candidates.csv`). Source: `logs/deep_dhm.out`.
- **Star:** G 15.35, GSP-Phot Teff 5590 K, A_G 0.51, (BP-RP)0 0.82, M_G 4.64: a G-type dwarf. Parallax 0.913 mas (S/N 37, d ≈ 1.1 kpc). RUWE 0.95, ipd_frac_multi_peak 0. One Gaia neighbour at 4.3", > 1 mag fainter. RA 256.2049, Dec -53.3885 (l 335.4, b -7.3): south of ZTF's footprint, so **outside Tzanidakis+2025 by sky area** although inside its Teff range.
- **Novelty:** no SIMBAD object within 3" (IDIA), no ADS full-text paper (beyond TNS), no VSX entry within 5".
- **Gaia alert G (quarter-year medians):** 15.32-15.40 for 2015.0-2017.25; slow decline to 15.44-15.50 (2017.75-2018.75) and 15.76-15.96 (2019.25-2020.25); 16.16 in 2020.5 (25 epochs, faintest 16.68); 17.03 in 2020.75 (1.7 mag down); recovery through 16.30 (2021.25) and 15.64 (2021.75) to 15.32-15.35 by 2022.75-2023.0. Then 15.40-15.50 in 2023.25-2023.75, so a new shallow decline may have started.
- **NEOWISE (second and third instrument with SkyMapper):** W1 13.29-13.34 in 2014-2017; 13.39-13.43 in 2018-2020.0; **13.72 in 2020.5 (+0.40)**, 13.59 in 2021.0, back to 13.36-13.40 from 2021.5. W2 shows the same (+0.37 at 2020.5). SkyMapper: 2 event epochs, both faint (depth 0.28).
- **Colour:** at 2020.5, ΔW1/ΔG ≈ 0.40/0.82 ≈ 0.5. ISM dust gives A_W1/A_G ≈ 0.07 (Wang & Chen 2019 A_W1/A_V ≈ 0.04-0.07, A_G/A_V ≈ 0.8), so the occulter is far greyer than ISM dust: large grains or an optically thick body covering part of the star, as for Gaia19dpn.
- **Shape:** ~3-yr slow ingress, ~1-yr deep core, ~1.5-yr egress. A long, asymmetric, grey dimming of a main-sequence G dwarf is the ASASSN-21qj / Boyajian-type phenomenology, not an eclipse.
- **ASAS-SN Sky Patrol V3 (fourth instrument; `scratch/asassn_dhm.py`, 3,456 clean epochs, 4 cameras):** V (camera bf) flat at -0.09 to -0.03 for 2016.25-2017.5, then +0.02 to +0.10 by 2018.75. g (3 cameras) +0.04 (2018.5) → +0.21-0.34 (2018.75-2019.75) → +0.41 (2020.0) → **+0.71-0.73 (2020.75-2021.0)** → +0.47, +0.31, +0.16 (2021.25-2021.75) → -0.07 to -0.12 (2022.5-2022.75). Same timing and shape as Gaia. The g offsets are relative to each camera's median, which includes the event, so the true depth is ~0.85 mag (2021.0 against the 2025 level of -0.14). **Since 2022 the star has stayed at -0.10 to -0.15 in g through 2026.75**, so the shallow 2023.25-2023.75 dip in Gaia (+0.07) was small and has not grown. ASAS-SN gives a 1-2 day cadence through the core, which Gaia lacks.
- **The event is real** (Gaia, ASAS-SN, NEOWISE, SkyMapper: 4 instruments, 3 wavelength regimes). Total duration ~4 yr (2017.75-2022.0), with no repeat in 2022.0-2026.8.
- **Next:** ATLAS (queued, tier A); literature check of comparable G-dwarf long dimmers (ASASSN-21qj, ASASSN-24fw, Gaia21bcv) to see whether the depth/duration/greyness combination is new; Gaia DR4 epoch BP/RP colour slope when DataLink recovers.

## Gaia20eil (Gaia DR4 5532841299512423680): weaker lead
- M_G 10.4, (BP-RP)0 3.0 (mid-M dwarf), d ≈ 345 pc, RUWE 0.97, two faint neighbours within 6" (nearest 4.2", 1.2 mag fainter). Not in SIMBAD; VSX "YSO:" (tentative).
- Flat 2014.5-2019.0 (18.73-18.84), then erratic fading 2019.5-2022.5 (half-year medians down to 19.69), back to 18.9 by 2023. The alert itself calls it erratic. Dec -43.6: no ZTF; SkyMapper and ATLAS needed.

## Batch vetting with `vet_chain.py` (2026-12-06): Sesame/SIMBAD, then Gaia 3" crowding, then ZTF DR24 stats
- Dimming pool (60): KNOWN 29, NO_ZTF (dec < -30) 15, CROWDED 8, ZTF_CONFIRMED 5, ZTF_FLAT 3 (`results/dimming_review_pool_candidates_vet.csv`).
- Stratified track-A leads (60): KNOWN 42, CROWDED 6, NO_ZTF 5, ZTF_FLAT 5, ZTF_CONFIRMED 2 (`results/bright_n40_s12_candidates_vet.csv`). This run counted plain SIMBAD `*` entries as KNOWN; that rule has since been fixed.
- Base rate: about 70% of the leads the scorers surface are known or artefacts before any human looks. This matches the SNAD experience (68% bogus, 24% known).
- **423703952591102848** (RA 12.4362, Dec +55.8372, G 18.25): ZTF dipper (zr median 18.22, faint > 0.5 mag in 15% of epochs, dips to 20.07; same-night dg/dr = 1.17, mild reddening). It has no SIMBAD entry carrying its Gaia id and it is not in VSX. It lies 0.9 deg from NGC 281, in the Cas OB region. Most likely a YSO dipper (a known class): an individual new object of low scientific value. Plot: `results/deep/423703952591102848.png`.
- 4293959907174202624: ZTF flags it variable, but its light curve has almost no faint states (zr faint fraction 2%). Low priority.
- The VizieR all-catalogue cone (Harvard mirror) times out (504); per-catalogue `asu-tsv` queries work.
