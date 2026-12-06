# 08. Published dimming searches: what worked, and what to copy (2026-12-07)

Scope: systematic searches for dippers, faders and long one-off dimming events, how they detected, ranked and vetted candidates, and how they reported completeness and false positives. The last sections give six ranked changes to our Gaia DR4 selection (`src/dimming.py`, `src/dim_select.py`) and how to validate them.

How this was checked. I read the full arXiv HTML text of the papers marked "full" in the source list (plain-text copies with LaTeX kept are in `scratch/lit/*.txt`, fetched with `scratch/lit/fetch_html.py`). For the rest I read only the abstract. Column names were checked against the live TAP column dump in `scratch/tap_cols.csv` (gaiadr4 schema). Statistic definitions come from the Gaia DR3 vari_summary data model, because I could not find the DR4 data-model page; DR4 is assumed to use the same formulas [UNVERIFIED for DR4]. Anything I could not confirm is marked [UNVERIFIED]. Where I derive something myself it says "our derivation".

## 1. Systematic searches at a glance

| Search | Data, sample | Detection statistic and cuts | Vetting | Yield and reported performance |
|---|---|---|---|---|
| Tzanidakis+2025 [T25] | ZTF Zubercal DR16 (2018-2023), 63M FGK dwarfs | Biweight deviation > 3 in r, confirmed in g; custom dip score; log10 score > 3, >= 3 points in dip, skewness > 0.6 | Night-overdensity removal, sky+time clustering cut, visual inspection of ~21.6k | 81 new dippers. Injection: ~100% complete for > 50 d and > 40% depth. ~90% of raw candidates were artefacts |
| JoHantgen+2025 [J25] | ASAS-SN, 5.1M stars 13 < g < 14 | Any point >= 0.3 mag below; remove light-curve dispersion > 0.15 mag | ~13.5k inspected; dip must appear in more than one camera | 19 new (15 long-period EBs, 4 dippers); recovered 11 of 12 known |
| Petz & Kochanek 2025 [P25a], Petz+2025 [P25b] | ASAS-SN, 9.4M (13 < g < 14.5) and 5.7M (14.5 < g < 15) | Seasonal medians, linear and quadratic fits; slope > 0.03 mag/yr and Δg > 0.3 mag over ~10 yr | Bright-neighbour distance cut, proper-motion cut, survey-vs-reference magnitude cut, visual | 782 and 426 slow variables; brightening and fading counts equal (395/387, 209/217), used as a systematics check |
| Lucas+2024 [L24] | VVV Ks, 9.5 yr, bulge and disc | ΔKs >= 4 plus Stetson I, von Neumann η, detection fraction | Image inspection; 8 ranked false-positive causes | 222 sources incl. a new class of dipping giants; best region η < 0.5 AND (I > 1000 OR detection fraction > 0.35) held 167 of 175 real sources and 8 false positives |
| Hu+2026 [H26] | ZTF DR23, 2M ALeRCE periodic/YSO candidates | >= 100 points, peak-to-dip > 1 mag; BLS 10-1000 d; box model vs cubic polynomial | Visual, phase-folded | 470 candidates to 8 circumbinary-disk occulters (6 new). KH 15D missed because the ALeRCE pre-selection did not label it periodic or YSO |
| Schmidt 2019 [S19], 2022 [S22] | NSVS, 2.7M stars with >= 30 good points | Dips >= 3σ below the continuum (median of non-dip points) | Manual images, then ASAS-SN check that also counts "humps" above continuum | 485 selected to 15 "slow dippers" (2022 paper) |
| Bredall+2020 [B20] | ASAS-SN, 307 Lupus YSOs | Peak-to-peak index v above the 90th percentile of 115k field stars at the same magnitude; then Q > 0.15 and M > 0.25 | Follow-up photometry | 177 to 91 variable to 11 dippers |
| Hedges+2018 [He18] | K2 Campaign 2, 13.4k light curves | Random forest on 25 light-curve features | Eyeball of high-probability and 0.2-0.4 probability bands | 95 dippers; cross-validated dipper recall 68% with 22 labels, 86% with 40 |
| Malanchev+2021 [M21] | ZTF DR3, 2.25M objects | Four unsupervised outlier detectors | Expert review | 277 outliers: 68% bogus, 24% known, 8% new |

