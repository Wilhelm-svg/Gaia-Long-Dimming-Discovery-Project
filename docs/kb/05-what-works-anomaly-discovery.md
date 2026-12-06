# 05 — What has worked in anomaly discovery (copy, don't reinvent)

Compiled 2026-12. Every number below comes from the abstract of the cited paper, which I fetched from arxiv.org (or the journal page for Koen 2026). I did not read full texts, so per-iteration label counts, inspection time and similar details are missing unless the abstract states them. Items marked **[UNVERIFIED]** are things I could not confirm from a primary source. All text is paraphrased.

---

## 1. Anomaly-discovery programmes and their measured yields

### Yield table (the numbers to plan around)

| Programme | Data | Algorithm | Inspected | Bogus | Known | New / interesting | Source |
|---|---|---|---|---|---|---|---|
| SNAD, ZTF DR3 | 3 ZTF fields, >2.25M light curves | 4 static detectors (IF and others) on hand-made light-curve features | 277 | 188 (68%) | 66 (24%) | 23 (8%), incl. 1 spectroscopically confirmed RS CVn, 4 SN candidates, 1 flare | Malanchev+ 2021, [arXiv:2012.01419](https://arxiv.org/abs/2012.01419) |
| SNAD AAD on OSC (real data) | Open Supernova Catalog | Active Anomaly Discovery (AAD, a re-weighted IF) vs static IF | top ~2% by score | – | – | AAD found ~80% more true anomalies than static IF | Ishida+ 2021, [arXiv:1909.13260](https://arxiv.org/abs/1909.13260) |
| SNAD SN search | ZTF DR3, 70 high-latitude fields | AAD (expert in the loop) | 2100 | not stated | 47 SN-like already catalogued | 57 SN-like new to TNS (2.7% of inspected); 104 SN-like in total (5%) | Pruzhinskaya+ 2023, [arXiv:2208.09053](https://arxiv.org/abs/2208.09053) |
| SNAD M-dwarf flares | ZTF DR8, >35M light curves | Parametric-fit search + active AD | 1168 | artefacts, asteroid occultations, known variables removed | – | 134 flares (11%); largest ZTF flare catalogue at the time | Voloshina+ 2024, [arXiv:2404.07812](https://arxiv.org/abs/2404.07812) |
| SNAD real-bogus | ZTF DR17, 67M light curves | RF real-bogus score added as a feature to IF and AAD | 100 per run | **AAD: 27 → 3 artefacts per 100**. Static IF: no change | – | – | Semenikhin+ 2025, [arXiv:2409.10256](https://arxiv.org/abs/2409.10256) |
| SNAD VIII workshop | 4 ZTF fields overlapping LSSTComCam | PineForest | 400 | – | 6 known objects with refined class or period | 6 uncatalogued variables (1.5%) | [arXiv:2507.06217](https://arxiv.org/abs/2507.06217) |
| SNAD SN-score | ZTF DR23, 10 extragalactic fields | PineForest + supervised SN score (AUC ~0.98) + a few labelled priors | not stated in abstract | – | – | 7 new SN candidates, 1 AGN candidate, 1 unusual Galactic variable | [arXiv:2603.09762](https://arxiv.org/abs/2603.09762) |
| Astronomaly (paper 1) | Galaxy Zoo + simulations | IF + personalised active learning | first 100 | – | – | about 2× more interesting anomalies in the first 100 than without AL | Lochner & Bassett 2021, [arXiv:2010.11202](https://arxiv.org/abs/2010.11202) |
| Astronomaly at scale | ~4M DECaLS galaxy images | Deep-learned image representation → IF → active learning | top 2000 after AL | artefacts depend strongly on data-selection cuts | 1609 merger candidates (common, not new) | 8 strong-lens candidates, 18 previously unidentified unusual morphologies (0.9%) | Etsebeth+ 2024, [arXiv:2309.08660](https://arxiv.org/abs/2309.08660) |
| A-AD head-to-head | ZTF light curves + Euclid images | Astronomaly vs Protege vs PineForest | first 100 | – | – | Light curves: Protege 83, PineForest 78, Astronomaly 38 variable stars per 100. Euclid: PineForest 70 disturbed galaxies vs 29 / 19 | [arXiv:2609.36096](https://arxiv.org/abs/2609.36096) (2026, submitted) |
| Baron & Poznanski "weirdest SDSS galaxies" | >2M SDSS galaxy spectra | Unsupervised random forest (URF) on the full spectrum | 400 | not stated | many lenses, double-peaked emitters, etc. | Only a fraction of the outliers had been reported by targeted searches | [arXiv:1611.07526](https://arxiv.org/abs/1611.07526) |
| Giles & Walkowicz "Systematic serendipity" | 4 Kepler quarters | Density-based clustering (DBSCAN-type) outlier score | <4% of each quarter flagged | artefacts present | – | Boyajian's Star recovered as a ground-truth anomaly | [arXiv:1812.07156](https://arxiv.org/abs/1812.07156) |
| Crake & Martínez-Galarza (TESS) | TESS light curves | URF | not stated | – | many are known classes with extreme parameters | Unclassified anomalies; **the anomaly types differ between Kepler and TESS**, i.e. they depend on the parent population | [arXiv:2301.10264](https://arxiv.org/abs/2301.10264) |
| Webb+ 2020 (Deeper Wider Faster) | 85,553 minute-cadence light curves | HDBSCAN + IF inside Astronomaly | not stated | – | known variables recovered | 7 uncatalogued variables + 2 flares, incl. a ~5-min M-dwarf flare | [arXiv:2008.04666](https://arxiv.org/abs/2008.04666). Note: this paper uses DWF data, not ASAS-SN as the brief assumed |
| Planet Hunters TESS (citizen science) | First 26 TESS sectors | 22,000 volunteers + clustering of their marks; team vets the top 500 per sector | 500 per sector | – | Recovered 85% of TOIs >4 R⊕ and 51% of 3–4 R⊕ | 90 new planet candidates (73 single-transit) | Eisner+ 2021, [arXiv:2011.13944](https://arxiv.org/abs/2011.13944) |
| ZTF main-sequence dipper search | 63M Gaia eDR3 FGK dwarfs × ZTF | Custom dip-scoring algorithm, scalable workflow | not stated | – | – | 81 new dipper candidates | Tzanidakis+ 2025, [arXiv:2508.03964](https://arxiv.org/abs/2508.03964) |
| Gaia DR3 astrometric orbits → substellar companions | ~170k DR3 orbit solutions | Semi-supervised AD + XGBoost/RF | 20 best candidates | 3 false-positive orbit solutions (15%) | – | 1 confirmed BD (G 15-6) via archival RVs, 9 BD candidates | Sahlmann+ 2025, [arXiv:2404.09350](https://arxiv.org/abs/2404.09350) |

### Gaia-specific unsupervised / outlier work

- **Gaia DR3 Outlier Analysis (OA)**: DPAC CU8 ran an unsupervised clustering (a SOM) over 56M sources that its supervised classifier handled poorly, then attached labels to the clusters. It is published per neuron, not as a ranked anomaly list. Delchambre+ 2023, [arXiv:2206.06710](https://arxiv.org/abs/2206.06710).
- **Huijse+ 2025 (DR3)**: three VAEs (XP spectra, G-band magnitude-difference distributions, folded light curves) compress 4M variables into a 15-d latent space. Light curves and XP spectra turned out to be complementary. The authors state the space is useful for outlier detection but did not run a search. [arXiv:2505.16320](https://arxiv.org/abs/2505.16320).
- **Huijse+ 2026 (DR4)**: 18-d latent coordinates for 101,836,005 variables are published as `vari_unsupervised`. Rectangular cuts in the 2-d projection recover classes with purity 0.58–0.92, and γ Dor stars reappear that the supervised classifier had merged into another class. [arXiv:2612.03624](https://arxiv.org/abs/2612.03624).
- **Gaia RVS metric learning** (Poznanski group, 2025): self-supervised embedding plus anomaly scores for ~1M DR3 RVS spectra, released as an interactive portal. It is a tool paper with no discovery yield. [arXiv:2508.00071](https://arxiv.org/abs/2508.00071).
- **Gaia Science Alerts**: very low false-positive rate, and external completeness for SNe of 0.46 (limited by the scanning law). Many named dimming objects (Gaia17bpp, Gaia20eae, Gaia20ehk) came out of this stream. Hodgkin+ 2021, [arXiv:2106.01394](https://arxiv.org/abs/2106.01394).
- **[UNVERIFIED]** I found no "Gaia DR3 outliers" paper with a discovery yield beyond the items above.

### Kepler/TESS

- **Boyajian's Star (KIC 8462852)**: aperiodic dips of up to ~20%, each lasting 5–80 days. The evidence package was high-resolution spectroscopy, SED, RVs, high-resolution imaging, Fourier analysis, and an explicit check that the dips are not instrumental. Boyajian+ 2016, [arXiv:1509.03622](https://arxiv.org/abs/1509.03622). The discovery by Planet Hunters volunteers is widely documented and the author list includes citizen scientists, but the abstract does not describe the discovery route. **[Discovery route UNVERIFIED from the abstract]**
- **[UNVERIFIED]** Martinez-Palomera et al. anomaly search: I could not identify which paper the brief means. The search found only his HiTS catalogue and photometry tools, so I left it out.
- **Fermi/eROSITA**: not researched (out of scope for optical dimming). **[NOT COVERED]**

### Main lessons from section 1

1. **Raw unsupervised output is mostly junk or known.** In the only unfiltered static-IF yield published (Malanchev 2021), 68% was bogus, 24% known and 8% new. Plan for 1.5–8% "new" per inspected candidate.
2. **Active learning roughly doubles yield** in the first ~100 inspections (Astronomaly ×2, AAD +80% vs IF). Etsebeth 2024 concluded that anomaly detection alone was insufficient.
3. **Artefacts are the main cost.** A cheap supervised real-bogus score cut artefacts ninefold under AAD (27 → 3 per 100).
4. **"Interesting" usually means rare-known** (1609 of 1635 Astronomaly hits were mergers). Novelty needs a separate cross-match step.
5. **What counts as anomalous depends on the population** (Kepler vs TESS gave different anomaly types). Rank within comparable populations.

---

## 2. Which algorithmic choices mattered

| Question | Evidence | Verdict |
|---|---|---|
| IF vs LOF vs kNN vs AE | Malanchev 2021 used 4 detectors together. No astronomy paper I found shows one static detector clearly beating the others on discovery yield. The measured gains all come from feedback (AAD/PineForest/Astronomaly) and filtering, not from the choice of base detector. | IF is the standard base (fast, works on a laptop). The detector choice is second-order. **[No direct head-to-head found for LOF/kNN/AE yield; UNVERIFIED]** |
| Feature engineering vs learned representation | SNAD runs every result on hand-made light-curve features. Baron and Crake run URF on raw spectra or light curves. Etsebeth needed a deep representation for images. Huijse shows learned Gaia latents separate classes well but have no published discovery yield yet. | For light curves, hand features plus trees have a proven yield. Use the learned latents as extra features, not as the only input. |
| Active learning: how many labels | Gains are measured in the **first 100** inspected (×2, +80%). A-AD head-to-head: 78–83 hits per 100 for PineForest/Protege vs 38 for Astronomaly on light curves. The value of prior labels depends on what the prior sample contains (2609.36096). SN-score paper: "a small set of labelled priors" speeds up discovery. | Budget ~100–400 labels in total. The exact number per iteration is not in the abstracts **[UNVERIFIED]**. |
| Ranking within populations | Crake 2023: anomaly types depend on the parent population. Astronomaly at scale: data-selection cuts change the artefact vs rare-object trade-off. | Stratify by CMD region, magnitude and number of epochs, then rank inside each stratum. |
| Real-bogus filtering | Semenikhin 2025: XGBoost, CatBoost, RF and ExtraTrees all reach AUC 0.93–0.95; they chose RF for simplicity. Adding the score fixed AAD (27 → 3 artefacts per 100) but did nothing for static IF. Malanchev 2021 found a simple 2-d relation that flags bogus light curves. | High payoff, low effort. Add the score as a **feature inside active learning**, not only as a pre-cut. |
| RF vs gradient boosting; simple vs deep | Semenikhin: tree models perform the same. Lochner+ 2016 SN classification ([arXiv:1603.00882](https://arxiv.org/abs/1603.00882)): BDTs beat NB, kNN, SVM and ANN (AUC 0.98), and a **representative training set mattered more than the algorithm**. Grinsztajn+ 2022 ([arXiv:2207.08815](https://arxiv.org/abs/2207.08815), outside astronomy): trees beat deep nets on medium-size tabular data. | Use trees on tabular features. Spend effort on labels and representativeness, not on architectures. |

---

## 3. Small-team / serendipitous dimming discoveries: method, evidence, time

| Object | How found | Evidence package that got it published | Discovery-to-paper time (from public dates) |
|---|---|---|---|
| **Gaia17bpp**: giant, ~4.5 mag dimming lasting >6.5 yr ([arXiv:2306.12409](https://arxiv.org/abs/2306.12409)) | Serendipitous (Gaia alert name; UW PhD student plus advisor). A small team | Optical-to-IR SED → M0 III, Teff 3850 K, R 58 R☉. 66 years of archival photometry showing no other event. GP fit to optical and IR light curves. W1−W2 colour change during the dip. Model of an oblate occulting disk (~1.4 AU) | Alert 2017 → arXiv 2023 (~6 yr; most of that was waiting for the event to finish) |
| **VVV-WIT-08**: giant, 97% achromatic dip lasting a few hundred days ([arXiv:2106.05300](https://arxiv.org/abs/2106.05300)) | Serendipitous, in VVV (the "WIT" designation is the VVV team's "What Is This?" label **[label meaning UNVERIFIED]**) | Independent OGLE V and I plus VVV Ks light curves showing the dip is achromatic. Only one event in 17 years. Elliptical-occulter model with size and velocity limits. Chance foreground alignment ruled out. Two more VVV candidates found → a proposed class | Event 2012 → arXiv 2021 |
| **ASASSN-21qj** ([arXiv:2310.08360](https://arxiv.org/abs/2310.08360), Nature) | ASAS-SN optical dimming, then archival NEOWISE showed an IR brightening 2.5 yr earlier. Amateur observers (AAVSO) are co-authors | Two independent instruments with a physical link: a 1000 K IR excess at 4% of L* lasting ~1000 d, followed by a wavelength-dependent ~500-d optical eclipse. Timing gives an orbital constraint. Collision model | Event 2021 → Nature Oct 2023 (~2 yr) |
| **Gaia20eae** ([arXiv:2112.04140](https://arxiv.org/abs/2112.04140)) | Gaia Science Alert (~3 mag brightening) | Pre-outburst SED (Class II YSO). Colour-magnitude evolution (grey). Multi-epoch Hα. NIR emission-line spectra. Accretion rate | Alert 2020 → arXiv Dec 2021 (~1.5 yr) |
| **Gaia20ehk = Gaia-GIC-1** ([arXiv:2603.10952](https://arxiv.org/abs/2603.10952)) | Gaia alert dipper, same lead author as Gaia17bpp | Pre-dimming SED (young F star). 380.5-d periodicity in Gaia G before the event. WISE IR excess at ~900 K. Confirmation with **SPHEREx**. Dust-mass and area estimates. Spectroscopy showed no strong features (it was published anyway) | Alert 2020 → arXiv 2026 |
| **Gaia BH1** ([arXiv:2209.06833](https://arxiv.org/abs/2209.06833)) | Selected from the DR3 astrometric orbit catalogue | Gaia orbit plus independent RVs that validate and refine it. Spectroscopy rules out a luminous companion. Mass 9.62±0.18 M☉. No non-BH scenario survives | DR3 release Jun 2022 → arXiv Sep 2022 (**~3 months**) |
| **G 15-6 BD** (Sahlmann+, [arXiv:2404.09350](https://arxiv.org/abs/2404.09350)) | ML ranking of DR3 orbits | Confirmed with **external archival RVs**, so no new telescope time was needed | – |
| El-Badry review, "Gaia's binary star renaissance" ([arXiv:2403.12146](https://arxiv.org/abs/2403.12146)) | Review | Stresses the limitations of Gaia solutions and the need for ground-based follow-up | – |

**Citizen science Gaia Vari (Zooniverse)**: the project exists (classification of Gaia variables, led by the DPAC variability group). **[UNVERIFIED]** I found no results paper with yields.

### Minimum evidence package (common to all the dimming cases above)
1. The event is seen in **at least two independent instruments or surveys** (Gaia + ASAS-SN/ZTF/OGLE/VVV/ATLAS, or optical + WISE/NEOWISE).
2. **Artefacts and blends excluded**: the source environment checked, no neighbour or asteroid, no scan-law signal.
3. **Host characterised** from archival data: SED fit giving Teff, R and class, Gaia distance, CMD position.
4. **Colour behaviour** during the event (achromatic vs reddening; IR excess or not).
5. **Long-baseline uniqueness**: how often has this happened (DASCH/APPLAUSE plates, 17–66 yr in these cases).
6. **A physical model fit**, even a simple one (occulting disk, dust clump), with size and speed constraints.
7. **Novelty check** against SIMBAD, VSX, Gaia alerts and the literature.

None of the dimming papers above needed new telescope time to make the initial claim, except Gaia20eae (spectra) and Gaia BH1 (RVs). Gaia-GIC-1 was published despite featureless spectra.

---

## 4. Statistical validation practice for large searches

- **False discovery rate**: Miller+ 2001 introduced Benjamini–Hochberg FDR to astronomy. It gives a similar number of true detections to a fixed-sigma cut with far fewer false ones, and it adapts to correlated data. [arXiv:astro-ph/0107034](https://arxiv.org/abs/astro-ph/0107034).
- **Look-elsewhere / trial factors**: Gross & Vitells 2010 give a fast trial-factor estimate when a search scans a parameter range. The trial factor grows roughly linearly with the local significance. [arXiv:1005.1891](https://arxiv.org/abs/1005.1891). This applies directly when scanning dip times or durations.
- **Injection-recovery / completeness and reliability**: the Kepler DR25 Robovetter was run on injected transits and on simulated false alarms (inverted and scrambled light curves). It reported >85% completeness and >98% reliability for P<100 d, falling to 76.7% and 50.5% for long-period, low-S/N cases. Thompson+ 2018, [arXiv:1710.06758](https://arxiv.org/abs/1710.06758). Copy the pair of metrics: completeness from injections, reliability from simulated false alarms.
- **Recovery of known objects as a validation set**: Planet Hunters TESS measured its detection efficiency against the TOI list (85% for >4 R⊕). Giles & Walkowicz used Boyajian's Star as ground truth. The Gaia DR4 AGN periodicity search derived empirical FAPs from 100,000 red-noise simulations ([arXiv:2505.16884](https://arxiv.org/abs/2505.16884)).
- **Holdouts**: Lochner 2016 showed that a non-representative training set degrades classification whatever the algorithm. Keep a labelled holdout that resembles the search population.
- **Pre-registration**: **[UNVERIFIED]** I found no astronomy anomaly-search paper that formally pre-registered. Blind analyses exist in cosmology, but I did not check them here. Simple equivalent: freeze the cuts and scoring before looking at the top-ranked list, and log every trial.

### Koen 2026, "Statistical Issues Often Overlooked when Analyzing Astronomical Data" (ApJS, published 2026-01-15, [doi:10.3847/1538-4365/ae25eb](https://iopscience.iop.org/article/10.3847/1538-4365/ae25eb/meta))
Source: the journal introduction. **I found no arXiv id; the arXiv API returned no match.** Section by section:
- §2 **Multiple testing**: applying the same test to many datasets gives a fraction α of false positives even when every null is true. A very small α throws away true positives, so consider alternatives such as FDR.
- §3 **Large-N significance**: tiny, unimportant deviations become highly "significant" in big samples. Judge effect size with common sense.
- §4 **Focusing on the largest effects** (winner's curse; part of the credibility crisis): top-ranked effects are inflated.
- §5 **Post-selection inference**: choosing a model after looking at the data invalidates its confidence intervals. The paper says this affects most published papers.
- §6 **Stein's paradox**: the naive multivariate mean is not the most efficient estimator. Shrinkage helps.
- §7 **Likelihood-ratio statistics** fail when regularity conditions fail (e.g. parameters on a boundary, such as testing for an extra component), and **AIC/BIC inherit the problem**.
- §8 Better-known but often ignored problems: unchecked model assumptions, weak goodness-of-fit tests, misuse of Pearson χ², abuse of reduced χ².

Implications for us: (a) rank candidates rather than quote per-object p-values; (b) if we do quote p-values across many sources, use BH-FDR; (c) expect our top candidates' dip depths and significances to be overestimated, and re-measure them on independent data; (d) don't use Δχ²/AIC to "detect" a dip component without simulation-calibrated thresholds.

---

## 5. Ten copy-this recommendations, ranked by payoff vs effort (laptop, ~2 weeks)

| # | Recommendation | Copied from | Effort | Expected payoff |
|---|---|---|---|---|
| 1 | **Artefact gate first**: apply the DR4 `spurious_signal` scan-law filter, the duplicate and neighbour checks, and a small RF real-bogus score trained on our first ~100–200 labelled light curves. Feed the score into the active learner as a feature. | Semenikhin 2025 (27 → 3 artefacts per 100 under AAD); Malanchev 2021 (68% bogus without it) | Low (½ day) | Very high: it removes the largest cost |
| 2 | **Active anomaly detection with `coniferest` PineForest/AAD** on top of IF. Label in batches. Budget ~200–400 labels in total and track hits per 100. | Ishida 2021 (+80%), Lochner & Bassett 2021 (×2 in the first 100), 2609.36096 (PineForest 78 per 100 on ZTF light curves) | Low (pip install; ~1 day) | Very high |
| 3 | **Inject synthetic long dimmings** (grid of depth 0.1–5 mag, duration 30 d to >1000 d, symmetric and skewed) into real Gaia DR4 epoch light curves of quiet stars, and report recall per cell. Also run scrambled and inverted light curves to estimate reliability. | Kepler Robovetter (Thompson 2018) | Low–medium (1 day) | High: it turns "we found X" into a measured completeness, which referees ask for |
| 4 | **Known-object recovery test**: confirm the pipeline ranks Gaia17bpp, Gaia20ehk/Gaia-GIC-1 and Gaia alert dimmers near the top, and that it recovers Tzanidakis+ 2025's dippers inside the overlap. | Giles & Walkowicz (Boyajian as ground truth); Planet Hunters TESS (TOI recovery) | Low | High: sanity check plus a selling point in the paper |
| 5 | **Rank within strata** (CMD region × magnitude × number of epochs), not over the whole sky. | Crake 2023; Etsebeth 2024 | Low | Medium–high: fewer "giants are weird" trivial hits |
| 6 | **Tree models on hand-built dip features**, with the DR4 `vari_unsupervised` 18-d latents added as extra features. No custom deep nets. | Semenikhin 2025, Lochner 2016, Grinsztajn 2022; Huijse 2026 | Low | Medium: fast and explainable |
| 7 | **Automated novelty check** before any human looks: SIMBAD, VSX, Gaia `science_alerts`, ASAS-SN/ZTF variable catalogues, literature. Expect ~25% of real hits to be known. | Malanchev 2021 (24% known); Pruzhinskaya 2023 (47/104 known) | Medium (1 day, reusable) | High: it avoids "rediscoveries" |
| 8 | **Two-instrument rule plus the minimum evidence package** (section 3) for every candidate we report: independent survey light curve, SED and host class, colour behaviour, WISE/NEOWISE IR, neighbour and blend check, simple occulter model. | Gaia17bpp, VVV-WIT-08, ASASSN-21qj, Gaia-GIC-1 | Medium per candidate | Very high for publishability |
| 9 | **Freeze and log**: fix cuts, features and scoring before inspecting the top list; log every trial; use BH-FDR wherever p-values appear; re-measure the top candidates on independent data (winner's curse). | Koen 2026; Miller 2001; Gross & Vitells 2010 | Low | Medium: protects credibility |
| 10 | **Publish a ranked candidate catalogue plus 1–3 deep-dive objects**, using SNAD's scheme of bogus / known / new labels and stating the yield fractions. | Malanchev 2021, Tzanidakis 2025 (81 candidates), Gaia BH1 (fast turnaround on a fresh data release) | Medium | High: it is the realistic output in 2 weeks |

### Planning numbers
- Inspection budget: ~300–400 candidates in total, which SNAD-style teams have done in a workshop format **[workshop duration UNVERIFIED]**.
- Expected outcome at SNAD-like rates (1.5–8% new): **~5–30 new objects**, most of them ordinary variables new to catalogues, and probably **0–2 truly unusual dimmers**.
- Fastest known turnaround on a fresh Gaia release: ~3 months (Gaia BH1), with independent RVs. Our 2-week equivalent is archival multi-survey confirmation (recommendation 8).

## Gaps / not verified
- Per-iteration label counts and inspection times for AAD/PineForest (full texts not read).
- Direct LOF / kNN / AE vs IF discovery-yield comparisons in astronomy: none found.
- Gaia Vari results, Martinez-Palomera anomaly paper, Fermi/eROSITA programmes: not found or not covered.
- arXiv id for Koen 2026: none found.
- How Boyajian's Star was discovered: from common knowledge, not stated in the fetched abstract.
