# Devil's-advocate review (2026-12-06, while the multimodal fetch runs)

The questions: are we on a good path, is it simple enough, and are the results real?

## 1. What has actually worked in astronomy (sources checked)

| Discovery | Method | Complexity |
|---|---|---|
| Gaia BH1 (El-Badry+2022, [arXiv:2209.06833](https://arxiv.org/abs/2209.06833)) | **Simple cuts** on DR3 astrometric orbit solutions, then RV follow-up and careful elimination of alternatives | No ML |
| Gaia17bpp, VVV-WIT-08, Gaia21bcv, ASASSN-21qj | Alert or **visual inspection** plus archival light curves from other surveys | No ML |
| SNAD on ZTF DR3 (Malanchev+2021, [arXiv:2012.01419](https://arxiv.org/abs/2012.01419)) | Hand-made light-curve features, 4 standard outlier algorithms, then **expert inspection** | Simple ML |
| SNAD supernova search (Pruzhinskaya+2023, [arXiv:2208.09053](https://arxiv.org/abs/2208.09053)) | Isolation Forest plus **active learning** (human labels steer it) | Simple ML |
| SNAD real-bogus (Semenikhin+2024, [arXiv:2409.10256](https://arxiv.org/abs/2409.10256)) | XGBoost, CatBoost, RF and ExtraTrees all reached AUC 0.93-0.95, so they **chose Random Forest "due to its simplicity and interpretability"** | Simple wins |
| Kepler-90i (Shallue & Vanderburg 2018, [arXiv:1712.05044](https://arxiv.org/abs/1712.05044)) | CNN, *supervised*, on a well-defined signal with thousands of labels | Deep learning, used where labels exist |
| Systematic Serendipity, Astronomaly | Density-based outliers / IsoForest plus human review | Simple ML |

**Pattern.** The discoveries come from a cheap ranking or cut, then a human looking, then independent data. The ML part is simple. The hard, valuable part is **vetting**.

**Realistic base rates** (SNAD ZTF DR3): of 277 outliers, **68% were bogus/artefacts, 24% already known, 8% new**. Our first 15 top outliers (13 known, 2 unknown) are in line with that. A run that produces 100 candidates should yield single-digit genuinely new objects, after a lot of vetting.

## 2. Simplicity audit of our own code

| Component | Simple enough? | Verdict |
|---|---|---|
| kNN distance + Isolation Forest (`score.py`) | Yes: the standard baseline used by SNAD and others | **Keep** |
| Population-stratified kNN (`score2.py`) | Yes | Keep, but fix the percentile bug (4b) |
| Class-misfit score | Simple | Keep as secondary |
| **Gradient-boosting residual model** (`score_mm.py`) | **No.** It is a black-box regressor predicting RV scatter from 18 latent dimensions. Hard to explain why a star is flagged, and easy to overfit or leak. | **Replace with a binned-median baseline:** expected log(RV scatter/error) = median within (DR4 class x G bin x BP-RP bin); score = robust z. Keep GBM only if it clearly beats the baseline on the holdout. (This is Karpathy's "simple baselines first", and the same lesson as your telco churn project.) |
| Joint kNN on 24 mixed features | Moderate | Keep, but simplify the feature list and standardise once |
| Dimming selection (`dimming.py`) | Yes: 4 summary-statistic cuts, as Tzanidakis+2025 do | Keep |
| Novelty checks (SIMBAD + VSX + alerts) | Yes | Keep, but fix the matching radius (4f) |

## 3. Are our results real? (no hallucinated or overstated claims)

What is verified, with the files that show it:
- AUC 0.838 / 0.774 (`results/bright_n40_s1_report.json`) and 0.82 stratified (`results/bright_n40_s1_scored2_report.json`).
- Dimming v2 recovered 0/5 known dimmers (`results/recovery_test.csv` history in `scratch/recovery4.txt`).
- Two uncatalogued leads: from `results/partial_bright_candidates.md`.

Corrections to how I described things earlier:
- The two "leads" were picked by me from the raw table while the uncatalogued flag was still buggy. They are **leads, not candidates**: no independent data has been checked yet.
- "AUC 0.84 means the pipeline works" is **too strong**. The test shows the score ranks *rare DR4 classes* high. Rarity is close to low density by definition, so the test is partly circular. It proves the scorer is not broken. It does not prove it finds new physics. Only vetted, uncatalogued, independently confirmed objects prove that.
- The dimming v3 recall of 5/5 is **by construction** (tuned on those objects).

## 4. Logic flaws found in our own design

a. **The sample cannot contain some of the anomalies we described.** `vari_unsupervised` holds only photometric *variables* (GVD probability > 0.5, at least 40 transits). "A constant-looking star whose RV swings" cannot appear. That hypothesis needs a separate non-variable sample from `gaia_source` joined with `vari_rad_vel_statistics`.

b. **Percentile scores saturate.** `strat_score` and `joint_nov` are within-stratum percentiles. With 25 strata, about 25 stars sit near 1.0 and the "top 40" is close to arbitrary among them. **Fix:** use the distance divided by the stratum median (like `misfit`) and rank globally.

c. **Test T1 is circular.** DPAC derived the spectroscopic binary orbits *from the same RV time series*, so "known binaries have high RV scatter" is nearly guaranteed. T1 is a plumbing check, not validation.

d. **Holdout overlap.** Seed-1 (40) and seed-2 (20) pixels are drawn independently, so on average about 0.3 pixels overlap. Overlapping pixels must be dropped from the holdout.

e. **Noisy encodings.** The training multimodal fetch did not include latent-coordinate uncertainties. Huijse+2026 warn that isolated positions are often just uncertain ones. The holdout fetch now includes them; the training set needs them too.

f. **False "new" from position matching.** Gaia positions are epoch 2017.5 and catalogue positions are about J2000. Stars with proper motion above ~170 mas/yr move more than 3" and can be missed; old VSX positions can be off by several arcsec. **Fix:** propagate positions with proper motion (columns now fetched) and use a 5" VSX radius with a magnitude sanity check.

g. **Competitor overlap on the RV angle.** Andrew+2022 ([arXiv:2206.04392](https://arxiv.org/abs/2206.04392)) already combine RUWE and RV-error excess to find triples and dark companions in DR3. "High RV scatter without an orbit" is therefore *not* new territory; it leads straight into the crowded BH/companion field. The novel part is only the cross-modal mismatch *conditioned on variability type*: pulsators with RV scatter anomalous for their class and amplitude, and large-amplitude "variables" with flat RV (blends or misclassifications).

h. **The competition map is a rough proxy**: abstracts only, and synonyms are missed. It supports the direction but cannot prove a gap. Each candidate still needs its own literature check.

## 5. Verdict

**The path is right; the engineering is slightly over-built.** Keep the two tracks, the simple scorers, the pre-registered tests and the vetting chain. Simplify the multimodal model (binned medians), fix flaws b, d, e and f, and narrow the RV angle as in g. Above all, put the effort into **vetting** a short list (independent light curves, IR, literature), because that is where every real discovery in section 1 was won.