Serendipitous single objects that set the target morphology: Gaia17bpp, 4.5 mag for more than 6.5 yr, longer than the DR4 baseline [Gaia17bpp]; VVV-WIT-08 [VVV-WIT-08]. Wright & Sigurdsson 2016 [WS16] is an interpretation paper about Boyajian's star, not a search. I found no systematic search by Wright or Sigurdsson [UNVERIFIED that none exists].

## 2. Tzanidakis et al. 2025 in detail

Sample [T25 §III.1]: StarHorse 2022 sources with dec > -30, log g 4-5, Teff 4000-7220 K, astrometric fidelity > 0.9; 1" PS1 match; kept only stars within 2σ of the PS1 stellar locus. Result: 63M FGK dwarfs. Giants were excluded on purpose.

Detection [T25 §III.2]:
- Per-point deviation δ_i = (m_i − R) / sqrt(σ_i² + S²), where R and S are the biweight location and scale of the light curve (astropy). They chose the biweight because it resists outliers.
- At least 50 detections in each of g and r.
- Peaks with δ > 3 in r found with `scipy.signal.find_peaks`, with a minimum separation of 50 detections (about 100-150 d).
- A matching g-band dip must lie within 2 d of the r-band peak. The g/r z-score threshold is only 1σ, chosen by trial and error so that colour-dependent dips are not lost.
- Each r-band dip is fitted with a Gaussian. Dip edges are where the light curve comes back to within half a standard deviation of the mean.

Score [T25 eq. 2]: S = [1/ln(N+1)^N] Σ (δ_i/2 × FWHM_i × N_det,i / χ²_i), with N the number of dips. It rewards few, deep, long, well-sampled dips. Dips narrower than 1.5 d, with tiny deviation, or with suspiciously perfect fits are down-weighted (single-point outliers).

Artefacts [T25 §III.4]:
- ZTF CCD edges, bad columns and saturated neighbours. PSF chi/sharp flags are not in the bulk release.
- On some nights ~10^4 stars dipped at once, with a seasonal pattern. They removed dips within ±0.5 d of those nights.
- On 1000 candidates sampled uniformly from the raw score distribution, re-reduced IRSA photometry with strict PSF cuts removed ~90%. They quote ~90% contamination before visual inspection.
- A pairwise distance combining sky separation and dip-time difference removed candidates clustered in space and time.

Funnel [T25 §III.6]: log10 S > 3, >= 3 detections in the dip, and skewness > 0.6 gave 57,729 candidates. The space-time cut left 21,607, which were inspected in the SNAD viewer, giving 81 dippers. They state that the combined selection function is not characterised.

Injection-recovery [T25 §III.5]:
- Control set: 10,000 stars drawn uniformly over sky and magnitude from stars that failed δ > 3.
- 100,000 skew-normal dips with skewness parameter -0.5 to 0.5, noise matched to each light curve.
- "Detected" means log10 S > 3 and >= 3 points in the dip.
- Results: ~100% completeness for > 50 d and > 40% depth; 20-60% for <= 10 d. The figure caption says efficiency drops for shallower and longer dips.

YSO and EB handling: no automatic YSO or EB veto. Classes were discussed after detection using WISE colours (69 of 81 had unTimely data; none showed clear IR excess), IPHAS Hα, periodicity and RUWE [T25 §IV-V].

What transfers to Gaia: the biweight z-score, the ">= 3 points in the dip" rule, multi-band confirmation, and the epoch-overdensity test. The score itself is tuned to ZTF's 2-3 d cadence, and the 50-point peak separation is longer than most whole Gaia light curves.

## 3. Other searches: method details that matter for us

**ASAS-SN big dippers [J25].**
- The 0.3 mag single-point trigger plus the dispersion < 0.15 mag cut left 13.5k stars to inspect.
- False positives: bright neighbours, one bad camera, field rotation near the poles. Astrophysical contaminants: RCB stars, contact binaries, semi-regulars, YSOs.
- The one known system they missed was shallow (< 0.3 mag) and long (~1000 d).
- The authors note that the dispersion cut removes long deep events, which inflate the dispersion.
- Their suggested fix: compare excursions above and below the median, because ordinary variables go both ways while the targets mostly fade. This is a suggestion; they did not test it.

