# Direction review (2026-12-06, end of day 1)

I re-read `Gaia Discovery Project.txt` in full, all four steering files, `Astronomy Theory.txt` and `Machine Learning resources.txt`. Evidence: `results/competition.csv` (arXiv attention map), `results/recovery_test.csv`, and `docs/trial_log.md`.

## 1. Are we following the document? Principle by principle

| Principle | Verdict | Evidence / what changes |
|---|---|---|
| 1. Unexplored first | **Partly.** Track A is on a 3-day-old product that DPAC explicitly left open. Track B had to be repositioned after we found Tzanidakis+2025. **Gap:** the newest DR4 products (epoch spectra, RV time-series statistics, OA outliers, residual images) are untouched by us. | Section 3 below |
| 2. Max discovery probability | **Partly.** The global outlier ranking returned mostly known rare classes (13 of the top 15). | Rank *within* populations (done: `strat_score`) and *across modalities* (new plan) |
| 3. Realistic scale | **Yes.** About 30 MB; indexed per-pixel server-side queries; cache plus ADQL provenance. | Keep |
| 4. Learn from others | **Yes, ongoing.** Round 1 and 2 knowledge-base notes; competition map. | This doc |
| 5. Rigour / verification | **Weak.** No candidate has independent light curves yet (DataLink and ZTF problems). | ASAS-SN and WISE tools built; use them before any claim |
| 6. ML central | **Yes.** kNN, IsoForest, stratified and misfit scores; pre-registered AUC tests pass (0.82–0.84). | Extend to multimodal features |
| 7. Question assumptions | **Yes.** The recovery test caught our own filters removing the targets (see 2). | Keep testing filters on known objects |
| 8. Biases / statistics | **Partly.** Trial log and pre-registration are in place. **Gaps:** no holdout pixel set yet; v3 dimming thresholds were tuned on the test objects. | Holdout is mandatory next |
| 9. Curiosity | **Yes.** | |
| 10. Automate | **Yes.** Reusable fetch, score, review and verify pipeline. | |
| 11. Two weeks | **At risk.** Day 1 produced infrastructure and leads but no verified candidate; external services are slow. | Cut scope to 2 tracks, verify early |
| Golden rules / Karpathy | **Mostly.** Simple baselines first and root-cause fixes. One violation: I tuned v3 cuts on the test set, which is logged as such. | |

## 2. The most important finding of the day: our own filter was wrong

`recovery_test.py` ran the v2 dimming selection on published dimmers whose events fall inside the DR4 window. **It recovered 0 of 5.**
- The parallax S/N > 3 cut removed distant giants, which are the target population (Gaia17bpp has plx/err of 3.2).
- skew > 2 misses events longer than half the baseline: Gaia17bpp is faint for most of DR4 (skew 0.18, Abbe 0.002).

v3 recovers 5/5, but this is by construction, so a fresh validation set is required. This is Principle 7 in action: "commonly used filters removing potentially interesting candidates".

## 3. Competition map: where is attention low?

The counts are arXiv papers whose abstract contains both "Gaia" and the phrase (see `results/competition.csv`). This is a proxy for attention, not a census.
- **Crowded:** open clusters (786), white dwarfs (705), exoplanets (511), black holes (379), eclipsing binaries (321), RR Lyrae and quasars (290 each), brown dwarfs (265), Cepheids (264). These are poor targets for a 2-week independent effort.
- **Low attention, methods:** anomaly detection (13), autoencoder (12), self-organizing map (10), unsupervised (80), outlier (111). Machine-learning anomaly search on Gaia is still a thin literature.
- **Low attention, spectroscopic time domain:** spectral variability (6), spectroscopic variability (10), radial-velocity variability (12), epoch spectra (23). **This is the emptiest area relevant to DR4's new products.**
- **Low attention, data products:** classification outliers (0), residual images (1), diffuse light (1), source environment (4), scan angle (8), Apsis (10).
- **Low attention, populations:** R CrB (5), Hertzsprung gap (8), dippers (9), post-AGB (36), dimming (36), Wolf-Rayet (38), long-period variables (40 despite ~12M Gaia LPVs), chemically peculiar (43), symbiotics (44).
- *Artefact:* "Be stars" = 6478 is meaningless because "be" is a stop-word, so the query matched "stars". It is excluded.
- **DR4-only products with essentially no community use yet (3 days old):**
  - Epoch BP/RP and RVS spectra: about 7 billion RVS epoch spectra. DPAC used them only for LPVs, Cepheids/RR Lyrae and UCD parameters.
  - `vari_rad_vel_statistics`: 15.2M stars with RV time-series statistics.
  - `vari_unsupervised`: 101.8M; novelty search left to the community.
  - OA classification outliers: 139M. The DR3 version (56M) attracted almost no follow-up papers.
  - Residual images and diffuse light: 7M sources; DPAC visually vetted only 373.

## 4. Options scored against Principle 2

Scores run from 1 to 5, where 5 is best (for competition, 5 = least competition).

| Direction | Novelty | Population | Feasible here | Signal/noise | Verification | Competition | Total |
|---|---|---|---|---|---|---|---|
| **A+. Multimodal novelty:** latent space plus RV statistics, colour variability and astrometric noise, joined server-side | 5 | 4 (several million bright) | 5 (TAP only) | 3 | 3 | 4 | **24** |
| B. One-off dimming in giants / south / 2014-18 | 4 | 3 | 5 | 3 | 4 (ASAS-SN, WISE) | 4 | **23** |
| C. OA classification outliers (XP) | 4 | 5 | 4 | 2 (mostly faint junk at G ~ 20.4, from our pixel-84 probe) | 2 | 5 | 22 |
| D. Epoch-spectrum variability | 5 | 4 | 2 (DataLink only; unstable this week) | 3 | 3 | 5 | 22 |
| E. Residual-image extended emission | 5 | 3 | 2 (DataLink images) | 2 | 3 | 5 | 20 |
| F. Dark companions from RV scatter | 2 | 4 | 4 | 3 | 3 | 1 (very crowded) | 17 |

## 5. Decision

1. **Primary: A+ (multimodal novelty).** Extend the latent-space engine with modalities that Huijse+2026 explicitly list as not used: RV variability, astrometric noise and scan-angle astrometric signals, chromatic variability, and the OA outlier distance. This is the "underexamined data combinations" category from Principle 2. Every feature is a server-side column, so cost stays tiny. Score within CMD strata, pre-register the test, and hold out a disjoint pixel set.
2. **Secondary: B (dimming v3)**, restricted to the identified gap. Every candidate goes through independent ASAS-SN and WISE checks.
3. **Opportunistic: D.** When DataLink is stable, pull epoch XP spectra for the top ~50 A+ and B candidates only. This gives spectral variability for the strongest leads without bulk download.
4. **Dropped:** F (too competitive); E and C as stand-alone tracks for now. C's OA distance is folded into A+ as a feature instead.
