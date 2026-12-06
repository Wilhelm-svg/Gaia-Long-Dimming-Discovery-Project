# Track D: UCD epoch H-alpha science, prior work, novelty, artefacts, verification (2026-12-06)

Scope: Gaia DR4 `ap_xp_epoch` (ESP-UCD per-transit H-alpha pseudo-EW and Teff from epoch RP spectra), 8,796 UCDs, ~281,000 epochs, 2014-07 to 2020-01.
Every claim below links to the source I read (abstract or the named section). Items I could not confirm are marked **[UNVERIFIED]**. Numbers I derived myself are marked **[DERIVED]**. Content from sources was paraphrased for compliance with licensing restrictions.

---

## 0. What DPAC says about this exact table (read first)

- **Heiter et al. 2026, DR4 AP validation, Sect. 2.4.6** ([arXiv:2612.04247](https://arxiv.org/abs/2612.04247)). ESP-UCD processed a *pre-selected* set of sources with Teff up to 3000 K, inferred internally calibrated epoch RP spectra by weighted ridge regression, and measured Teff and H-alpha pEW per epoch. The results are in `ap_xp_epoch`. A post-processing problem caused incomplete publication; the full results are on the known-issues page (our `APValuesHalpha` fix file).
  - They show 6 examples. Five are known young disk-bearing UCDs (Cha I M7.5 BD; eta Cha BD; two Upper Sco objects including **6242819219114445696**, which we also recovered; one Orion flat-spectrum YSO). They attribute the most extreme detections to time-variable accretion.
  - One new source, **Gaia DR4 6087055289459376256** (nu Cen group in Sco-Cen), shows extreme H-alpha variability with no prior SIMBAD H-alpha literature. **This is already "claimed" by DPAC; do not present it as our discovery.**
  - They state most sources do not show clear emission, and that defining the RP pseudo-continuum is hard.
- **Frémat et al. 2026, emission-line stars in RVS and Apsis** ([arXiv:2612.06096](https://arxiv.org/abs/2612.06096)), Sects. 4.2, 5.1, 5.2 (mean `ap_xp` pEW, a different module, but the same RP physics):
  - RP pEW(H-alpha) is **underestimated by ~3.2x** relative to LAMOST 70 Å EWs (fit: halpha70 = 3.17 x pEW + 0.05; A-type stars). Causes: the steep drop of RP efficiency on the blue wing of H-alpha, the low effective resolution and the narrow window. **[UNVERIFIED]** whether the same factor applies to the ESP-UCD epoch pEW; treat Gaia pEW as a relative index, not a literature EW.
  - Template-mismatch offsets in the M and ultracool domain, with the residual sign changing near (BP-RP)0 ~ 2.5.
  - Uncertainties look underestimated by ~1.29x (half-IQR of residual/sigma). Long-range correlated noise produces "wiggles" at low flux.
  - Approximate emission detection limit for the classifier: pEW <~ -1 nm (-10 Å) in cool stars (RedDwarfEmStar, TTauri). Only 1% of a reference set of red-dwarf emitters passed the P(H-alpha) > 0.9 threshold.
- **No population study of `ap_xp_epoch` found.** I checked the DR4 papers most likely to overlap: Heiter (validation only, 6 sources), Frémat (mean spectra, OBA-dominated), the Bottom of the Main Sequence paper ([arXiv:2612.03434](https://arxiv.org/abs/2612.03434), uses Ca II IRT from RVS plus the photometric rotation and flare tables, and no epoch H-alpha), and Distefano DR4 activity ([arXiv:2612.02744](https://arxiv.org/abs/2612.02744), photometry only). I could not search beyond arXiv listings up to 2026-12-06.
- The `G_RP < 15.5` reliability limit comes from our own reading of the DPAC documentation. **[UNVERIFIED here]** I did not re-locate the sentence in Sect. 16.4.8.1 of the online docs.

---

## 1. Physics of large H-alpha EW excursions in UCDs

### 1.1 Mechanisms
| Mechanism | Signature in our data | Key sources |
|---|---|---|
| **Chromospheric flare** (magnetic reconnection; impulsive blue continuum, then a gradual phase dominated by Balmer lines) | Single-epoch or two-epoch (106.5 min pair) spike; BP/G brightening *only* if caught in the impulsive phase | Hilton+2010 [arXiv:1009.1158](https://arxiv.org/abs/1009.1158); Kowalski+2013 [arXiv:1307.2099](https://arxiv.org/abs/1307.2099) |
| **Accretion bursts** in young BDs (magnetospheric infall; broad, asymmetric H-alpha; 10% width ~200 km/s, which RP cannot resolve) | Recurrent large EW across many epochs; whole-spectrum changes (veiling, extinction); G brightening or dimming | Jayawardhana+2003 [astro-ph/0303565](https://arxiv.org/abs/astro-ph/0303565), [astro-ph/0306514](https://arxiv.org/abs/astro-ph/0306514); Barrado y Navascués & Martín 2003 [astro-ph/0309284](https://arxiv.org/abs/astro-ph/0309284); Heiter+2026 Fig. 24 |
| **Rotational modulation / evolving active regions** | Low-amplitude quasi-periodic EW changes (factor 1.2-4), which our z-scores can't see | Lee, Berger & Knapp 2010 [arXiv:0905.3182](https://arxiv.org/abs/0905.3182); Bell+2012 [arXiv:1112.1411](https://arxiv.org/abs/1112.1411) |
| **Prominence eruption / CME** | Extra blue- or red-shifted H-alpha wing emission. At R~30-100 this is indistinguishable from a flare. | LAMOST example [arXiv:2411.11076](https://arxiv.org/abs/2411.11076) |

Accretion vs chromosphere criterion: Barrado y Navascués & Martín (2003) use the saturation limit log L(H-alpha)/L_bol = -3.3 as the accretor boundary, converted to a spectral-type-dependent EW threshold. They note that flares make the classification uncertain. The accreting fraction falls from ~50% at 1 Myr to ~5% at 10 Myr ([astro-ph/0309284](https://arxiv.org/abs/astro-ph/0309284)). **[UNVERIFIED]** I could not fetch the paper's per-type EW table. The commonly quoted M6-M7.5 threshold of ~40 Å is from memory.

### 1.2 Quiescent vs flare EW, M7-L
- Activity strength (L_H-alpha/L_bol) falls from M7 through L3 (Schmidt+2015, BUD sample of 11,820 M7-L8, [arXiv:1410.0014](https://arxiv.org/abs/1410.0014)). Kruse+2010 find saturation at log L_H-alpha/L_bol ~ -3.6 for M0-M5, falling to ~ -4.3 for M7-M9 ([arXiv:0911.2712](https://arxiv.org/abs/0911.2712)). Low continuum near 656 nm keeps *EWs* in late-M dwarfs large even when L_H-alpha/L_bol is low.
- Flare EWs: H-alpha flares with EW > 130 Å were seen on the UCD binary 2MASS J1520-4422, which has no quiescent emission (SALT, [arXiv:1612.00286](https://arxiv.org/abs/1612.00286)). Schmidt+2007 report an "amazing flare" on the M7 2MASS J1028-1438 ([astro-ph/0701055](https://arxiv.org/abs/astro-ph/0701055)). LHS 2065 (M9, 8.5 pc) showed a rich flare emission spectrum (He I, Na D, Balmer series) (Martín & Ardila 2001, [doi:10.1086/320412](https://doi.org/10.1086/320412)).
- **[UNVERIFIED]** Typical quiescent EWs of ~2-20 Å for active M7-M9 dwarfs, falling to a few Å in early L, are my recollection of West+2011 and Schmidt+2015 tables. I did not extract the tables.
- Practical implication **[DERIVED]**: given the ~3x pEW underestimate and the ~-10 Å classifier limit, a Gaia z <= -10 event most likely corresponds to a *true* EW increase of many tens of Å. That puts it in the "order-of-magnitude" class that Lee+2010 found to be rare (< 0.05 per hour at 95% confidence on mid-late M dwarfs).

### 1.3 Flare durations vs a Gaia transit
- Each CCD integrates for ~4.4 s. Consecutive transits are separated by 106.5 min or 4.2 h (the two fields of view), followed by gaps of days to weeks (Distefano+2026 DR4, Sect. 2.6, [arXiv:2612.02744](https://arxiv.org/abs/2612.02744)). G, BP and RP are quasi-simultaneous within one transit. **[UNVERIFIED]** The exact AF-to-BP/RP delay is roughly tens of seconds (focal-plane crossing ~1 min), from secondary sources only.
- UCD white-light flares are short. Two K2 superflares (M7, L0) had FWHM ~2 min (Paudel+2018, [arXiv:1803.07708](https://arxiv.org/abs/1803.07708)). H-alpha events last longer: event counts rise sharply from ~10 to 30 min, with a roughly flat distribution at longer durations (Lee+2010). Hilton+2010 state that line emission stays enhanced much longer than continuum, which is why spectroscopic duty cycles exceed photometric ones by ~4.5x.
- **So yes**, a flare can show in the RP spectrum with no G/BP change in the same transit. This is the expected signature of the gradual phase, when Balmer emission persists after the continuum has decayed (Kowalski+2013 also find a redder continuum gaining importance in the late gradual phase). Our "H-alpha-only" events are physically plausible. Our LHS 2065 event with BP +2 mag was caught near the impulsive phase. Within one transit, the 4.4 s RP exposure and the G exposure are separated by less than a minute, so a large G/BP brightening without H-alpha is the less likely combination.

### 1.4 Activity fraction vs spectral type
- West+2004 (SDSS, ~8,000): the active fraction peaks near M8 and not all M7-M8 dwarfs are active ([astro-ph/0403486](https://arxiv.org/abs/astro-ph/0403486)). West+2008 (>40,000 M dwarfs, 0712.1590 / 0812.1223): the active fraction falls with height above the Galactic plane, and the active lifetime lengthens for later types ([arXiv:0712.1590](https://arxiv.org/abs/0712.1590)).
- Schmidt+2007 (20 pc, M7-L8): the active fraction peaks at M7 and declines through mid-L.
- Schmidt+2015 (BUD): active fraction rises to ~90% at L0, falls to 50% at L5, and is ~0 in late L.
- Pineda+2016: H-alpha detection rate is 9.2 (+3.5/-2.1)% for L4-T8 ([arXiv:1604.03941](https://arxiv.org/abs/1604.03941)).
- Kruse+2010 caveat: single 15-min exposures give a *lower* active fraction for M7-M9 than coadds.

---

## 2. Prior multi-epoch surveys: methods, false-positive control, rates

| Study | Sample | Detection | False-positive control / validation | Rate in comparable units |
|---|---|---|---|---|
| **Hilton+2010** SDSS sub-exposures [arXiv:1009.1158](https://arxiv.org/abs/1009.1158) | ~38,000 M0-L0 (30,971 used); 3-5 exposures of 9-25 min | Flare Line Index (FLI, works where EW is ill-defined) for H-alpha *and* H-beta; (a) strong-line FDR test against a null of active-star *coadds*; (b) variability criteria across exposures | **Benjamini-Hochberg FDR, alpha = 10%**, per spectral type; validated by Balmer decrements, 2 continuum flares, rise/decay sequences | **Flare duty cycle (fraction of epochs in flare): 0.022% M0-1, 0.077% M2-3, 0.56% M4-6, 3 ± 1% M7-9** (single-type M9 ~20% from few stars). Flares concentrate near the Galactic plane (younger). |
| **Kruse+2010** [arXiv:0911.2712](https://arxiv.org/abs/0911.2712) | 52,392 M dwarfs, 15-min exposures | H-alpha EW per exposure; R_EW = max/min | Threshold on significant emission | 16% show emission in ≥1 exposure; of those, ~45% in all exposures; only 26% of emitters consistent with constant. R_EW rises M0-M5, plateaus, may decline at M9. |
| **Bell+2012** [arXiv:1112.1411](https://arxiv.org/abs/1112.1411) | ~12,000 SDSS spectra of ~3,500 active M0-M9, plus ~300 Hydra spectra of ~60 stars | EW variability, structure functions | — | More active stars are *less* variable. Characteristic timescale > 1 h (high activity) vs < 15 min (low activity). |
| **Lee+2010** [arXiv:0905.3182](https://arxiv.org/abs/0905.3182) | Mid-late M, time series 0.1-1 h | EW ratio | Statistical significance | ~80% variable, factor 1.2-4; **≥10x events < 0.05 /hr (95%)**; extrapolated ~1e-6 /hr for >10x (the authors note serendipitous events suggest a separate population). |
| **Schmidt+2007** [astro-ph/0701055](https://arxiv.org/abs/astro-ph/0701055) | 152 M7-L8 within 20 pc; few epochs | Multi-epoch H-alpha | Visual | 11/150 variable; **flare cycle ~5% late-M, ~2% L** |
| Reid+1999 (as cited by Hilton+2010) | BRI 0021-0214 (M9.5) | H-alpha monitoring | — | ~7% duty cycle |
| **Distefano+2026, Gaia DR3 flares** [arXiv:2609.20417](https://arxiv.org/abs/2609.20417) (A&A 714, A504) | 474,026 `rotmod` stars | Outliers with simultaneous **brightening + blueing** in G/BP/RP | Consistency criteria vs instrumental/calibration artefacts | 3,217 flares on 2,818 stars; 29 hyper-flares A(G) ≥ 0.75 mag, mostly M dwarfs |
| **Gaia DR4 `vari_flaring_star`** [arXiv:2612.02744](https://arxiv.org/abs/2612.02744) | 18.3M magnetically active candidates | Same method, plus a quiet-state model (sinusoid or clipped mean) | Amplitudes are lower limits | **89,355 flaring stars**. Input CMD cut includes BP-RP ≥ 1.7 with M_G limits, so UCDs can be included. **Cross-match is mandatory.** |
| **Petrucci+2024 TESS** [arXiv:2311.13591](https://arxiv.org/abs/2311.13591) | 208 UCDs M4-L4, 20 s / 2 min | AltaiPony | Visual + criteria | 778 flares on 103 UCDs (49.5%). Flaring fraction peaks M4-M6 and declines M7-L4. **No flares L1-L4.** Durations: minutes to ~1.7 h for superflares. |
| **Murray+2022 SPECULOOS-S** [arXiv:2204.10417](https://arxiv.org/abs/2204.10417) | 154 objects ≤ 0.2 Msun, M4-L0 | Automated + manual | Injection-recovery down to 1% amplitude | 234 flares on 85 objects; M5-M7 flare most often; high-energy flares absent on the reddest |
| **Paudel+2018 K2** [arXiv:1803.07708](https://arxiv.org/abs/1803.07708) | 10 UCDs M6-L0, 1-min | — | — | 283 flares; FFD slopes 1.3-2.0, shallower for cooler stars |
| **Paudel+2020 K2 L dwarfs** [arXiv:2004.10579](https://arxiv.org/abs/2004.10579) | 45 L dwarfs, 30-min | — | — | 11 flares on 9 L dwarfs (to L5). Predicted 1e33 erg flare **every ~2.4 yr**, 1e34 erg every ~7.9 yr per early/mid-L dwarf |
| **Medina+2020 TESS** [arXiv:2010.15635](https://arxiv.org/abs/2010.15635) | 125 single M dwarfs 0.1-0.3 Msun within 15 pc | — | Sensitivity-corrected FFD, alpha = 1.98 | H-alpha emitters (26%): log R31.5 = -1.30 (0.05 flares/day above 3.16e31 erg) |
| ZTF M-dwarf flares: SNAD [arXiv:2404.07812](https://arxiv.org/abs/2404.07812); ZTF DR17 [arXiv:2510.24655](https://arxiv.org/abs/2510.24655) | ZTF | ML / anomaly detection | Visual | 134 and 1,229 flares; frequency peaks near M4-M5. UCD-specific ZTF flare work not found; [arXiv:2605.02216](https://arxiv.org/abs/2605.02216) is rotation only. |
| LAMOST | — | — | — | Single events only: M4 flare in DR7 [arXiv:2203.02292](https://arxiv.org/abs/2203.02292); prominence eruption [arXiv:2411.11076](https://arxiv.org/abs/2411.11076); Kepler-field flaring M dwarfs [arXiv:1610.04541](https://arxiv.org/abs/1610.04541); MRS H-alpha variability in *solar-like* stars [arXiv:2511.21511](https://arxiv.org/abs/2511.21511). **[UNVERIFIED]** I could not locate a systematic "LAMOST MRS H-alpha flare survey" of M dwarfs or UCDs. LAMOST barely reaches UCDs in any case. |

### 2.1 Comparing to our numbers **[DERIVED]**
- Our raw rate: 9 events at z <= -10 in ~281,000 epochs = **3.2e-5 per epoch** (recompute with only valid, G_RP < 15.5 epochs as the denominator).
- Hilton's M7-9 duty cycle of 3% would predict ~8,000 flaring epochs if our sensitivity matched SDSS's. We are ~1,000x lower. That is consistent with our only sensing the extreme ≥10x tail (Sect. 1.2) and with the lower H-alpha sensitivity of RP at R~30-100. It does **not** mean UCDs flare less.
- The symmetric |z| >= 5 tails mean individual moderate flares are invisible. The *population* excess can still be measured statistically: count N(z < -t) − N(z > +t) as a function of t. This is Hilton's FDR logic, with the absorption tail as the null.
- A valid literature comparison needs an injection-recovery map of the Gaia pEW response to a known true-EW increase. That gives the duty cycle *above a physical threshold* (e.g. ΔEW_true > 50 Å). The only directly comparable literature unit is "fraction of epochs in flare" (Hilton 2010, Schmidt 2007).

---

## 3. What would be new and publishable (realism-checked)

| Idea | Novelty (checked) | Realism with our data | Verdict |
|---|---|---|---|
| **A. First all-sky *spectroscopic* H-alpha flare duty cycle for UCDs vs Teff, with simultaneous G/BP/RP per event** (H-alpha-only vs continuum flares) | No `ap_xp_epoch` population study found (Sect. 0). Hilton's M7-9 bin is small. DR4 `vari_flaring_star` is photometric only. | Good: ~281k epochs, FDR on mirrored tails, simultaneous photometry already in hand. Limit: the threshold is high, so we measure the *extreme-event* duty cycle. | **Best angle.** A short paper, achievable in 2 weeks. Copy the Hilton 2010 method. |
| B. Catalogue of extreme H-alpha events with H-alpha/continuum ratio (impulsive vs gradual phase), cross-matched to `vari_flaring_star` | Partly overlaps DPAC photometric flares; the H-alpha-dark subset is new | Small N (9 so far) | Fold into A. |
| C. Accreting young BDs **outside known SFRs** ("Peter Pan"-like, e.g. WISE J0808-6443, 45 Myr, [arXiv:1703.04544](https://arxiv.org/abs/1703.04544); [arXiv:2001.05030](https://arxiv.org/abs/2001.05030)) | High value. DR3 XP all-sky YSO H-alpha accretion work exists for *mean* spectra ([arXiv:2505.04699](https://arxiv.org/abs/2505.04699)). Heiter cites "Delfini et al. 2025" H-emitter YSOs; **[UNVERIFIED]** whether that is the same paper. | Recurrent-emission sources plus AllWISE W1-W2/W3 excess (already cached in `data/cache/allwise_*`) plus membership (BANYAN-style). Expect few objects. | Strong secondary angle; run as a filter on A's output. |
| D. Flares on L dwarfs | Few known (Paudel 2020; TESS found none at L1-L4) | **[DERIVED]** 1e33 erg flare per ~2.4 yr × H-alpha visibility of order 1 h gives a duty cycle of ~5e-5. Times ~50 epochs and a few hundred bright L dwarfs, that is ~1 expected event, and G_RP < 15.5 limits the sample to the nearest L dwarfs. | Opportunistic only. |
| E. EW variability amplitude (R_EW) vs Teff/age across M7-L, like Kruse/Bell | New for Gaia | Needs per-epoch errors we trust (×1.29 inflation) and template offsets removed. Feasible as a by-product. | Add a figure to A. |

---

## 4. Contaminants and artefacts to rule out (per event)

1. **Archive/processing**: use the `APValuesHalpha` fix file, not zeroed archive EWs. Check for duplicate sources within 120 mas (118,920 pairs in DR4; see `00-research-summary.md`). Look for template mismatch near (BP-RP)0 ~ 2.5 (Frémat Fig. 8). Watch for correlated-noise "wiggles" at low flux.
2. **Cosmic rays / single-CCD hits**: RP is a single 4.4 s CCD exposure per transit. A CR on the H-alpha samples mimics emission. Tests: is the feature width consistent with the RP LSF; does it reappear in the paired 106.5 min transit; is there any concurrent BP H-beta/continuum excess. **[UNVERIFIED]** whether per-transit CR flags exist in the epoch XP products.
3. **Blending/crowding in the 3.5" x 2.1" window**: the window orientation follows the scan angle, so a neighbour enters only on some transits. Query `gaia_source` within ~6" (including faint and red objects) and check whether event transits share a scan direction (epoch astrometry has the scan angle). An H-alpha-bright neighbour (YSO, Be star, PN, background CV) can create recurrent "events".
4. **Solar-system objects**: asteroids near the ecliptic crossing the window. Check DR4 SSO epoch tables ([arXiv:2612.04628](https://arxiv.org/abs/2612.04628)) and the IMCCE SkyBoT cone search at the transit epoch. **[UNVERIFIED]** I have not tested SkyBoT on Gaia TCB epochs.
5. **Scan-law/calibration systematics**: test whether events from *different* stars cluster in time or position on the focal plane. Apply the `spurious_signal` filter (see `00-research-summary.md`). Use the absorption-tail mirror as a per-Teff-bin null.
6. **Uncertainty calibration**: inflate sigma (~1.29x per Frémat; recalibrate on our own null). Apply FDR across all ~281k tests (look-elsewhere effect).
7. **Astrophysical impostors**: an unresolved active M-dwarf companion (emission from the companion), a WD+M or CV (strong H-alpha outbursts), or young disk hosts (accretion rather than flare). Check `nss_*` tables, RUWE, and known CV catalogues.
8. **Photometric cross-check**: a flare impulsive phase must show BP/G brightening *with blueing* (Distefano 2026 criterion). H-alpha-only events need the paired transit or archival data to be convincing.

---

## 5. Independent verification routes for a 2014-2020 event

General rule: only continuous monitors (TESS, K2, Evryscope) can catch the *same* flare. Other surveys give the star's flare rate, youth and quiescent level. Convert Gaia epoch times (barycentric TCB, JD-2455197.5 per Heiter Fig. 24) to BJD_TDB; TESS uses BTJD = BJD-2457000.

| Archive | Coverage | Use for UCDs | How |
|---|---|---|---|
| **TESS** | From 2018-07-25; FFIs 30 min in the primary mission, 2-min targets | Same-time flare check if the event falls in a sector; UCDs are faint and 21" pixels blend | `tess-point` for sector visibility; MAST / `lightkurve` / TESScut; prefer 2-min SPOC if the star was a target (e.g. Petrucci or Medina lists) |
| **K2** | 2014-2018, ecliptic campaigns, 30-min and 1-min | Many UCDs observed by Paudel's K2 UCD survey | MAST K2 search by EPIC; `lightkurve` |
| **ZTF** | From 2018-03, dec > -30 | Activity level and flare rate, long-term trends (accretors); same-night simultaneity rare | IRSA ZTF forced-photometry service; DR light curves |
| **ATLAS** | From 2015 (photometry before 2017-05-27 affected by a corrector issue), o/c bands, ~19.7 mag, 4 visits/night | Best chance of same-night coverage | ATLAS forced photometry server (registration) ([TNS AN 2021-7](https://ui.adsabs.harvard.edu/abs/2021TNSAN...7....1S/abstract)) |
| **ASAS-SN** | V 2013-2018, g from 2017; nightly since late 2017 | Only giant flares on UCDs (e.g. ΔV~-9 on an M8, [arXiv:1310.4515](https://arxiv.org/abs/1310.4515)) | Sky Patrol v2 ([arXiv:2304.03791](https://arxiv.org/abs/2304.03791)); repo already has `data/asassn/` |
| **Evryscope** | South, 2-min cadence since 2016 | Superflares on brighter cool stars ([arXiv:1904.10421](https://arxiv.org/abs/1904.10421)); **[UNVERIFIED]** depth probably too shallow for most UCDs | Contact the team or published EvryFlare catalogues |
| **X-ray** | XMM 4XMM serendipitous; Swift XRT/UVOT; **eROSITA eRASS1 2019-12 to 2020-06-11** (overlaps the last ~6 weeks of DR4) ([arXiv:2401.17274](https://arxiv.org/abs/2401.17274)) | Coronal activity level; rare simultaneity | HEASARC Xamin; eROSITA-DE DR1 (western Galactic hemisphere only) |
| **Archival spectra** | SDSS/BOSS (BUD sample), LAMOST | Quiescent EW, youth (Li, low gravity), spectral type | SDSS SkyServer cross-match; LAMOST DR archive |
| **IR excess** | AllWISE | Disk test for accretion interpretation | Already cached in `data/cache/allwise_*.parquet` |

---

## 6. Recommended method (copy Hilton+2010, adapted)

1. Null distribution per Teff bin = mirrored absorption-side residuals (or epochs of inactive UCDs). Inflate sigma first.
2. Benjamini-Hochberg FDR at q = 0.05-0.10 over all epochs → flare-candidate epochs with a controlled false-discovery fraction.
3. Variability criterion: emission epoch flanked by a quiet epoch in the 106.5 min / 4.2 h paired transit (Hilton's V-criteria analogue).
4. Classify each candidate by simultaneous G/BP/RP: continuum flare (brightening + blueing) vs H-alpha-only (gradual phase) vs whole-spectrum change (accretion/extinction).
5. Duty cycle = flare epochs / valid epochs per Teff bin, with binomial errors. Compare to Hilton (3 ± 1% at M7-9) and Schmidt 2007 (5%/2%) **after** injection-recovery to put thresholds on a common true-EW scale.
6. Cross-match the 8,796 UCDs to `vari_flaring_star`, SIMBAD, young-association lists and AllWISE before claiming novelty.