**ASAS-SN slow variables [P25a, P25b].**
- Seasonal medians suppress short-timescale variability; linear and quadratic fits give a slope and the implied Δg over the baseline.
- False-positive classes: bleed trails of saturated stars, up to 3600" away (handled with a distance-magnitude cut); field rotation near the pole; proper motion > 100 mas/yr or a neighbour with flux ratio > 0.01 crossing the aperture; failed V/g intercalibration.
- P25b added a cut on the survey median being more than 1.5 mag brighter than the REFCAT g magnitude.
- Systematics test: equal numbers of brightening and fading trends.
- Dust test: optical fading of more than 0.03 mag/yr together with W1−W2 reddening of more than 0.004 mag/yr, or W1−W2 > 0.3.

**VVV most variable sources [L24].**
- Searching on amplitude alone found mostly artefacts, from bad epochs and spurious detections in bright-star halos.
- The productive searches combined Stetson I (pairs of points < 1 h apart), η and the detection fraction.
- False-positive causes, most common first: bright stars and bright LPVs, blends, asteroid+star blends, real low-amplitude variables inflated by 1-2 bad points, bad images, high-proper-motion blends, array edges, small defects.
- Dipping giants were confirmed by showing they were bright in 2MASS/UKIDSS before VVV: 14 of the 16 with UKIDSS data were bright in 2006-07.
- Of 127 of their sources that appear in the ML-classified VIVACE periodic catalogue (mostly labelled LPV), 72% are not periodic. A supervised catalogue trained without aperiodic classes mislabels them.

**ZTF circumbinary occulters [H26].**
- The BLS significance criteria are empirical: power > 10^4, peak/median > 2, P > 15 d, |P − 365.25| > 10 d.
- The box model must beat a cubic polynomial; with χ²_box/dof renormalised to 1, they require the polynomial's reduced χ² > 11.
- Lesson: pre-selecting by a classifier's labels cost them the prototype, KH 15D.

**Boyajian-analog search [S19, S22].** The continuum is the median of the non-dip points, and dips are >= 3σ_cont below it. ASAS-SN follow-up counted both dips and "humps" (>= 3σ above continuum) and reported a dipping rate per year. Of 2.7M NSVS stars, 485 were selected and 15 survived manual review. The same paper discusses Schaefer's century-long fade of Boyajian's star [Sch16], which was checked against flat comparison stars. Hippke+2016 showed that DASCH plate systematics reach ~0.2 mag per century, so that trend was not significant [Hip16]. Long-term trends need a comparison-star control.

**Q/M framework.** Cody+2014 introduced the flux-asymmetry M and the quasi-periodicity Q [C14]. Cody & Hillenbrand 2018 applied it to K2 Upper Sco [CH18] (abstract only). Gaia DR3 pilot: Mas+2025 [Mas25]. DR4 pipeline: Audard+2026 [A26].
- In magnitudes, M = (mean of the top and bottom 10% of points − median) / σ. M > 0.25 means dipping and M < −0.25 means bursting.
- Class boundaries used unchanged in DR4: P (Q < 0.11, |M| <= 0.25); EB (Q < 0.11, M > 0.25); QPS (0.11-0.61, |M| <= 0.25); QPD (0.11-0.61, M > 0.25); APD (Q > 0.61, M > 0.25); B (Q > 0.11, M < −0.25); S (Q > 0.61, |M| <= 0.25); L (timescale > 250 d) [A26 Table 1].
- DR4 minimum epochs for Q/M: 38 for G < 11, 54 for 11-12, 38 for G >= 12 [A26 §3.1.2].
- Mas+2025 found that outliers bias M, so outlier removal matters. A peak-to-peak amplitude worked better than the 5-95% range on sparse Gaia data. Q/M classes often changed between Gaia, K2 and ZTF for the same star.

## 4. Detecting one long dip in sparse, irregular sampling

**Why skewness > 1.2 misses long events (our derivation).** Take a noise-free box dip that covers a fraction f of the epochs. Its magnitude skewness is (1 − 2f)/sqrt(f(1 − f)).
- Skewness 1.2 needs f < ~0.24. Skewness 0.8 corresponds to f ≈ 0.31, and skewness 0 to f = 0.5.
- So our skew 0.8-1.2 misses are dips covering roughly a quarter to a third of the epochs. Gaia17bpp's recorded skewness of 0.18 (`docs/trial_log.md` #7) fits f ≈ 0.45.
- For the same box, M ≈ 0.5/sqrt(f(1 − f)) >= 1 for any f < 0.5, and it flips to about −1 once f > 0.5, because the median moves into the dip.
- So M tolerates dips up to half the baseline. Neither statistic can flag an event that covers most of the baseline, which needs an external baseline (Section 7, item 2).

