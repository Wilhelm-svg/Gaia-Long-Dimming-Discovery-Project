# 07. What is a long, deep fader? A decision guide plus three applied leads (2026-12-06)

Scope: fading events lasting weeks to years and deeper than 1 mag in Gaia DR4 epoch photometry (2014-07 to 2020-01). The only data used are archival sources reachable from a laptop: Gaia DR4, AllWISE/CatWISE/unWISE, NEOWISE, 2MASS, ASAS-SN, ZTF, IPHAS/VPHAS+, VSX, plus X-ray catalogues in VizieR.

Conventions (same as `04-trackD`): every claim links to the source I read, usually the abstract or the named section. **[UNVERIFIED]** marks items I could not confirm in a source during this session. **[DERIVED]** marks numbers I computed myself; the script and cached data are named. All source text is paraphrased.

---

## 0. Reference numbers you need before reading any colour change

**Dust in Gaia passbands (corrects the "A_BP/A_RP ~ 1.7-2" prior).** Gaia extinction coefficients depend on the source SED and on the extinction itself. DPAC computes them from the (E)DR3 passbands (Riello+2021) and the Fitzpatrick+2019 law ([Gaia EDR3 extinction-law page](https://www.cosmos.esa.int/web/gaia/edr3-extinction-law)). For the two G/K-type leads below, DR4 GSP-Phot (`gaiadr4.ap_xp`, same passbands and law) gives:

| Sightline (DR4 GSP-Phot) | A0 | A_BP/A_RP | A_RP/A_G | E(BP-RP)/A_G |
|---|---|---|---|---|
| Gaia17akq (Teff 5530 K) | 2.98 | **1.673** | 0.775 | **0.522** |
| Gaia19dss (Teff 4960 K) | 0.57 | **1.675** | 0.757 | **0.511** |

Source: `data/cache/kb07_ap_xp.parquet`, via `scratch/kb07_colour.py` **[DERIVED]**. So for ISM-like dust in front of a G/K star, expect dRP/dG of about 0.76-0.78 and d(BP-RP)/dG of about 0.51-0.52. A value near 2 is too high for Gaia's broad bands. The ratio is higher for hotter SEDs and lower A0, but I did not compute the hot-star value **[UNVERIFIED]**. **Grey occultation gives dRP/dG = 1 and d(BP-RP)/dG = 0.**

**Dust in ZTF/PS1 g, r.** Schlafly & Finkbeiner 2011, Table 6, R_V = 3.1: A_g/E(B-V) = 3.172 and A_r/E(B-V) = 2.271 (PS1) ([arXiv:1012.4804](https://arxiv.org/abs/1012.4804)). That makes dg/dr about 1.40 for ISM dust and 1.0 for grey dimming. Applying PS1 coefficients to ZTF bands is an approximation **[UNVERIFIED]**.

**Gaia windows (the root of most blend artefacts).** Faint-source G photometry is an LSF fit in a 0.35 x 2.1 arcsec (AL x AC) window. BP/RP fluxes are effectively rectangular-aperture photometry in a 3.5 x 2.1 arcsec window. A neighbour closer than about 1.05 arcsec is always blended in BP/RP. One between about 1.05 and 1.75 arcsec is blended only at some scan angles. Elongated or extended sources show scan-dependent pseudo-variability in G but not in BP/RP (Riello+2021, Sect. 9 and App. F, [arXiv:2012.01916](https://arxiv.org/abs/2012.01916)).

**Absolute-magnitude anchors.**
- RCB stars: M_V about -5.2 to -2.6 ([Tisserand+2009, arXiv:0905.3224](https://arxiv.org/abs/0905.3224)), or M_V about -3 at Teff ~5000 K to -5 at ~7000 K ([Clayton 2012, arXiv:1206.3448](https://arxiv.org/abs/1206.3448), Sect. 3).
- CVs in Gaia: CVs lie between the main sequence and the white-dwarf sequence, with a density peak at BP-RP ~0.56, M_G ~10.15. Nova-likes cluster at **M_G = 5.63, BP-RP = 0.37**, the bright blue corner of the CV distribution ([Abril+2020, arXiv:1912.01531](https://arxiv.org/abs/1912.01531), Sect. 3.2).

---

## 1. Decision table

Symbols: ΔG = fade depth; "dRP/dG" and "dE/dG" are slopes of RP change and BP-RP change against G change during the fade (Gaia epoch photometry); "dg/dr" is the ZTF same-night slope.

| Class | Typical depth / duration | Decline / recovery shape | Colour during fade | Gaia CMD position | IR (2MASS/WISE) | Single most discriminating test with our data |
|---|---|---|---|---|---|---|
| **RCB star** | Up to 8 mag ([Clayton 2012](https://arxiv.org/abs/1206.3448)); the maximum carbon-cloud extinction is ~9 mag in V (Clayton 1996, quoted in [Tisserand 2012](https://arxiv.org/abs/1110.6579), criterion 3). Declines recur about every 1000 d typically; R CrB stayed ~2000 d in one decline (Clayton 2012) | Drop of >3 mag in days to weeks, slower recovery over months to years (Clayton 2012) | Amorphous-carbon cloud. A V ~9 mag decline is ~3 mag in J and ~1.6 mag in K; Δ(J-K) from a cloud is up to ~1.4 mag ([Tisserand 2012](https://arxiv.org/abs/1110.6579), criteria 3 and 7). A deep-decline emission spectrum appears (Clayton 2012). No Gaia-band slope found **[UNVERIFIED]** | Supergiant, M_V -2.6 to -5.2 (above) | Every RCB has an IR excess from K to far-IR, shell ~400-1000 K (Clayton 2012), typically ~700 K ([Tisserand 2012](https://arxiv.org/abs/1110.6579)). **Cuts: Sect. 2.1** | **AllWISE [4.6]-[12] vs [12]-[22] cut plus J-H/H-K cut (Tisserand+2020 cuts 1-2)**, combined with M_G <~ -2 |
| **DY Per star** | Very deep, irregular ([Clayton 2012](https://arxiv.org/abs/1206.3448)) | Much slower fading and more symmetric declines than RCBs (Clayton 2012) | **[UNVERIFIED]** | Cool carbon giant, Teff ~3500 K ([Tisserand+2009](https://arxiv.org/abs/0905.3224)); thin-disk kinematics ([Tisserand+2024, arXiv:2309.10148](https://arxiv.org/abs/2309.10148)) | Shells fainter and hotter than RCBs; SEDs like ordinary carbon stars ([Tisserand+2009](https://arxiv.org/abs/0905.3224)); dust properties differ from RCBs ([Crawford+2025, arXiv:2412.16393](https://arxiv.org/abs/2412.16393)) | **Carbon-star flag from DR4 RP spectra** (DR4 LPV catalogue identifies 28,436 carbon stars; [Mowlavi+2026, arXiv:2612.06074](https://arxiv.org/abs/2612.06074)), plus a symmetric slow decline |
| **Nova-like CV, VY Scl low state** | Falls of more than 1 mag; low states last weeks to several years ([Hameury & Lasota 2002, arXiv:astro-ph/0207084](https://arxiv.org/abs/astro-ph/0207084), Sect. 1). Some declines and rises are very slow, e.g. a ~500 d, 4 mag rise of DW UMa (same paper, Sect. 1.1) | Two-state behaviour: flat high state, a low state with flickering, and return to the same high state. No dwarf-nova outbursts in the low state (Hameury & Lasota 2002) | The disc fades and the stars emerge: VY Scl in a low state showed narrow H-alpha, H-beta, He I and Fe II emission plus faint TiO bands from the secondary ([Schmidtobreick+2018, arXiv:1806.00097](https://arxiv.org/abs/1806.00097)). The TT Ari low state was dominated by the two stars (Gänsicke+1999 as summarised by Hameury & Lasota 2002, Sect. 4). So expect mild reddening **[DERIVED expectation]** | **Between MS and WD sequence; NL centroid M_G 5.63, BP-RP 0.37** ([Abril+2020](https://arxiv.org/abs/1912.01531)) | Little or no IR excess at W1/W2 **[UNVERIFIED as a general rule]**. X-ray flux falls by a factor of 2-50 in low states, except BZ Cam, which brightens ([Zemko+2014, arXiv:1409.0939](https://arxiv.org/abs/1409.0939)) | **H-alpha excess (IPHAS/VPHAS r-Hα) or UV excess, plus CMD position below the MS** |
| **Symbiotic star** | Eclipses, obscuration and outbursts in a giant + hot companion binary **[UNVERIFIED depths/durations]** | Long-period (orbital) eclipses; dust obscuration in D-types **[UNVERIFIED]** | Strong emission lines; nebular continuum makes Gaia Teff and [M/H] unreliable ([Merc 2026a, arXiv:2607.12690](https://arxiv.org/abs/2607.12690)) | Red giant (astrometry constrains CMD position reliably; RUWE is not a good binarity flag; Merc 2026a) | S-type SEDs peak at 0.8-1.7 µm, D-type at 2-4 µm, D' nearly flat ([Akras+2019, arXiv:1902.01451](https://arxiv.org/abs/1902.01451)) | **H-alpha emission**, which is detected in nearly all symbiotics in Gaia (Merc 2026a). Also the DR4 `SYST` class: 468 sources, much cleaner than DR3 because synthetic H-alpha photometry removes pulsating red giants. Remaining contaminants are Be stars, PNe and post-AGB stars ([Merc+2026b, arXiv:2612.03528](https://arxiv.org/abs/2612.03528)) |
| **YSO dipper / UXor** | Dippers: discrete fades lasting ~1-5 d, in >20% of CTTS ([Cody+2014, arXiv:1401.6582](https://arxiv.org/abs/1401.6582)). UXors: ΔV up to ~2.3 mag in GM Cep ([Semkov & Peneva 2011, arXiv:1111.2166](https://arxiv.org/abs/1111.2166)); prolonged eclipses also occur ([Grinin & Demidova 2024, arXiv:2403.20065](https://arxiv.org/abs/2403.20065)) | Irregular, repeated minima | Reddening, then **colour reversal (bluer) at deep minimum**, the UXor signature (Semkov & Peneva 2011). DR4 YSO module classifies G vs G-RP slopes into fluctuating accretion (FA), colour-independent (CI) and short-brightening (SB) behaviour ([Audard+2026, arXiv:2612.03491](https://arxiv.org/abs/2612.03491)) | Above the MS (pre-MS), in star-forming regions, within ~5 kpc (Audard+2026) | Class I/II IR excess; WISE-2MASS scheme in [Koenig & Leisawitz 2014, arXiv:1407.2262](https://arxiv.org/abs/1407.2262) (colour thresholds **[UNVERIFIED]** here) | **IR excess (W1-W2, W2-W3) plus membership in a star-forming region or DR4 YSO table** |
| **LPV / dust-enshrouded AGB / LSP** | LSPs appear in about one third of pulsating red giants ([Soszyński+2021, arXiv:2103.12748](https://arxiv.org/abs/2103.12748)). LSP periods and amplitudes **[UNVERIFIED]** | Periodic (LSP) or episodic obscuration on top of pulsation | LSP: a dusty cloud orbits with a companion and obscures the giant once per orbit. About half of ~700 well-sampled LSPs show mid-IR secondary eclipses (Soszyński+2021). The binary origin is debated using Gaia astrometry ([Shariat+2026, arXiv:2604.09767](https://arxiv.org/abs/2604.09767) vs [Iwanek+2026, arXiv:2606.05292](https://arxiv.org/abs/2606.05292)) | Red giant / AGB | Red, often dusty | **DR4 LPV catalogue membership** (4.44 M candidates including LSP and carbon stars; [Mowlavi+2026](https://arxiv.org/abs/2612.06074)) **plus a NEOWISE secondary eclipse** |
| **Disc / debris occultation** | eps Aur: dark, opaque, tilted disc ([Kloppenborg+2010, arXiv:1004.2464](https://arxiv.org/abs/1004.2464)); period and depth **[UNVERIFIED]**. Gaia17bpp: ~4.5 mag, >6.5 yr ([Tzanidakis+2023, arXiv:2306.12409](https://arxiv.org/abs/2306.12409)). VVV-WIT-08: 97% depth (≈3.8 mag **[DERIVED]**), a few hundred days ([Smith+2021, arXiv:2106.05300](https://arxiv.org/abs/2106.05300)). Gaia21bcv: dips up to 3 mag over an ~800 d episode ([Hodapp+2024, arXiv:2312.16367](https://arxiv.org/abs/2312.16367)). ASASSN-21qj: ~500 d optical eclipse ([Kenworthy+2023, arXiv:2310.08360](https://arxiv.org/abs/2310.08360)). Gaia-GIC-1: ongoing irregular dimming ([Tzanidakis & Davenport 2026, arXiv:2603.10952](https://arxiv.org/abs/2603.10952)) | Usually one smooth event (VVV-WIT-08 was the only event in 17 yr; Gaia17bpp had none of similar depth in 66 yr). Some are clumpy multi-dip episodes (Gaia21bcv, ASASSN-21qj, Gaia-GIC-1) | **Grey to mildly chromatic.** VVV-WIT-08 was remarkably achromatic in V, I, Ks. Gaia17bpp had shallow reddening on ingress and egress, with W1-W2 *bluer* by ~0.2 at minimum. ASASSN-21qj was wavelength-dependent. Gaia21bcv was redder in W1-W2 during the episode | Giants (Gaia17bpp M0 III; VVV-WIT-08 late-type giant) or young or MS stars (ASASSN-21qj Sun-like, ~300 Myr; Gaia21bcv K5 above the ZAMS; Gaia-GIC-1 young F star) | Often no IR excess before. ASASSN-21qj had a 1000 K IR brightening at ~4% of L*, for ~1000 d, starting 2.5 yr before the optical eclipse (Kenworthy+2023); its NEOWISE excess appeared with dust at ~0.2 au ([Marshall+2023, arXiv:2309.16969](https://arxiv.org/abs/2309.16969)). Gaia-GIC-1 has been IR-bright for >4 yr, ~900 K dust | **NEOWISE W1/W2 light curve through the event**: flat (cold occulter), IR brightening (debris or warm dust), or IR dimming (the occulter also covers the star in the IR) |
| **Long-period eclipsing binary** | ASASSN-21co: 0.6 mag V eclipse, P = 11.9 yr, two M giants ([Rowan+2021, arXiv:2107.00662](https://arxiv.org/abs/2107.00662)). It was listed in the task as a disc case, but it is a detached EB | Strictly repeating, symmetric or flat-bottomed (ASASSN-21co asymmetric because of rotational variability) | Set by the components' Teff contrast | Giants for decade-long periods | Photospheric | **Find the previous or next eclipse at the same depth and duration** (ASAS/ASAS-SN/DASCH; DR4 `vari_eclipsing_binary`) |
| **Gaia artefact** | Any | Often isolated single-transit outliers, or "fades" visible in only one band | BP/RP-only jumps: a neighbour enters the 3.5 x 2.1 arcsec window, or there is contamination from a bright source at the same AC coordinate (Riello+2021). Scan-angle signals come from optical pairs <0.5 arcsec and galaxy cores ([Holl+2023, arXiv:2212.11971](https://arxiv.org/abs/2212.11971)). Faint-end BP/RP flux is biased; Riello+2021 recommend working in flux space. Strong colour variation corrupts astrometry through PSF chromaticity ([Tisserand+2024, arXiv:2309.10148](https://arxiv.org/abs/2309.10148)) | Can be anywhere | WISE beam ~6 arcsec mixes neighbours (project note in `src/vet_chain.py`) | **Same fade in an independent survey (ZTF/ASAS-SN) at the same epoch, and the same fade in G, BP and RP after removing per-transit outliers** |

---

## 2. Short notes per class

### 2.1 RCB and DY Per: the WISE/2MASS selection cuts, with numbers

**Tisserand 2012** (WISE-PDR1 + 2MASS, 52 known RCBs, ~77% efficiency, 1602 candidates) ([arXiv:1110.6579](https://arxiv.org/abs/1110.6579), Sect. 3). Required: detection in all 4 WISE bands and in J, H, K. Then:
1. 0.75 < [4.6]-[12] < 3.0 and [12]-[22] < 1.3.
2. Near-IR excess cut, by Galactic latitude A: b>2°, B: 1≤b<2°, C: b<1°. (H-K) > [0.2, 0.32, 0.5]. If (H-K) ≤ [0.8, 0.92, 1.1], require (J-H) < (H-K) + [0.2, 0.28, 0.4]; otherwise require (J-H) < (5/3)(H-K) - 1/3.
3. [4.6]-[12] > 1.8([12]-[22]) + 0.03.
4. Brightness: (5/8)(J-K) + 4 < K < (5/8)(J-K) + 12.
5. Mira rejection: J-K ≤ 2.25 if J-[12] < 6; J-K ≤ 0.61(J-[12]) - 1.43 if J-[12] ≥ 6.

**Tisserand+2020** (WISE All-Sky + 2MASS, 102 known RCBs, ~85% efficiency, 2356 candidates). This was published inside A&A 635, A14 ([arXiv:1809.01743](https://arxiv.org/abs/1809.01743), Sect. 2.2; the standalone [arXiv:1809.01474](https://arxiv.org/abs/1809.01474) was withdrawn and merged into it).
- Cut 0: [12] < 12 and valid detections in all 7 bands.
- Cut 1: the 2012 J-H vs H-K cut, unchanged. It rejects the classical carbon-star locus at J-H ~0.6, H-K ~1.2.
- **Cut 2: 1.1 < [4.6]-[12] < 3.5, and 0 < [12]-[22] < 1.35, and [4.6]-[12] ≥ 1.5([12]-[22]) + 0.05.**
- Cut 3: J-K ≤ 2.2 if J-[12] < 6; J-K ≤ (3(J-[12]) - 7)/5 if J-[12] ≥ 6.
- Cut 4 (Galactic): [12] ≤ -1.53([12]-[22]) + 10.76.
- Cut 5: 0.68(J-K) + 4.0 ≤ K ≤ 0.68(J-K) + 13.0 (Galactic).
- Cut 6: [3.4]-[4.6] > 0.2.
- Cut 7: 2MASS-WISE association distance < 1 arcsec if [12] > 4.
- Bright-source [4.6] correction: [4.6]corr = 0.83 x [4.6]cat + 1.09 for [4.6]cat < 6.35.
- They deliberately used single-epoch WISE All-Sky rather than AllWISE, because RCBs vary by ~0.5 mag at 3 µm and AllWISE mixes cryogenic and post-cryogenic photometry.

**Tisserand+2024** ([arXiv:2309.10148](https://arxiv.org/abs/2309.10148), [arXiv:2309.10139](https://arxiv.org/abs/2309.10139)) are Gaia DR3 papers on 3D distribution, RV amplitudes and dust-production rate. I found **no new WISE colour cut** in their abstracts **[UNVERIFIED: full text not read]**. Their key practical result: many RCB astrometric solutions are invalid because Gaia's PSF shape and centroid depend on colour, and any star with strong time-dependent colour changes is similarly affected. **Do not use parallax or RUWE at face value for a strongly reddening fader.**

Spectra and temperatures: RCBs have weak or absent Balmer lines and CH, strong C I, and C2/CN in cool stars (Clayton 2012). Classes are Cold (4000-6800 K), Warm (6800-8500 K) and Hot (>15000 K) (Tisserand+2020). DY Per stars are ~3500 K carbon stars (Tisserand+2009). Their isotope ratios hint at a link to RCBs ([Bhowmick+2018, arXiv:1802.06846](https://arxiv.org/abs/1802.06846)).

### 2.2 VY Scl low states
VY Scl stars are bright NLs that occasionally drop by more than a magnitude and do not show the dwarf-nova outbursts expected in that state. Their low states last weeks to several years (Hameury & Lasota 2002). Several are SW Sex stars at maximum. Hameury & Lasota argue for magnetic white dwarfs. Practical tests with our data:
- the CMD position below the MS (Abril+2020);
- H-alpha or UV excess in IPHAS/VPHAS;
- an X-ray counterpart. The eRASS1 50%-completeness limit is F(0.5-2 keV) > 5e-14 erg/s/cm², western Galactic hemisphere only ([Merloni+2024, arXiv:2401.17274](https://arxiv.org/abs/2401.17274)). An X-ray non-detection of a distant NL is weak evidence.

### 2.3 Symbiotics
The DR4 `SYST` class (468 sources, 75 new) and H-alpha are the fastest discriminators (Merc+2026b). DR3/FPR Teff and [M/H] are unreliable for symbiotics (Merc 2026a). Gaia18aen was the first symbiotic discovered by Gaia ([Merc+2020, arXiv:2009.14709](https://arxiv.org/abs/2009.14709)). A symbiotic needs a giant: any fader with M_G well below the giant branch is excluded.

### 2.4 YSOs
Most dippers are far too fast for our weeks-to-years window (Cody+2014). The relevant YSO case is the UXor long minimum with colour reversal. DR4's YSO table (218,341 sources, peak-to-peak G amplitude 0.02-5 mag, with G vs G-RP slope classes; Audard+2026) is the first cross-check.

### 2.5 Disc occultations
These have three different IR behaviours, and that is the most useful split:
- no IR change (Gaia17bpp, which was even bluer in W1-W2 at minimum);
- IR brightening before or during the event (ASASSN-21qj, Gaia-GIC-1);
- IR reddening during the episode (Gaia21bcv).

VVV-WIT-08's authors propose that these systems, plus two earlier examples, form a broad class of long-period EBs in which a giant is occulted by a circumsecondary disc (Smith+2021).

### 2.6 Artefacts: checklist
1. A neighbour within 1.75 arcsec makes BP/RP blends scan-angle dependent; within 1.05 arcsec they are always blended (Riello+2021).
2. Optical pairs <0.5 arcsec and galaxy cores produce scan-angle signals and spurious periods. `gaia_source` was not filtered for these in DR3 (Holl+2023). DR4 has a `gaiadr4.spurious_signal` table (used in `src/` code). I have not read its documentation **[UNVERIFIED content]**.
3. Faint end: BP/RP below S/N ~5 per transit are biased; fit in flux space (Riello+2021).
4. Per-transit RP or BP jumps of >1 mag relative to G are contamination, not astrophysics. All three leads below show 1-3 such RP outliers.
5. Science Alerts have very few false positives; per-transit photometry is precise to 1% at G=13 and 3% at G=19 ([Hodgkin+2021, arXiv:2106.01394](https://arxiv.org/abs/2106.01394)).
6. Confirm the event in ZTF (dec > -30) or ASAS-SN (G < ~17). Model ASAS-SN dilution from neighbours explicitly.

---

## 3. Applying the guide to the three leads

Data for all three: Gaia DR4 `gaia_source`, `ap_xp`, `ap_class` (`data/cache/kb07_gs|ap_xp|ap_class.parquet`); DR4 epoch photometry (`data/lc/<id>.parquet`); alert light curves (`data/kb07_<name>_alert_lc.csv`, from `https://gsaweb.ast.cam.ac.uk/alerts/alert/<NAME>/lightcurve.csv`); IRSA 2MASS `fp_psc`, AllWISE `allwise_p3as_psd`, IRSA SFD dust service; VizieR (Harvard mirror) CatWISE2020, unWISE, IPHAS DR2, VPHAS+ DR2, eRASS1, 2SXPS, 4XMM-DR13, 2RXS, CSC2; VSX API. Scripts: `scratch/kb07_*.py`. Colour slopes: `scratch/kb07_colour.py 4` (BP and RP flux/error > 4; per-transit outliers with |ΔRP-ΔG| or |ΔBP-ΔG| > 1 mag removed; bootstrap errors). CDS (SIMBAD, VizieR Strasbourg) returned HTTP 404 throughout, so **no SIMBAD non-match is claimed**.

### 3.1 Gaia17akq (Gaia DR4 5959498364248569088; l = 346.06°, b = -3.34°)

**Light curve** (alert CSV + DR4 epochs):
- baseline G = 17.92-18.00 from 2014-09 to 2015-10;
- slow decline from 2016-01 (18.03) to 2016-10 (19.1), then 19.46 in 2017-02;
- **partial recovery to 18.84 in 2017-03**;
- deepest at 19.74 in 2017-07, then 19.30 in 2018-02 and 18.32 in 2018-08;
- 18.1-18.3 in 2019, and flat at 17.98-18.06 from 2020 to 2023-10.

So it is **one ~2.5 yr event, 1.8 mag deep, with two minima about 5 months apart**, and no other event in 9 years **[DERIVED]**.

**Colour:**
- dRP/dG = **0.895 ± 0.032**; d(BP-RP)/dG = **0.28 ± 0.11**, from 45 epochs, max ΔG 1.28;
- ISM expectation on this sightline is 0.775 and 0.522;
- so the fade is **chromatic but about half as reddening as ISM dust**: grey is excluded at ~3σ and ISM-like at ~4σ in dRP/dG **[DERIVED]**. Low-S/N BP is biased bright, so the BP-RP slope may be underestimated, but dRP/dG uses well-measured bands.

**Star:**
- GSP-Phot: Teff 5530 K (5230-5910), logg 3.83, A_G 2.32, distance 3.41 kpc (3.08-3.75), M_G 3.49 (3.25-3.67);
- FLAME: R 2.1 R☉, L 3.4 L☉, i.e. a reddened G-type subgiant-like star;
- parallax 0.264 ± 0.119 mas (2.2σ), RUWE 0.99, `ipd_frac_multi_peak` 0;
- SF11 total E(B-V) on the sightline is 1.07 (IRSA DUST), consistent with GSP-Phot E(B-V) 0.84.

**IR:**
- 2MASS (1999): J 15.758, H 15.166, K 14.878 (AAA), J-K 0.88. With GSP-Phot A_J - A_Ks = 0.54, intrinsic J-K is about 0.34, which is photospheric for a G star **[DERIVED; intrinsic colour UNVERIFIED]**.
- CatWISE2020 (mean epoch 2015-06, pre-fade): W1 14.99, W2 15.13. unWISE: W1 14.99, W2 14.92. So K-W1 ≈ -0.1 and W1-W2 ≈ 0 ± 0.15: **no warm-dust excess before the event**.
- Both WISE positions sit 2.4-2.5 arcsec from Gaia, so they are partly blended with the neighbours at 4.6 arcsec (G 20.4) and 7.2 arcsec (G 15.8).
- AllWISE has no source within 3 arcsec; the nearest is at 7.0 arcsec (W1 11.6, the bright neighbour). W3/W4 are undetected.

**Other data:** no X-ray source within 15 arcsec in eRASS1 (this sky is in eRASS1-DE), 2SXPS, 4XMM-DR13, 2RXS or CSC2. VSX lists VAR only. Not in IPHAS or VPHAS DR2 within 4 arcsec.

| Class | Verdict | Why |
|---|---|---|
| Disc / dust-cloud occultation (Gaia17bpp / Gaia21bcv / ASASSN-21qj-like) | **Most consistent** | Single long smooth event with sub-structure, mildly chromatic like Gaia17bpp's shallow reddening, star not obviously young or evolved, no prior W1-W2 excess (like ASASSN-21qj before its event) |
| UXor-type YSO long minimum | Possible, weak | Needs a star-forming region and IR excess. W1-W2 ≈ 0 argues against a Class II disc. Membership was not tested |
| RCB / DY Per | **Disfavoured** | Decline too slow (~9 months to fall 1 mag, versus days to weeks). No W1/W2 excess, while every RCB has an IR excess from K outward. At M_V ~ -3, A_G = 2.3 implies ~54 kpc **[DERIVED]**, inconsistent with the parallax at ~2σ and with the colours |
| VY Scl / CV | Inconsistent | Red G-type SED, reddening during the fade, CMD not between MS and WD |
| Symbiotic, LPV/LSP | Inconsistent | No giant (M_G ~3.5), no periodicity |
| Long-period EB | Untestable yet | A 1.8 mag, 2.5 yr eclipse of a G star needs a huge occulter, which is the disc case. No repeat in 2014-2023, so P > ~9 yr if periodic **[DERIVED]** |
| Artefact | Unlikely | Smooth over ~20 transits in G, BP and RP. Neighbours are faint or >4.6 arcsec. Only 1-2 RP-only outliers, removed |

**Decisive next test.** Get a **W1/W2 light curve for 2014-2024**. The test is whether W1 dims (and by how much compared with G), brightens (warm debris, as in ASASSN-21qj), or stays flat during 2016-2018.

The NEOWISE-R single-exposure table has **no detections within 6 arcsec** of the target. The service itself works: re-running a cached query for another source returned 336 rows today (`scratch/kb07_final_checks.py`). At W1 ≈ 15 in this crowded field, the target is too faint or too confused for single-exposure extraction. So the time-resolved measurement has to come from **unWISE/unTimely time-resolved coadds** (catalogue reference **[UNVERIFIED]**), or forced photometry on the NEOWISE coadds at the Gaia position, with the 7.2 arcsec neighbour modelled. I have not obtained this light curve; the IR behaviour during the event is the missing evidence. The single-exposure query, for reference:

```sql
-- IRSA TAP https://irsa.ipac.caltech.edu/TAP (sync)
SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame
FROM neowiser_p1bs_psd
WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 260.523103, -42.458353, 0.0022222)) = 1
```

Retry it, or use the unTimely catalogue or NEOWISE coadds. The 7.2 arcsec G = 15.8 neighbour will blend in the 6 arcsec WISE beam, so model it. A second, cheaper test: compare the Gaia alert-page epoch BP/RP spectra (shown per epoch on the alert page) at 2017-07 minimum and at baseline. This gives the chromaticity across the whole XP range and shows whether any H-alpha emission appears.

### 3.2 Gaia19apf (Gaia DR4 6129723521808742656; l = 295.16°, b = +12.33°)

**Light curve.** Baseline G 16.4-16.8. The fade episodes are:
1. 2016-08 to 2017-05: to G 18.3, ~9 months;
2. a one-epoch dip to 17.82 in 2017-09;
3. **2018-09 to 2020-09: gradual 18-month decline to G 20.05 (2020-03, 3.5 mag deep), then recovery in ~6 months**;
4. ≤1 mag dips in 2023-03 to 2023-07.

Between episodes it returns to the same 16.5-16.8 level (2018 and 2021-2022). DR3 classifier label: "S" (short-timescale), score 0.50 (VizieR I/358).

**Colour:** dRP/dG = **0.917 ± 0.026**, d(BP-RP)/dG = **0.137 ± 0.037** (109 epochs, max ΔG 2.15). That is mild reddening, about a quarter of the ISM-dust slope **[DERIVED]**. GSP-Phot failed: A0 = -0.10, logposterior -186, so there is no source-specific dust slope.

**Star:**
- High-state BP-RP 0.24;
- DSC: specmod P(quasar) = 0.999, combmod 0.675; OA label STAR_OBA;
- parallax 0.318 ± 0.040 (8σ), pm 7.19 mas/yr, RUWE 0.99. It is therefore Galactic: the DSC "quasar" label reflects a blue, non-stellar XP spectrum.
- SF11 total E(B-V) 0.10. Using DR4 GSP-Phot ratios A_G/E(B-V) ≈ 2.8 and E(BP-RP)/E(B-V) ≈ 1.45 gives A_G ≈ 0.29 and (BP-RP)0 ≈ 0.09;
- distance 3.1 kpc, or 2.7 kpc if the DR4 `tentative_parallax_bias` (-0.053 mas) is subtracted (sign convention **[UNVERIFIED]**);
- so **high-state M_G ≈ 3.8-4.1 and low-state M_G ≈ 7.3-7.6** **[DERIVED]**. That is ~2 mag below the MS at that colour (MS locus value **[UNVERIFIED]**), and 1.5-1.8 mag brighter and 0.3 bluer than the Abril+2020 NL centroid: **in the bright, blue NL corner of the CV region**.

**IR:**
- CatWISE2020 (2015-03): W1 16.20, W2 16.17 (W1-W2 0.02), so no IR excess;
- 2MASS J 16.31 (A); H and K are U/D quality and unusable;
- AllWISE has no source within 3 arcsec (nearest 6.7 arcsec, the neighbour).

**Neighbour:** one Gaia source within 20 arcsec at G < 19, at 6.7 arcsec, with G 16.43 and BP-RP 0.98.

**ASAS-SN V/g (Sky Patrol v3):** baseline g ~16.3; g 16.8-17.0 in 2019-2020 while Gaia was at 18-20. That faint plateau matches the neighbour alone, which is fully inside the ASAS-SN PSF (expected g ≈ 16.85 for G 16.43 at BP-RP 0.98 **[DERIVED, colour transform UNVERIFIED]**). ASAS-SN limits are 16.5-17.0, so the deep states are censored. **ASAS-SN independently confirms the 2018-2019 decline, diluted by the neighbour**, so the fade is not a Gaia artefact.

**X-ray:** no eRASS1 source within 15 arcsec (the source is in eRASS1-DE sky), and none in 2SXPS, 4XMM-DR13 or 2RXS. That is weak evidence at 3 kpc, given the 5e-14 limit.

| Class | Verdict | Why |
|---|---|---|
| **NL CV in VY Scl low states** | **Most consistent** | Repeated 1.8-3.5 mag low states lasting months to ~2 yr with returns to the same high state; blue; M_G ≈ 4, between MS and WD in the NL corner; no IR excess; mildly redder in the low state, as expected when the secondary emerges; QSO-like (blue, featureless) XP classification |
| Dust occultation of a hot subluminous star | Not excluded | Mild chromaticity is compatible with large grains, but three recurrent independent episodes favour an intrinsic state change |
| RCB | Inconsistent | No W1/W2 excess, M_G ≈ 4 instead of -3 to -5, slow declines |
| YSO / UXor | Inconsistent | b = 12°, z ≈ 0.6 kpc **[DERIVED]**, no IR excess |
| Symbiotic, LPV | Inconsistent | No giant (blue, M_G ≈ 4, G-W1 ≈ 0.3) |
| Artefact | Excluded | Confirmed by ASAS-SN; consistent in G, BP and RP |

**Decisive next test: H-alpha emission.** The source lies outside IPHAS and VPHAS (b = 12°), and ESP-ELS gave no H-alpha pEW (`ew_espels_halpha` is null). Do this:
1. Pull the DR4 mean and epoch RP spectra (Gaia archive DataLink for source_id 6129723521808742656; also displayed on the alert page). Look for an H-alpha bump in high and low states; VY Scl low states show narrow Balmer emission (Schmidtobreick+2018).
2. Search the 2021-2026 ASAS-SN g high-state data (~3,900 epochs, diluted by the 6.7 arcsec neighbour) for an orbital signal near 3-4 h. VY Scl itself has P = 3.84 h (Schmidtobreick+2018), and Hameury & Lasota 2002 discuss VY Scl stars with 3-4 h periods.
3. GALEX: no GUVcat_AIS source (VizieR II/335/galex_ais) within 5 arcsec of any of the three leads. I did not check whether AIS covers these positions, so this is not a UV non-detection.

A spectrum showing Balmer/He I emission would settle the class. None exists in the archives I could reach.

### 3.3 Gaia19dss (Gaia DR4 4268452092069152000; l = 36.29°, b = -1.85°; VSX NL/VY:)

**Light curve:**
- 2015-2018 G 18.2-18.8, with a slow 0.5 mag decline;
- **fast drop from G 18.98 (2019-05) to 20.0 (2019-08)**;
- low state G 19.8-20.5 until at least 2023-09 (alert CSV).

**ZTF (IRSA light-curve API; 369 r and 236 g good epochs) adds what Gaia cannot:**
- r 18.3-18.5 in 2018;
- decline 2019-06 to 2019-10 to r ≈ 20.0;
- low state r ≈ 19.8-20.8 until 2024-09, with a temporary rise to r ≈ 19.1 in 2022-02;
- **recovery from 2024-10 to 2025-06 to r ≈ 18.2-18.4, g ≈ 18.9-19.1**.

So the **low state lasted ~5 years and the source returned to its original level**. VY Scl morphology fits.

**Colour:**
- Gaia: dRP/dG = 1.09 ± 0.10, d(BP-RP)/dG = -0.14 ± 0.12. The fade is **grey**; the ISM slope of 0.51 is excluded at >5σ **[DERIVED]**.
- ZTF g-r: 0.78 before the fade, 0.66 in the low state (median g error 0.16, near the limit, so possibly biased blue), and 0.64 after recovery. That is no reddening, against +0.6-0.7 expected for a 1.7 mag ISM-dust fade **[DERIVED]**.

**Star:** parallax 0.721 ± 0.135 (5.3σ), so d ≈ 1.4 kpc. RUWE 1.05. GSP-Phot (which assumes a normal star): Teff 4960, logg 4.78, [M/H] -1.6, A_G 0.46, M_G 6.95. SF11 total E(B-V) is 3.08 along this plane sightline. Two readings **[DERIVED]**:
- (a) a normal K star with A_G 0.46: M_G ≈ 7.2 at (BP-RP)0 ≈ 1.0, about 1 mag subluminous;
- (b) an NL with intrinsic BP-RP ≈ 0.37: E(BP-RP) ≈ 0.87, A_G ≈ 1.7, and M_G ≈ 6.0, close to the NL centroid (5.63).

**Emission-line and UV evidence (new here).** Field locus = quadratic fit to stars within 3 arcmin on the same sightline (`scratch/kb07_iphas.py`; [IPHAS DR2, Barentsen+2014, arXiv:1406.4862](https://arxiv.org/abs/1406.4862); VPHAS+ DR2, VizieR II/341):
- IPHAS DR2 (2007-06, high state): r = 18.28, r-i 0.67, **r-Hα 0.48**. The locus gives 0.31, so the excess is **+0.17 mag (3.5 σ_field); 0 of 261 field stars are as extreme**.
- VPHAS+ DR2: **r-Hα 0.62 vs locus 0.23, excess +0.39 mag (8.5σ; 0 of 335)**.
- VPHAS+ DR2: **u-g = -0.58 vs locus +0.52 at g-r = 1.02, a UV excess of 1.1 mag (6.8σ; 0 of 106)**.

**Field:**
- neighbours at 2.6 arcsec (G 20.9), **3.6 arcsec (G 19.15, BP-RP 3.8, RP 17.76, brighter than the target in RP)**, and 12.3 arcsec (G 14.09, BP-RP 5.4). The 12.3 arcsec star is VSX's ZTF J190408.09+020844.7, SR, P = 33.8 d.
- IPHAS resolves the 3.6 arcsec star separately (r 20.06, r-i 1.94), so it does not produce the target's H-alpha or UV excess.
- WISE is useless here: the unWISE source at 3.7 arcsec (W1 ≈ 12.8) is the red neighbour. There is no 2MASS source within 3 arcsec.

**X-ray:** this sky is not in eRASS1-DE. Nothing within 15 arcsec in 2SXPS, 4XMM-DR13, 2RXS or CSC2.

| Class | Verdict | Why |
|---|---|---|
| **NL CV in a VY Scl low state** | **Most consistent** | Fast drop, ~5 yr low state, full return; grey or slightly bluer fade; strong H-alpha excess in two independent surveys; 1.1 mag UV excess; M_G ≈ 6 if reddened to an NL colour |
| Disc occultation of a K dwarf | Disfavoured | Possible for a grey fade, but it does not explain H-alpha and UV excess |
| YSO (accreting CTTS) | Possible but disfavoured | H-alpha and UV excess fit, but the star is not above the MS in either reading, and there is no IR data (WISE confused) |
| RCB, DY Per, symbiotic, LPV | Inconsistent | No giant: M_G 6-7 at 1.4 kpc; a giant would need A_G ≈ 7.7, which contradicts BP-RP 1.24 **[DERIVED]** |
| Artefact | Excluded | Fade confirmed independently by ZTF, with a matching recovery in 2024-25 |

**Decisive next test.** A spectrum is the only clean decider (Balmer and He I emission plus a K/M secondary would confirm an NL in a low state; an F-K photosphere with forbidden lines and Li would point to a YSO). From archives:
1. **ZTF forced photometry** (IRSA ZFPS) for unbiased low-state g-r.
2. Orbital period: done, inconclusive. A Lomb-Scargle search of 168 high-state ZTF r epochs (2018-19 and 2025, season medians removed; `scratch/kb07_final_checks.py`) peaks only at 0.4998 d, the half-day sampling alias, so there is **no credible orbital period**. The high-state scatter is 0.24 mag rms against 0.05 mag errors **[DERIVED]**. That is strong variability within seasons, consistent with but not proof of NL flickering. A dense, high-cadence data set would be needed.
3. The Gaia DR4 RP epoch spectra (DataLink) to see whether the H-alpha bump strengthens relative to the continuum in the 2019 low state.

---

## 4. What is still missing (honest limits)

- **NEOWISE light curves: not obtained.**
  - Gaia17akq and Gaia19dss have no single-exposure detections within 6 arcsec; the service was verified working. For Gaia17akq the only detection within 8 arcsec is a single 2018-08 point at W1 12.6, which is the bright neighbour.
  - Gaia19apf has 3 low-S/N rows near the W1 limit, which are unusable.
  - The IR behaviour during the events is therefore untested. It is the decisive test for Gaia17akq and needs unTimely or coadd forced photometry.
- No SIMBAD check (CDS down, HTTP 404). VizieR checks used the Harvard mirror only.
- RCB colour slopes in Gaia bands, DY Per absolute magnitudes, LSP period/amplitude ranges, eps Aur period, depth and duration, symbiotic obscuration amplitudes, and the Koenig & Leisawitz numeric cuts are **[UNVERIFIED]**: I did not read the relevant full texts.
- The Tisserand "2024" papers I found are Gaia DR3 studies. I did not find a 2024 WISE colour-cut update.
- None of the three leads has a spectrum. Every classification above is photometric and ranks hypotheses; none is established.

## 5. Sources read (abstract unless a section is named)
Tisserand 2012 [1110.6579](https://arxiv.org/abs/1110.6579) (Sect. 3, full criteria); Tisserand+2020 [1809.01743](https://arxiv.org/abs/1809.01743) (Sect. 2); Tisserand+2009 [0905.3224](https://arxiv.org/abs/0905.3224); Tisserand+2024 [2309.10148](https://arxiv.org/abs/2309.10148), [2309.10139](https://arxiv.org/abs/2309.10139); Clayton 2012 [1206.3448](https://arxiv.org/abs/1206.3448) (Sects. 1-3); Crawford+2025 [2412.16393](https://arxiv.org/abs/2412.16393); Bhowmick+2018 [1802.06846](https://arxiv.org/abs/1802.06846); Hameury & Lasota 2002 [astro-ph/0207084](https://arxiv.org/abs/astro-ph/0207084) (Sect. 1); Schmidtobreick+2018 [1806.00097](https://arxiv.org/abs/1806.00097); Zemko+2014 [1409.0939](https://arxiv.org/abs/1409.0939); Abril+2020 [1912.01531](https://arxiv.org/abs/1912.01531) (Sect. 3); Merc 2026a [2607.12690](https://arxiv.org/abs/2607.12690); Merc+2026b [2612.03528](https://arxiv.org/abs/2612.03528); Merc+2020 [2009.14709](https://arxiv.org/abs/2009.14709); Akras+2019 [1902.01451](https://arxiv.org/abs/1902.01451); Cody+2014 [1401.6582](https://arxiv.org/abs/1401.6582); Semkov & Peneva 2011 [1111.2166](https://arxiv.org/abs/1111.2166); Grinin & Demidova 2024 [2403.20065](https://arxiv.org/abs/2403.20065) (title only); Audard+2026 [2612.03491](https://arxiv.org/abs/2612.03491); Koenig & Leisawitz 2014 [1407.2262](https://arxiv.org/abs/1407.2262); Soszyński+2021 [2103.12748](https://arxiv.org/abs/2103.12748); Shariat+2026 [2604.09767](https://arxiv.org/abs/2604.09767) and Iwanek+2026 [2606.05292](https://arxiv.org/abs/2606.05292) (titles only); Mowlavi+2026 [2612.06074](https://arxiv.org/abs/2612.06074); Kloppenborg+2010 [1004.2464](https://arxiv.org/abs/1004.2464); Tzanidakis+2023 [2306.12409](https://arxiv.org/abs/2306.12409); Smith+2021 [2106.05300](https://arxiv.org/abs/2106.05300); Rowan+2021 [2107.00662](https://arxiv.org/abs/2107.00662); Hodapp+2024 [2312.16367](https://arxiv.org/abs/2312.16367); Marshall+2023 [2309.16969](https://arxiv.org/abs/2309.16969); Kenworthy+2023 [2310.08360](https://arxiv.org/abs/2310.08360); Tzanidakis & Davenport 2026 [2603.10952](https://arxiv.org/abs/2603.10952); Riello+2021 [2012.01916](https://arxiv.org/abs/2012.01916) (Sect. 9, App. F); Holl+2023 [2212.11971](https://arxiv.org/abs/2212.11971); Hodgkin+2021 [2106.01394](https://arxiv.org/abs/2106.01394); Merloni+2024 [2401.17274](https://arxiv.org/abs/2401.17274); Schlafly & Finkbeiner 2011 [1012.4804](https://arxiv.org/abs/1012.4804) (Table 6); Barentsen+2014 [1406.4862](https://arxiv.org/abs/1406.4862) (title only); Gaia EDR3 extinction law [cosmos.esa.int](https://www.cosmos.esa.int/web/gaia/edr3-extinction-law).
