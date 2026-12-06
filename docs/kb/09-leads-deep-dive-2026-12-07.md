# 09. Deep dive on the three open leads: novelty, Gaia19dpn's nature, analogues, occulter limits (2026-12-07)

Leads: Gaia19dpn (Gaia DR4 6099341507268272384), Gaia19bis (5952026151942675328), Gaia17akq (5959498364248569088).

Conventions follow `07-fading-event-physics.md`. **[UNVERIFIED]** marks a claim I could not confirm in a source this session. **[DERIVED]** marks a number I computed; the script is named. A null search result is written as "not found in <what was searched>". It never means "unstudied".

Scripts and raw outputs (all in `scratch/`, cached queries in `data/cache/`):

| Purpose | Script | Output |
|---|---|---|
| SIMBAD TAP cones, VSX, DR4 DR3-match and NSS tables | `deep_novelty.py` | `deep_novelty.txt` |
| Sesame retries (names, Gaia DR3 ids, 2MASS ids) and Harvard SIMBAD TAP | `deep_simbad_retry.py` | `deep_simbad_retry.txt` |
| DR4 `gaia_source`, `ap_xp`, `ap_class`, NSS, variability tables | `deep_ctx.py` | `deep_ctx.txt`, `data/cache/deep_*_3leads.parquet` |
| VizieR per-catalogue cones, first pass (table level) | `deep_vizier.py` | `deep_vizier.txt`, `data/cache/vizier_deep/` |
| VizieR second pass (catalogue level, error detection) | `deep_vizier2.py` | `deep_vizier2.txt` |
| Clusters, HII regions, dark clouds, Sco-Cen members near each lead | `deep_env.py` | `deep_env.txt` |
| Gaia19dpn DR4 epoch photometry during the event | `dpn_epochs.py` | `dpn_epochs.txt` |
| Gaia19dpn UVW and CMD position | `dpn_kin.py` | `dpn_kin.txt` |
| Gaia19dpn BANYAN Σ (separate venv `scratch/_banyan_venv`) | `dpn_banyan.py` | `dpn_banyan.txt` |
| Gaia19dpn occulter constraints | `dpn_occulter.py` | `dpn_occulter.txt` |
| DR4 `phot_ccd_proc_flags` bit 128 vs fade depth | `flag128_check.py` | `flag128_check.txt` |
| Half-year medians of the Gaia19bis and Gaia17akq alert light curves | `bis_lc_summary.py` | `bis_lc_summary.txt` |

---

## 1. Novelty searches

### 1.1 What was searched and what each service returned