**Statistics tested in the literature:**

| Approach | Published use for dips/fades | Verdict for us |
|---|---|---|
| Biweight z-score with a points-in-dip count [T25] | Main ZTF dipper search | Copy the ">= 3 points in dip" rule for Gaia light curves |
| M asymmetry [C14, B20, Mas25, A26] | YSO dipper classification; top-ranked RF feature in [He18] | Copy. Already in DR4 `vari_yso.asymmetry_index_g`, but only for 218k YSO candidates |
| Seasonal-median trend fits [P25a, P25b] | Two ASAS-SN slow-variable searches | Copy for slow declines |
| Dips vs humps about a continuum [S19, S22; suggested in J25] | NSVS/ASAS-SN Boyajian analogs | Copy as a brightening veto |
| Stetson + von Neumann η + detection fraction [L24] | VVV high-amplitude search, 167/175 recovered | Partly transferable. From the two definitions, Gaia Abbe = η/2 (our derivation), so η < 0.5 corresponds to abbe_mag_g_fov < 0.25. Gaia's Stetson is the J index with different pairing, so I thresholds do not carry over |
| IQR and 1/η [Sok17] | General variability detection, 18 indices tested on 127k light curves; best judged against stars of similar brightness | Use magnitude-relative thresholds |
| Fraction-beyond-n-σ and percentile-ratio features [R11] | Used as RF features in [He18] | Features only, not cuts |
| Bayesian Blocks [Sca13] | Calibrated against simulated constant sources for sparse X-ray light curves; max-deviation beat it for flares, Bayesian methods won for stochastic variability [Bu22] | I found no published dipper/fader search using it [UNVERIFIED]. If used, calibrate its false-alarm rate on our null light curves |
| Changepoint detection | None found in dimming searches [UNVERIFIED] | Not recommended without a published precedent |
| Gaussian-process residuals | GPs were used for camera intercalibration [J25, P25a] and for characterising Gaia17bpp, not for detection | Not recommended for detection |
| Trimmed range (5-95%) | DR4 `trimmed_range_mag_g_fov` [G26] | Do not use as a cut: a 30-100 d dip in a 40-70 point Gaia light curve can have fewer than 5% of the points |

**Gaia's own statistics recommended for this job:**
- `vari_gvd_classifier_feature` holds magnitude-calibrated p-values for every metric, one-sided where relevant: `skewness_mag_g_fov_right_pval` (dimming side), `abbe_mag_g_fov_left_pval` (smooth side), `kurtosis_*`, `outlier_median_*`, `stetson_*`. Each p-value comes from fitting the metric's distribution per magnitude bin [G26 §3]. Their example query selects `abbe_mag_g_fov_left_pval < 0.01`.
- For dimming, skewness in magnitudes separates better than skewness in flux; in flux it is the brightening side that separates better [G26 Fig. 7 discussion].
- The Abbe distribution of 1M random sources at G = 16.0-16.1 peaks near 0.9 [G26 Fig. 2], so our Abbe < 0.65 cut sits in the tail at that magnitude.
- Spurious scan-angle signals: GVD recommends upper limits between 0.5 and 0.8 on |`phot_g_corr_ipd`| and `phot_g_corr_exf` (table `spurious_signal`), depending on the class and the purity wanted. Of 3756 GVD-variable galaxies with folded Abbe < 0.1, 82% had |spearman_g_ipd| >= 0.8 [G26 §5]. Our code uses `phot_g_scanangle_sig24` and `astro_scanangle_sig35` instead (`src/dimming.py` line 44).
- DR4 supervised classification [Ch26]:
  - Method: one-vs-rest XGBoost per class on 158 features (`vari_classifier_feature`); XGBoost beat random forest in their tests.
  - Training sets: YSO 12,460 (including a DIP subclass), RCB 190, ECL 56,018, LPV 178,577.
  - Scores are over-confident, especially for small classes (Platt scaling given), and training sets can leak sky position, e.g. GDOR candidates crowd the Kepler field.

## 5. Supervised ranking on summary features

| Paper | Model, features | Labels needed | Measured result | Caveat |
|---|---|---|---|---|
| Hedges+2018 [He18] | Random forest, 25 decorrelated features (from > 60) incl. M, period, turning-point groups, wavelet std | 22 literature dippers; after one vetting round 40 | Cross-validated dipper recall 68% to 86% (95% with IR colours, which they left out); 200 retrains on 80/20 splits | Main confusion with β Lyr / β Per EBs. M alone does not separate dippers from β Lyr |
| Richards+2011 [R11] | Random forest, 25 classes | 1542 labelled stars | 22.8% overall error | Periodic classes dominate |
| Chornay+2026 [Ch26] | XGBoost one-vs-rest, 158 Gaia features | 10^2-10^5 per class | 5-fold CV; calibrated by Platt scaling | Over-confident; sky leakage |
| Malanchev+2021 [M21] | Unsupervised, with expert labels afterwards | 277 reviewed | 68% bogus | Most "anomalies" are artefacts |

For a dipper-vs-rest classifier, the evidence says ~20-40 positives are enough to reach 70-85% recall when features include an asymmetry measure and a periodicity measure, provided the labelled set is grown by one round of human vetting.

## 6. How completeness and reliability were reported

- **Injection-recovery on real control light curves**, as an efficiency grid in depth × duration [T25]. Their control set was 10^4 stars and 10^5 injections. Ours is 16 light curves.
- **Recovery of previously known objects** found by other means: 11/12 [J25]; KH 15D missed [H26]; 20/20 DR4-catalogue sources recovered in the VIRAC2 search [L24].
- **Contamination from a uniform subsample** re-reduced with stricter photometry: ~90% [T25].
- **Funnel counts** at each cut, plus the ordered list of false-positive causes [L24, P25a, J25].
- **Symmetry null test**: brightening vs fading counts [P25a, P25b].
- **Cross-validated confusion matrices** for supervised models [He18, Ch26].
- None of the dimming searches reports a calibrated false-discovery rate. All of them end in visual inspection, and [T25] says plainly that its selection function is not characterised.

## 7. Ranked improvements for our selection

Constraints: each item is copied from a published method with a measured result, uses only existing DR4 columns or a few hundred DataLink light curves, and needs no deep learning. Thresholds are the published ones where they transfer. Where they do not, the threshold is to be set on the dev data only.