| Service | Query | Status this session | Result |
|---|---|---|---|
| SIMBAD TAP, CDS (`https://simbad.cds.unistra.fr/simbad/sim-tap/sync`) | 10" cone, all three | HTTP 404 ("Page unavailable") | **UNCHECKED** |
| SIMBAD TAP, Harvard (`https://simbad.harvard.edu/simbad/sim-tap/sync`) | 10" cone, all three | read timeout (60 s), then HTTP 504 (180 s) | **UNCHECKED** |
| SIMBAD web cone, Harvard (`sim-coo`) | 10" cone, Gaia19dpn | timeout after 30 s | **UNCHECKED** |
| Sesame → SIMBAD (CfA backend, `https://vizier.cfa.harvard.edu/viz-bin/nph-sesame/-oI/S`) and CDS Sesame | `Gaia DR3 <id>`, `Gaia19xxx`, `Gaia 19xxx`, `2MASS J...` | HTTP 200 | Not found, all names, all three leads. **Caveat:** each negative was flagged "(from cache)" by Sesame. Positive controls resolved live in the same minute: `Gaia DR3 423817344029845632` → V* [LPP2021] V55, and `Gaia17bpp` → SIMBAD `*` with identifier `Gaia 17bpp` (alert names are stored with a space) |
| VSX (`https://vsx.aavso.org`, API, 10") | cone | OK | Gaia19dpn: OID 844616, type `*`, 17.4-19.2 G, discoverer Gaia. Gaia19bis: OID 687451, `VAR`, 17.2-19.0 G. Gaia17akq: OID 477382, `VAR`, 17.9-19.5 G. These are the alert entries; there are no other entries |
| arXiv full-text listing search (`https://arxiv.org/search/?query=<name>&searchtype=all`) | `Gaia19dpn`, `Gaia19bis`, `Gaia17akq` | OK | No results for any of the three. This search covers titles, abstracts and comments only, not full texts |
| Web search | alert names; Gaia DR4/DR3 ids; 2MASS names; TIC ids | OK | No relevant hits |
| ADS | – | not run (no API token) | **UNCHECKED** |
| Competitor and DR4 full texts held locally (13 + 68 papers, earlier session, `scratch/_lit_grep.txt`) | ids, names, coordinates | – | No hit (from `docs/vetting_log.md`) |

### 1.2 VizieR per-catalogue cones (Harvard mirror `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv`, 10" unless noted)

The first pass used guessed table names, and four of them did not exist (VizieR answers `#INFO Error=Table ... does not exist` with zero rows). The second pass queried whole catalogues and logged each catalogue's title, so the table below lists only searches whose catalogue identity was confirmed.

| Catalogue (VizieR id, title as returned) | Gaia19dpn | Gaia19bis | Gaia17akq |
|---|---|---|---|
| B/vsx (VSX) | alert entry only | alert entry only | alert entry only |
| II/366 ASAS-SN variables (Jayasinghe+ 2018-2020) | not found | not found | not found |
| J/AJ/156/241 ATLAS variables (Heinze+ 2018) | not found | not found | not found |
| I/358 Gaia DR3 variability (all 17 tables) | not found | not found | `I/358/scalerts` only (alert Gaia17akq) |
| J/ApJS/254/33 SPICY (Kuhn+ 2021) | not found (outside the GLIMPSE footprint, so uninformative) | not found (b = -5.6°, probably outside the footprint) | not found (b = -3.3°, probably outside the footprint) |
| J/A+A/674/A21 KYSO, Konkoly optical YSO catalogue (Marton+ 2023) | not found | not found | not found |
| J/MNRAS/458/3479 SVM WISE YSO candidates (Marton+ 2016) | not found | not found | not found |
| II/360 Gaia DR2 × AllWISE YSO probabilities (Marton+ 2019) | not found | not found (no AllWISE source, so uninformative) | not found (no AllWISE source within 3", so uninformative) |
| J/A+A/620/A172 Zari+ 2018 young stars within 500 pc | not found | not found | not found |
| J/A+A/623/A112 Sco OB2 from Gaia DR2 (Damiani+ 2019) | not found | not found | not found |
| J/A+A/677/A59 SigMA Sco-Cen clusters (Ratzenböck+ 2023) | not found (15 members within 1°, all at 157-169 pc) | not found (3 within 1°, 113-126 pc) | not found (8 within 1°, 120-199 pc) |
| J/ApJ/917/23 SPYGLASS I (Kerr+ 2021) | not found | not found | not found |
| J/AJ/158/122 Kounkel & Covey 2019 strings | not found | not found | not found |
| J/A+A/673/A114 Hunt & Reffert 2023 members (10") / clusters (1°) | not a member; nearest cluster HSC_2688, 48' away, 2.06 kpc | not a member; UPK_639, 53' away, 0.69 kpc | not a member; HSC_2855, 33' away, 3.06 kpc, r50 = 5.8' (5.7 r50 away) |
| J/ApJS/258/16 TESS EBs, sectors 1-26 (Prsa+ 2022) | not found | not found | not found |
| J/A+A/682/A34 eRASS1 (Merloni+ 2024) | not found | not found | not found |
| J/AJ/167/196 RECONS & TESS (Kar+ 2024) | not found | not found | not found |
| VII/7A Lynds dark nebulae (30') | 0 rows (table name not verified) | 0 rows (not verified) | 0 rows (not verified) |
| II/365 CatWISE2020 | 0 rows: **UNCHECKED**. Gaia19dpn has an AllWISE W1 = 14.1 source at 0.11", so an empty CatWISE answer is not credible | 0 rows (UNCHECKED) | 0 rows (UNCHECKED); `07` found a CatWISE source in an earlier session |
| IV/39 TIC v8.2 | TIC 127248511, Tmag 16.386 | TIC 217793437 | TIC 217444447 |
| II/246 2MASS | 2MASS J14275816-4453295 (J 15.021, H 14.342, Ks 14.265, AAA) | 2MASS J17244331-4545025 (15.729, 15.299, 15.194, AAB) | 2MASS J17220531-4227300 (15.758, 15.166, 14.878, AAA) |
| II/328 AllWISE | J142758.15-445329.5 at 0.11": W1 14.105 ± 0.028, W2 14.064 ± 0.046, W3 > 11.99, W4 > 8.81 (upper limits) | none within 10". For Ks = 15.2, W1 ≈ 15 is expected, so the absence is odd; confusion is likely **[UNVERIFIED cause]** | nearest at 7.0" is the bright neighbour |

Gaia DR4 tables (ESA TAP, `gaiadr4.*`, `source_id IN (...)`):

| Table | Gaia19dpn | Gaia19bis | Gaia17akq |
|---|---|---|---|
| `dr3_neighbourhood` | DR3 id = DR4 id, probable match | DR3 id = DR4 id, probable match | DR3 id = DR4 id, `probable_match` false (Δmag 0.36, explained by the DR3 mean including the event) |
| `science_alerts` | yes | yes | yes |
| `vari_classifier_result` (Ovr) | no best class; highest probabilities: SOLARLIKE 0.059, S 0.043, YSO 0.015 | no best class; **YSO 0.218**, then S 0.007 | no best class; OTHER 0.016, S 0.016, YSO 0.003 |
| `vari_yso`, `vari_flaring_star` | not found | not found | not found |
| `vari_summary`, `vari_rotation_modulation` | UNCHECKED (HTTP 408/503) | UNCHECKED | UNCHECKED |
| `nss_two_body_orbit`, `nss_acceleration_astro` (+ `_supp`), `nss_multiple_orbits`, `nss_vim_fl`, `nss_non_linear_spectro`, `nss_resolved_pair`, `rvs_two_body_orbit` | not found | not found | not found |
| `all_source_flags` | `non_single_star` 0, `has_epoch_xp` **True**, `has_epoch_astrometry` True | same | same |
| `ap_xp` ESP-ELS Hα EW (Å) | -0.20 ± 0.46 (no emission), ELS type K | -0.06 ± 0.41, type F | not computed |

### 1.3 Novelty verdict

For all three leads, the only records found are the Gaia alert itself and its VSX entry, plus survey catalogue rows (2MASS, AllWISE, TIC, Gaia). None was found in any variable-star, YSO, young-association, cluster, TESS-EB or X-ray catalogue listed above, in the arXiv listing search, or on the web. SIMBAD cone searches stayed **UNCHECKED** (CDS 404, Harvard 504/timeouts). Sesame's "not found" answers came from its negative cache, so they may be stale, and ADS was not searched. The checklist item "not already catalogued" (`docs/candidate_checklist.md` #1) is therefore still open for all three, until a SIMBAD cone and an ADS full-text search for the alert names, the Gaia ids and the coordinates succeed.

---

## 2. Gaia19dpn: youth, membership, CMD position, companions, TESS

### 2.1 Astrometry and kinematics

From DR4 `gaia_source` (`data/cache/deep_gsall_3leads.parquet`):
- parallax 1.7666 ± 0.0679 mas, so d = 566 pc, or 551 pc after subtracting the DR4 `tentative_parallax_bias` column (-0.049 mas). I have not checked the sign convention of that column **[UNVERIFIED]**.
- pmra = -15.190 ± 0.036 and pmdec = -1.569 ± 0.030 mas/yr, giving v_tan = 41.0 km/s.
- No RV: `radial_velocity` is null, `rv_expected_sig_to_noise` 0.63, `rv_invalid_reason` 8388608.
- Position: XYZ = (422, -349, +144) pc.

Heliocentric UVW (U towards the Galactic centre) for assumed RVs, from `dpn_kin.py` **[DERIVED]**:

| RV (km/s) | U | V | W | Speed relative to the LSR (Schönrich+2010 solar motion added) |
|---|---|---|---|---|
| -40 | -57.1 | -3.8 | +0.9 | 47 |
| -20 | -42.2 | -16.1 | +6.0 | 34 |
| 0 | -27.3 | -28.5 | +11.1 | 30 |
| +20 | -12.4 | -40.8 | +16.1 | 37 |
| +40 | +2.5 | -53.1 | +21.2 | 52 |

No RV brings the star below about 29 km/s relative to the LSR. Upper Centaurus-Lupus members near this position move at about (-5, -20, -5) km/s heliocentric **[UNVERIFIED; from memory, not read this session]**, and no RV reproduces that triplet (at RV ≈ +30, U matches but V and W are off by about 25 km/s each).

**BANYAN Σ** ([Gagné+2018 code](https://github.com/jgagneastro/banyan_sigma), run in an isolated venv on DR4 astrometry without RV): P(field) = 1.000 with either parallax. The best young-group alternative is ASCC 79 at 2 × 10⁻²⁶, and UCL is at 8 × 10⁻³³ (optimal UCL distance 441 pc, XYZ separation 418 pc, UVW separation 29 km/s). BANYAN's models cover groups mostly within ~150 pc, so at 556 pc this result mainly says the star is outside every modelled group **[UNVERIFIED: model volume from memory]**.

**Sco-Cen and Lupus:** the 15 Ratzenböck+2023 SigMA members within 1° (cluster 18) lie at 157-169 pc, with tangential velocities of about (-15.8, -13.7) km/s, i.e. proper motions of about (-21, -18) mas/yr **[DERIVED]**. Gaia19dpn is 3.5 times farther and moves differently, so it is a background field star and not a Sco-Cen/Lupus member.

### 2.2 CMD position: the earlier "about 1 mag over-luminous" statement was an artefact

| Quantity | Value | Source |
|---|---|---|
| G (DR4 mean) | 17.413 | `gaia_source` |
| Distance modulus | 8.764 (8.705 with bias column) | [DERIVED] |
| A_G, E(BP-RP) (GSP-Phot, MARCS) | 0.615 (0.559-0.676), 0.319 (0.290-0.349) | `ap_xp` |
| M_G, no extinction / dereddened | 8.65 / **8.03** (8.09 with bias column), σ 0.08 from parallax | [DERIVED] |
| BP-RP: DR4 mean / pre-event epoch median | 2.209 / 2.030 | `gaia_source`; `dpn_epochs.txt` |
| BP-RP dereddened | 1.89 (mean) / **1.71** (pre-event) | [DERIVED] |
| GSP-Phot Teff, logg, [M/H] | 3898 K, 4.74, -0.35 | `ap_xp` |
| GSP-Phot absmag_g | 8.35 (8.24-8.44) | `ap_xp` |
| FLAME radius, mass, L | 0.580 (0.541-0.613) R☉, 0.552 M☉, 0.069 L☉ | `ap_xp` |

Main-sequence reference: [Mamajek's dwarf table, version 2022.04.16](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt) (Pecaut & Mamajek 2013), with BP-RP, M_G and R by spectral type:

| SpT | Teff | BP-RP | M_G | R (R☉) |
|---|---|---|---|---|
| K8V | 3990 | 1.73 | 7.74 | 0.615 |
| K9V | 3930 | 1.79 | 8.03 | 0.608 |
| M0V | 3850 | 1.84 | 8.16 | 0.588 |
| M0.5V | 3770 | 1.97 | 8.44 | 0.544 |
| M1V | 3660 | 2.09 | 8.82 | 0.501 |

The main sequence at the dereddened colour (1.71-1.89) has M_G = 7.6-8.3, and the star has M_G0 = 8.03-8.09. **It sits on the main sequence within about ±0.3 mag.** It also matches K9V on every axis: Teff 3898 vs 3930 K, M_G 8.03 vs 8.03, R 0.58 vs 0.61 R☉.

The "1 mag above the main sequence" statement in `vetting_log.md` came from pairing the extinction-corrected M_G (8.05) with the reddened, event-contaminated mean colour (2.21), where the main sequence has M_G = 9.2 **[DERIVED]**. Youth or binarity is therefore not needed to explain the CMD position.

An equal-brightness unresolved companion would make the star 0.75 mag over-luminous. That is disfavoured, but not excluded, given the ±0.3 mag uncertainty from the model-dependent GSP-Phot reddening. Metallicity cannot explain an excess anyway: metal-poor dwarfs lie below the main sequence, and GSP-Phot gives [M/H] = -0.35.

### 2.3 Youth indicators: none found

| Indicator | Gaia19dpn | Reading |
|---|---|---|
| CMD | on the main sequence (2.2) | no pre-MS excess |
| Hα (DR4 ESP-ELS) | EW -0.20 ± 0.46 Å | no emission detected |
| Near/mid-IR | J-Ks 0.76 observed, about 0.60 after E(J-Ks) = 0.15 from GSP-Phot; Mamajek K7V-M0V intrinsic 0.78-0.82. W1-W2 = 0.04 ± 0.05; W3, W4 upper limits only | no K-band or W1/W2 excess |
| X-ray | eRASS1: not found within 10". At 556 pc the eRASS1 50% limit of 5 × 10⁻¹⁴ erg/s/cm² ([Merloni+2024](https://arxiv.org/abs/2401.17274)) corresponds to L_X ≈ 1.9 × 10³⁰ erg/s, above a saturated M0 (10⁻³ L_bol ≈ 2.6 × 10²⁹) **[DERIVED]** | not constraining |
| Kinematics | v_LSR ≥ 29 km/s for any RV; BANYAN field | no young-group match |
| Membership catalogues | Zari+2018, Damiani+2019, Ratzenböck+2023, Kerr+2021, Kounkel+2019, KYSO, Marton+2016: not found | no |
| DR4 `vari_classifier_result` | P(YSO) 0.015 | no |

The data are consistent with an ordinary field K9V/M0V dwarf, with no sign of youth in the indicators checked. That makes a YSO dipper or UXor explanation unlikely and the event harder to explain. Lithium has not been measured; that needs a spectrum.

### 2.4 Companions

- RUWE 1.012, `astrometric_excess_noise` 0, `ipd_frac_multi_peak` 0, `ipd_gof_harmonic_amplitude` 0.027, `non_single_star` 0.
- Not found in any DR4 NSS table (list in 1.2).
- No Gaia source within 6" (vetting log). The nearest DR3 source is 7.0" away at G = 20.9.

Nothing in Gaia DR4 indicates a companion. I have not quantified the detection limits in mass and period **[UNVERIFIED]**.

### 2.5 The event has hour-scale structure, seen in G, BP and RP (new)

DR4 epoch photometry (`dpn_epochs.txt`) shows the 2019 fade is not a smooth dip. Successive field-of-view transits, 1.78 h or 4.23 h apart, differ by up to 0.47 mag, and BP and RP move with G. Before the event, G scatter is 0.009 mag rms (44 transits).

| Pair start (JD) | Gap | Normalised G flux | G rate (per h) | RP rate | BP rate |
|---|---|---|---|---|---|
| 2458655.187 (2019-06-20) | 1.78 h | 0.366 → 0.507 | +0.079 (28σ) | +0.074 | +0.059 |
| 2458763.636 (2019-10-07) | 1.78 h | 0.324 → 0.435 | +0.062 (22σ) | +0.076 | +0.047 |
| 2458763.886 | 1.78 h | 0.361 → 0.235 | -0.071 (22σ) | -0.052 | (BP outlier) |
| 2458854.309 (2020-01-05) | 4.23 h | 0.678 → 0.918 | +0.057 (31σ) | +0.059 | +0.028 |
| 2458755.130 (2019-09-28) | 1.78 h | 0.438 → 0.527 | +0.050 (12σ) | +0.029 | +0.075 |

27 of the 36 in-event transit pairs less than 0.3 d apart change by more than 5σ in G. The same jumps appear in the alert light curve (`data/alert_lc/Gaia19dpn.csv`), for example 18.24 → 18.63 → 18.33 → 18.52 → 19.05 on 2019-10-07.

Because the changes appear in all three bands at once, a G-only processing artefact is unlikely. The isolated field (no source within 6") argues against scan-angle blending.

DR4 `phot_ccd_proc_flags` bit 128 is set on every G CCD of every transit with ΔG > 0.3 and on no baseline transit (`flag128_check.txt`). Gaia19bis shows the same pattern (10 of 10 transits with ΔG > 0.3 flagged, 0 of 50 brighter). For Gaia17akq the pattern is weaker: 4 of 16 transits with ΔG > 0.6 and 1 of 27 baseline transits are flagged. The bit is most likely a consequence of the source being fainter than its reference magnitude, but I have not found its definition in the DR4 datamodel **[UNVERIFIED]**.

### 2.6 TESS

[TESScut sector API](https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=216.992252&dec=-44.891537&radius=0) lists four sectors for TIC 127248511 (Tmag 16.386). Dates are from [HEASARC](https://heasarc.gsfc.nasa.gov/docs/tess/sector.html):

| Sector | Dates | Phase of the Gaia19dpn event |
|---|---|---|
| 11 (cam 1, CCD 2) | 2019-04-23 to 2019-05-20 | **inside the event**, between Gaia ΔG ≈ 0.5 (Apr 3) and 0.7-1.1 (Jun 20) |
| 38 | 2021-04-29 to 2021-05-26 | baseline |
| 65 | 2023-05-04 to 2023-06-02 | baseline |
| 102 | 2026-03-27 to 2026-04-21 | inside the window for a strictly periodic repeat (Sect. 4.4) |

Caveats:
- TIC v8.2 lists TIC 127248502 (T 17.2) at 10.0", TIC 127248513 (T 15.5) at 16.5" and TIC 127248522 (T 15.8) at 16.8", all inside one or two 21" pixels. By flux, the target is only about 20% of a 2×2-pixel aperture **[DERIVED, rough]**. The full 1.8-mag fade would then be about a 15% drop in aperture flux, and the 0.1-0.15 per hour changes of the target would be about 3% of the aperture.
- In Sector 11, camera 1 had strong scattered light at the start of both orbits ([HEASARC S11 notes](https://heasarc.gsfc.nasa.gov/docs/tess/sector11_summary.html)).
- Not in the Prsa+2022 TESS EB catalogue (sectors 1-26).

Other sectors: Gaia19bis has sectors 12 (2019-05-21 to 06-18, at its deepest minimum), 39, 66, 93, 103 and 104. Gaia17akq has 12, 39, 66, 93 and 104, all after its event.

---

## 3. Published analogues

| Object (paper) | Star | Depth / duration | Colour behaviour | How confirmed | Authors' conclusion |
|---|---|---|---|---|---|
| EPIC 204376071 ([Rappaport+2019, arXiv:1902.08152](https://arxiv.org/abs/1902.08152)) | young M star, 0.16 M☉, 0.63 R☉, probably Upper Sco | single 80% (≈1.7 mag), ~1 d, asymmetric | not in abstract **[UNVERIFIED]** | K2 C2 + C15 (160 d), one event | dust: a disc around a smaller orbiting body or a dust sheet (≥ 10¹⁹ g), or a transient accretion event; recurrence time > 80 d |
| V928 Tau ([van Dam+2020, arXiv:2010.11199](https://arxiv.org/abs/2010.11199)) | weak-lined T Tauri M-type binary | ~60%, ~9 h fade + ~5 h recovery | not in abstract | K2, single event; ground archives show other dips without a clear period | opaque disc (radius ≈ R*) around an unseen substellar companion, v ≈ 70 km/s |
| EPIC 220208795 ([van der Kamp+2022, arXiv:2110.15086](https://arxiv.org/abs/2110.15086)) | star type not in abstract | single deep asymmetric eclipse (K2) | not in abstract | K2 + ground surveys for period search | opaque tilted disc, radius 1.14 R☉, v = 77 km/s, P ≈ 236 or 290 d, e ≈ 0.7 |
| ASASSN-24fw ([Forés-Toribio+2025, arXiv:2507.03080](https://arxiv.org/abs/2507.03080); [Shah+2026, arXiv:2511.02581](https://arxiv.org/abs/2511.02581)) | F star, pre-MS or slightly evolved, pre-event warm-dust IR excess; probable ~0.25 M☉ M-dwarf companion | Δg = 4.12 mag, ~8 months (275 d, ~200 d flat bottom) | nearly achromatic, Δ(g-z) = 0.31 ± 0.15; V-band polarisation up to 4%; NIR excess enhanced during the dim phase (Shah+) | ASAS-SN, multi-band photometry, optical/NIR spectra, polarimetry | large (~20 µm) carbonaceous or ice grains. Forés-Toribio+: circumbinary disc, 43.8-yr period as half the precession period. Shah+: rings (r ≈ 0.17 au) around a ≥ 3.4 M_Jup companion |
| VVV-WIT-08 ([Smith+2021, arXiv:2106.05300](https://arxiv.org/abs/2106.05300)) | late-type giant | 97% (≈3.8 mag), a few hundred days | remarkably achromatic in V, I, Ks | OGLE + VVV, one event in 17 yr | optically thick occulter > 0.25 au in radius or thickness; chance foreground alignment unlikely; probably a circumsecondary disc in a long-period binary |
| Gaia17bpp ([Tzanidakis+2023, arXiv:2306.12409](https://arxiv.org/abs/2306.12409)) | M0 III giant | 4.5 mag, > 6.5 yr | shallow reddening on ingress/egress; W1-W2 bluer at minimum | Gaia, WISE, archival plates (DASCH) | oblate opaque disc ~1.4 au, v ≈ 0.005 km/s; P > 66 yr; ε Aur-like |
| ASASSN-21js ([Pramono+2024, arXiv:2408.06744](https://arxiv.org/abs/2408.06744)) | early-type star | multi-year, ongoing (ends ~May 2027 in their model) | not in abstract | ASAS-SN | two-ring disc around a substellar object, v ≈ 0.7 km/s, a ≈ 13,000 au |
| ASASSN-21qj ([Kenworthy+2023, arXiv:2310.08360](https://arxiv.org/abs/2310.08360); [Marshall+2023, arXiv:2309.16969](https://arxiv.org/abs/2309.16969)) | Sun-like main-sequence star, ~300 Myr | deep irregular dips over ~500 d | wavelength-dependent | ASAS-SN, NEOWISE (IR brightening ~2.5 yr before the optical event) | debris cloud from a planetary collision (from `07`) |
| Gaia21bcv ([Hodapp+2024, arXiv:2312.16367](https://arxiv.org/abs/2312.16367)) | K5, above the ZAMS | dips to 3 mag in an ~800 d episode | chromatic; W1-W2 redder during the episode | Gaia, WISE (from `07`) | clumpy disc around a stellar or substellar companion |
| ZTF main-sequence dippers ([Tzanidakis+2025, arXiv:2508.03964](https://arxiv.org/abs/2508.03964)) | 81 FGK main-sequence candidates | 3-2000 d (mean ~100 d), typical depth 35%; ~6% deeper than 60% | 77% of dips redder than baseline; larger dips tend to be redder (`scratch/lit/tzanidakis.txt` ll. 263-269) | ZTF + archival | circumstellar clumps or companions with discs; no IR excess found |
| White dwarfs with single deep obscurations ([van Roestel+2026, arXiv:2609.08923](https://arxiv.org/abs/2609.08923)) | 6 white dwarfs | 25-100%, weeks to years (ZTF J2327+0019 gone for > 1 yr), no recurrence in 8 yr | reddening consistent with dust; **minute-scale structure** in several; WISE brightening with the optical fade in J2327 | ZTF negative alerts, high-speed photometry, spectra | collisional cascades of planetesimal debris close to the star |
| Long and deep eclipse compilation (Forés-Toribio+2025, Table 6) | 46 systems spread over the whole CMD | days to years | where measured, some achromatic (VVV-WIT-08, ε Aur, CHS 7797), some chromatic | literature | about half have a WISE mid-IR excess |

### 3.1 Which analogue each lead most resembles

**Gaia19dpn** resembles **ASASSN-24fw** most closely in the light-curve envelope: one near-grey event, 8-12 months long and more than 1.5 mag deep, after years of quiescence. Both point to large grains or optically thick material. The differences:
- the host is an old-looking field K9V/M0V dwarf, not an F star with an IR excess;
- there is no flat bottom;
- there is 0.3-0.5 mag structure on hour timescales. The published M-dwarf occultations (EPIC 204376071, V928 Tau) last about a day, and the hour-scale structure inside a year-long event is more like the clumpy debris transits (white dwarfs in van Roestel+2026; ASASSN-21qj) than a smooth ring system.

I found no published case combining an M/K-dwarf host, a ~1-yr near-grey 1.8-mag single event and hour-scale structure. That statement covers only the papers listed here.

**Gaia19bis** resembles **Gaia21bcv** and the reddened ZTF main-sequence dippers (Tzanidakis+2025):
- ISM-like reddening, a ~1.5-yr decline to 2.1 mag, and a partial recovery;
- continued variability afterwards: half-year medians of 17.62 (2021.5), 17.93 (2022.5) and 17.66 (2023.5), against a pre-event level of 17.22-17.40 that itself varied by 0.15 mag in 2015-2017 (`bis_lc_summary.txt`).

A UXor-type YSO is not excluded, because DR4 gives P(YSO) = 0.22. Three things argue against it: no Hα emission (ESP-ELS), photospheric J-Ks (0.53 observed, about 0.28 after E(J-Ks) ≈ 0.25 for A_V 1.5 **[DERIVED]**), and no membership in any star-forming catalogue searched.

**Gaia17akq** resembles **Gaia21bcv** for its ~2.5-yr (~900 d) episode with two minima and chromatic dimming, and **Gaia17bpp** for its shallow, sub-ISM reddening. Its host is a G subgiant-like star (logg 3.8), not a giant.

---

## 4. Gaia19dpn occulter constraints

### 4.1 Inputs

- Star: R* = 0.580 R☉ (FLAME; 0.541-0.613), with Mamajek K9V 0.608 and GSP-Phot 0.507 as alternatives; M* = 0.55 M☉ (FLAME 0.552; Mamajek K9V-M0V 0.57-0.59).
- Limb darkening: linear u = 0.6 in G **[UNVERIFIED value]**.
- Timing, from `dpn_occulter.py` on the alert light curve (baseline 17.440, rms 0.021):
  - First contact is between JD 2458492.7 (2019-01-09, normal) and 2458567.0 (2019-03-24, already ΔG = 0.28).
  - Last contact is between JD 2458854.31 (2020-01-05, ΔG 0.42) and 2458854.49 (ΔG 0.09), a 4.2-h bracket.
  - Total duration T = 287-362 d. Mid-time ≈ 2019.52.
  - Maximum depth 1.80 mag (DR4 G, 2019-08-18).
- Shape: the ingress took ≥ 90 d to reach 1 mag (0.28 by Mar 24, 0.5 by Apr 3, 0.7-1.1 by Jun 20). The final egress was sharp: 0.93-1.06 mag on 2019-12-22, 0.42 mag on 2020-01-05 at 07:25, and 0.04 mag 6 h later. So the slow side came first and the sharp edge last. A comet-like tail would show the opposite order.

### 4.2 Equations

1. **Opaque body.** At depth Δm it covers a fraction f = 1 - 10^(-0.4 Δm) of the disc: f = 0.81 at 1.80 mag. For a straight-edged band through the disc centre, the covered fraction is f = (2/π)[asin h + h√(1-h²)] with half-width h in units of R*. f = 0.81 needs h = 0.70, so a band width ≥ 1.4 R* = 0.81 R☉ **[DERIVED]**.
2. **Uniform semi-transparent screen.** If it covers the whole disc, τ = 0.4 ln10 Δm = 1.66. The DR4 colour slope d(BP-RP)/dG = 0.18 ± 0.05, against 0.52 for ISM dust (`vetting_log.md`), means the screen reddens per magnitude only 35% as much as ISM dust. That requires grains larger than ~1 µm or optically thick clumps.
3. **Edge-gradient velocity bound** ([Kenworthy & Mamajek 2015, eq. 1](https://arxiv.org/abs/1501.05652)). A straight edge between transmissions T₁ and T₂ moving at v gives |dI/dt| = (T₁-T₂) · (2 v sinθ / (π R*)) · (12 - 12u + 3πu)/(12 - 4u). With T₁ - T₂ ≤ 1 and sinθ ≤ 1, this gives **v ≥ π R* |dI/dt|max (12 - 4u) / [2 (12 - 12u + 3πu)]**.
4. **Circular orbit about the star.** v = √(G M*/a), so a = G M*/v² = 488 au (km/s)² / v² for M* = 0.55 M☉. P = 2πa/v = √(a³/M*) (yr, au, M☉).
5. **Chord length.** The occulter's extent along the motion is L ≈ vT - 2R* ≈ vT, since R* ≪ vT here.
6. **Disc around a companion of mass m at separation a.** Hill radius R_H = a (m/3M*)^(1/3). A disc of radius r_d ≈ L/2 stable inside k R_H (k ≈ 0.3-0.5 **[UNVERIFIED range]**) needs m ≥ 3 M* (r_d / (k a))³.
7. **No repeat.** An equal event (duration T) is absent from 2015.01-2024.07, so a strictly periodic repeat needs P > max(t_mid + T/2 - t_first, t_last - t_mid + T/2) = **4.94 yr**.

### 4.3 Numbers (`dpn_occulter.txt`) [DERIVED]

|dI/dt|max = 0.079 per hour (2019-06-20 pair, 28σ). The limb-darkening factor (12 - 12u + 3πu)/(12 - 4u) = 1.089 for u = 0.6.

| R* (R☉) | v_min (km/s) | a_max, circular (au) | P_max, circular (yr) |
|---|---|---|---|
| 0.507 (GSP-Phot) | 11.2 | 3.88 | 10.3 |
| 0.541 (FLAME lower) | 12.0 | 3.41 | 8.5 |
| **0.580 (FLAME)** | **12.8** | **2.97** | **6.9** |
| 0.608 (K9V) | 13.4 | 2.70 | 6.0 |

Using the third-largest gradient instead (0.062 per hour) gives v_min = 10.1 km/s for R* = 0.58.

| Assumed v (km/s) | Chord L in T = 287 d (au) | Circular orbit about the star: a (au), P (yr) |
|---|---|---|
| 10 | 1.66 | 4.9, 14.5 |
| 12.8 (v_min) | 2.12 | 3.0, 6.9 |
| 14 | 2.32 | 2.5, 5.3 |
| 20 | 3.32 | 1.2, 1.8 (excluded by no repeat) |
| 41 (= star's v_tan; unbound foreground occulter) | 6.80 | – |

Circumsecondary disc (equation 6), assuming the companion's orbit sets v:

| P (yr) | a (au) | v (km/s) | r_d ≈ L/2 (au) | m_min, k = 0.3 | m_min, k = 0.5 |
|---|---|---|---|---|---|
| 4.94 | 2.38 | 14.3 | 1.19 | 7.6 M☉ | 1.65 M☉ |
| 7.0 | 3.00 | 12.8 | 1.06 | 2.7 M☉ | 0.58 M☉ |
| 10.0 | 3.80 | 11.3 | 0.94 | 0.92 M☉ | 0.20 M☉ |

### 4.4 What the numbers allow

**(a) Material on a circular orbit around the M dwarf.** v ≥ 12.8 km/s requires a ≤ 3.0 au and P ≤ 6.9 yr. The absence of a repeat requires P > 4.9 yr. Together that leaves P = 4.9-6.9 yr and a = 2.4-3.0 au.
- A compact disc around a companion does not fit. Holding a ~1-au disc at that separation needs a companion of ≥ 0.6-7.6 M☉, which would dominate the light and the astrometry. The star shows neither: it is on the main sequence (2.2), has RUWE 1.01 and has no NSS solution.
- What remains is an extended structure spread along the orbit: about 2.1-2.4 au of arc, roughly 15% of the circumference, made of grey (large-grain or optically thick) clumps smaller than the star. This is a collisional debris cloud or clump train, as proposed for ASASSN-21qj and the white-dwarf events. Dust at 2.4-3 au around a 0.069 L☉ star has an equilibrium temperature of about 278 K × L^(1/4) / √a ≈ 80-90 K **[DERIVED]**. It would emit near 30-40 µm, where WISE W3/W4 limits at this distance constrain little.
- **Prediction:** if strictly periodic, the next event falls in 2024.4-2026.4. TESS Sector 102 (2026-03-27 to 04-21) lies inside that window.

**(b) Eccentric orbit, event near periastron.** The local speed can be far above the circular value for the semi-major axis, so P can be much longer than 6.9 yr. This is not testable without a repeat.

**(c) Unbound or foreground occulter** moving at roughly the star's 41 km/s tangential velocity. It would have to be ~7 au long, grey, with structure on ≤ 2.7 × 10⁵ km (≈ 0.4 R☉) scales. Smith+2021 judged chance foreground alignments unlikely for VVV-WIT-08. I have not computed a rate for this case **[UNVERIFIED]**.

**Assumptions that limit 4.3-4.4:**
- The velocity bound assumes a single edge. Several optically thick clumps crossing the disc together can produce the same gradient at a lower v, which would raise a_max and P_max.
- Flux changes could also come from the dust's transmission changing in place (sublimation, fragmentation), not from motion.
- The NEOWISE point at 2019.54 (W1 0.6 mag fainter, Gaia ΔG ≈ 0.5-0.65 at that time) would, if it survives the flag check, mean near-grey dimming out to 3.4 µm. That would favour grains ≫ 1 µm or an opaque body.

---

## 5. Status and the most decisive next test per lead

| Lead | Novelty status (evidence above) | Best analogue | Most decisive next test |
|---|---|---|---|
| Gaia19dpn | Not found in VSX (beyond the alert), Gaia DR3/DR4 variability or NSS tables, any YSO or young-group catalogue, the TESS EB catalogue, eRASS1, arXiv listings or the web. SIMBAD cone and ADS **UNCHECKED** | ASASSN-24fw (envelope); clumpy debris transits (structure) | **TESScut Sector 11 light curve (2019-04-23 to 05-20, inside the event)**, with S38/S65 as baseline. It checks the hour-scale structure independently of Gaia and gives continuous gradients for v_min. The same cutout tool gives S102 (2026) for the predicted repeat window |
| Gaia19bis | Same searches, same gaps. DR4 classifier P(YSO) 0.22 | Gaia21bcv; reddened ZTF main-sequence dippers | **unWISE/unTimely forced W1/W2 photometry 2014-2024 at the Gaia position.** A W1-W2 excess or IR brightening means circumstellar dust (YSO or debris). Flat IR with only the expected ISM-law dimming (A_W1/A_G ≈ 0.07 from GSP-Phot ratios) points to a cold or distant cloud |
| Gaia17akq | Same searches, same gaps. In Gaia DR3 `scalerts` | Gaia21bcv (two-minimum, ~900-d chromatic episode); Gaia17bpp (sub-ISM reddening) | **unTimely W1/W2 light curve through 2016-2018 with the 7.2" G = 15.8 neighbour modelled**, as already set out in `07` §3.1 |

A cheap test shared by all three: DR4 epoch BP/RP spectra exist for each lead (`has_epoch_xp` True). In-event versus baseline spectra would measure the extinction curve from 330 to 1050 nm and show any Hα emission during the fades.

## 6. Limits of this note

- SIMBAD cones and ADS were not reached. The novelty column is not complete.
- CatWISE returned empty answers that contradict AllWISE, so CatWISE is unchecked.
- `vari_summary` and `vari_rotation_modulation` (DR4) were unchecked (HTTP 503/408).
- No spectra exist for any lead. Ages, youth and classes are photometric inferences.
- The GSP-Phot extinction for Gaia19dpn (A_G 0.62 at b = +14.7°, 556 pc) has not been cross-checked against a 3D dust map.
- Environment note: `pip install` of `banyan_sigma` into `.venv` downgraded numpy, scipy, pandas and astropy. The project venv was restored to numpy 2.5.5, scipy 1.18.1, pandas 3.1.2 and astropy 8.0.3 (19/19 tests pass, `scratch/_pytest_after_env_fix.txt`). BANYAN now lives only in `scratch/_banyan_venv` (git-ignored by `scratch/_*`). pip left empty `~umpy`/`~andas` temp folders in `.venv/Lib/site-packages`, which are safe to delete.