| Rank | Change | Exact statistic or cut | Source | Expected effect | Validation |
|---|---|---|---|---|---|
| 1 | Replace "skew > 1.2" as the only asymmetry gate with the M index | Light curves: M = (mean of top+bottom 10% of G mags − median G)/σ_G, keep M > 0.25, after the outlier rejection of [Mas25]. Server side, to choose which light curves to fetch: keep (skew > 1.2) OR ((mean_mag_g_fov − median_mag_g_fov)/std_dev_mag_g_fov > c). This proxy is our derivation, not a published statistic, and c must be set on injections | Cody+2014 thresholds as used in [B20], [Mas25], [A26]; M was the top RF feature in [He18] | Recovers box-like dips covering up to ~50% of epochs (skewness stops at ~24%). This targets the skew 0.8-1.2 misses. Brightenings give M < 0, so the 1% false-positive rate should hold | Injections: add durations 700-2500 d and measure recall vs covered fraction. Inverted injections for false positives. Alerts: V2 dev half to set c, test half once |
| 2 | Add a long-event branch: binned-median trend fit, plus an external pre-Gaia baseline for events longer than half the baseline | Bin each G light curve in time (bin width to be set on injections; ASAS-SN used observing seasons), fit linear and quadratic functions to the bin medians, take the implied Δ over the baseline; keep fading with Δ >= our 0.45 mag range cut. For events covering > 50% of epochs, compare DR4 median G with pre-2014 photometry (2MASS/PS1/AllWISE colours predicted from the star's SED) and flag stars much fainter in Gaia than before | [P25a], [P25b] trend fits; [L24] 2MASS/UKIDSS pre-survey bright state; [P25b] survey-vs-REFCAT magnitude comparison | Recovers slow declines and Gaia17bpp-like events, which skewness and M cannot see. The ASAS-SN 0.03 mag/yr threshold does not transfer to a 5.5 yr baseline, so we use our own amplitude cut | Brightening/fading count balance on the branch output [P25a]. Comparison stars of similar G within the same field must not show the trend [Sch16, Hip16]. Gaia17bpp and the 5 in-window objects must pass |
| 3 | Use Gaia's recommended spurious-signal fields | Add \|phot_g_corr_ipd\| < t and phot_g_corr_exf < t from `spurious_signal`, with t chosen in 0.5-0.8 on the dev half | [G26] recommendation; 82% of spurious-variable galaxies had \|r\| >= 0.8 | Removes scan-angle and flux-excess artefacts that the current sig24/sig35 filter may let through, which cuts vetting cost | Check how many V2 dev-half alerts and injections each t removes; freeze t, then run once on the test half. Inspect a uniform random sample of the removed sources, as [T25] did |
| 4 | Replace fixed skew/Abbe thresholds with magnitude-calibrated ones | Join `vari_gvd_classifier_feature`; require skewness_mag_g_fov_right_pval < p1 and abbe_mag_g_fov_left_pval < p2 (GVD's example used 0.01) instead of skew > 1.2 and Abbe < 0.65 | [G26] p-values; magnitude-relative thresholds in [B20] (90th percentile), [Mas25] (97th), [Sok17] | Uniform false-positive rate across G; bright stars with modest skew but tiny errors stop being lost, and faint noisy stars stop flooding the list | Report recall per G bin on injections before and after. Choose p on the dev half only; compare hit counts on the same 80 pixels (V2 criterion 2) |
| 5 | Triage hits with Q/M classes and multi-band coherence before visual review | For each fetched light curve: Q (GLS or structure-function timescale, Savitzky-Golay waveform) and M, with Cody class boundaries; send EB-like (Q < 0.11, M > 0.25) and symmetric (\|M\| <= 0.25) cases to the back of the queue. Require the dip in BP and RP at the same transits, with >= 3 epochs in the dip. Histogram dip-minimum epochs across the shortlist and drop epochs shared by many unrelated stars | [A26]/[Mas25]/[B20] Q/M; [T25] g/r confirmation, >= 3 points, night-overdensity removal; [J25] two-camera rule; [L24] pair-based Stetson | Separates the EB/LPV/YSO-dipper mix that dominates hits; removes single-band and single-epoch artefacts | On manually vetted shortlist leads (`docs/manual_alert_vetting.md`): confusion matrix of Q/M class vs human label. Injections must still pass the coherence and >= 3-point rules |
| 6 | Once ~20-40 vetted positives exist, rank with a random forest instead of hand-tuned sort keys | ~25 decorrelated features: vari_summary moments, GVD p-values, M, Q, BP/RP coherence, colour slope. Repeat 80/20 retraining 200 times; inspect the 0.2-0.4 probability band. No sky coordinates as features. Use DR4 class scores as features only, never as hard vetoes | [He18] recipe and label counts; [Ch26] leakage and over-confidence; [L24] VIVACE mislabelling; [H26] KH 15D loss | Fewer EB/LPV/YSO hits at the top of the review list | Cross-validated recall/precision on labelled leads, then a frozen model scored once on the V2 test half. Report calibration |

Not in the top six, but worth recording:
- Our RUWE < 1.4 cut removed 13 alert dimmers (`docs/trial_log.md` #23b). Disk occulters are often binaries [H26, Gaia17bpp], and [T25] notes that high RUWE can come with young discs. This argues for using RUWE as a flag rather than a cut. It is an argument from bias, not a published measured result.
- Tzanidakis-style spatio-temporal clustering needs epoch times for all hits, so it only fits the light-curve stage (item 5).

## 8. Validation protocol (avoid tuning on test data)

1. Grow the null/injection control set. [T25] drew 10^4 control light curves uniformly in sky and magnitude from stars that failed their trigger. We use 16. A few hundred DataLink light curves, drawn the same way from stars failing `range_mag_g_fov > 0.45`, would give per-magnitude recall and false-positive rates with useful error bars.
2. Recompute every server-side statistic used in a cut from the injected epoch photometry, using the vari_summary formulas (skewness, Abbe, mean, median, std).
3. Keep the pre-registered V2 split of the 148 alerts (`docs/trial_log.md` #24). Tune thresholds (c, t, p1, p2, bin width) on injections and the dev half only. Score the test half once, with Wilson intervals. Gaia17bpp and the 5 in-window dimmers are must-pass checks, not tuning targets.
4. Null tests that need no labels: brightening/fading balance [P25a]; inverted-injection false-positive rate; dip-epoch overdensities [T25]; comparison stars of similar G in the same field for any trend detection [Sch16].
5. Report funnel counts and the ordered list of false-positive causes after visual review, as [L24] and [J25] did, so the next round can automate the commonest cause.

## 9. Not verified or not found

- DR4 vari_summary formulas: I used the DR3 data-model definitions. The DR4 page URL I tried returned 404 [UNVERIFIED for DR4].
- Whether `gaiadr3` external cross-match tables (2MASS, PS1 best neighbours) can be joined to DR4 via `gaiadr4.dr3_neighbourhood` on the same TAP service [UNVERIFIED]. Item 2 can instead use our cached AllWISE data and client-side cross-matches for the shortlist.
- Published dipper/fader searches that use Bayesian Blocks, changepoint detection or GP residuals for detection: none found [UNVERIFIED].
- Cody & Hillenbrand 2018 and Gaia17bpp: abstract only.
- The Gaia "dipper" statistics recommendation by Marton+2023 (DR3 YSO validation): not read beyond the search snippet [UNVERIFIED]. The DR4 YSO paper [A26] supersedes it for our purposes.

## Sources

Full text read:
- [T25] Tzanidakis et al. 2025, ZTF main-sequence dippers. https://arxiv.org/abs/2508.03964
- [J25] JoHantgen et al. 2025, big dippers in ASAS-SN. https://arxiv.org/abs/2507.19594
- [P25a] Petz & Kochanek 2025, long-term variability in ASAS-SN. https://arxiv.org/abs/2501.14058
- [P25b] Petz et al. 2025, The Unhurried Universe. https://arxiv.org/abs/2507.07174
- [L24] Lucas et al. 2024, most variable VVV sources, MNRAS 528, 1789. https://arxiv.org/abs/2401.14471
- [H26] Hu et al. 2026, six circumbinary disk occultation candidates from ZTF. https://arxiv.org/abs/2601.16828
- [S22] Schmidt 2022, Boyajian's-star analogs, second list. https://arxiv.org/abs/2111.01208
- [B20] Bredall et al. 2020, ASAS-SN dippers in Lupus, MNRAS 496, 3257. https://arxiv.org/abs/2005.14201
- [He18] Hedges, Hodgkin & Kennedy 2018, K2 dippers with a random forest, MNRAS 476, 2968. https://arxiv.org/abs/1802.00409
- [Mas25] Mas et al. 2025, Q/M on Gaia DR3 YSO light curves. https://arxiv.org/abs/2503.23530
- [A26] Audard et al. 2026, Gaia DR4 YSO variability. https://arxiv.org/abs/2612.03491
- [G26] Gavras et al. 2026, Gaia DR4 general variability detection. https://arxiv.org/abs/2612.05842
- [Ch26] Chornay et al. 2026, Gaia DR4 supervised classification. https://arxiv.org/abs/2612.02893

Abstract or summary only:
- [S19] Schmidt 2019, ApJL 880, L7. https://iopscience.iop.org/article/10.3847/2041-8213/ab2e77
- [C14] Cody et al. 2014, CSI 2264. https://arxiv.org/abs/1401.6582
- [CH18] Cody & Hillenbrand 2018, K2 Upper Sco. https://arxiv.org/abs/1802.06409
- [M21] Malanchev et al. 2021, ZTF DR3 anomalies. https://arxiv.org/abs/2012.01419
- [Sok17] Sokolovsky et al. 2017, variability indices. https://arxiv.org/abs/1609.01716
- [R11] Richards et al. 2011, RF variable-star classification. https://arxiv.org/abs/1101.1959
- [Sca13] Scargle et al. 2013, Bayesian Blocks. https://arxiv.org/abs/1207.5578
- [Bu22] Buchner et al. 2022, eROSITA variability methods. https://arxiv.org/abs/2106.14529
- [Sch16] Schaefer 2016, KIC 8462852 century fade. https://arxiv.org/abs/1601.03256
- [Hip16] Hippke et al. 2016, DASCH plate accuracy. https://arxiv.org/abs/1601.07314
- [WS16] Wright & Sigurdsson 2016. https://arxiv.org/abs/1609.03505
- [Gaia17bpp] Tzanidakis et al. 2023. https://arxiv.org/abs/2306.12409
- [VVV-WIT-08] Smith et al. 2021. https://arxiv.org/abs/2106.05300
- Gaia DR3 vari_summary definitions (Abbe, skewness, Stetson J, trimmed range). https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_variability_tables/ssec_dm_vari_summary.html
