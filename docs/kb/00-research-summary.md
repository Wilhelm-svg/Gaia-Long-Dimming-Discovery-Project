# Research summary (2026-12-05/06)

Gaia DR4 came out on 2026-12-02. Everything below was checked against the sources linked. The repo's own documents list paper titles with no URLs, so I found the sources myself.

## 1. What DR4 contains (verified)

- 2.8 billion sources; `gaia_source` holds a curated 2 billion. Data from 2014-07-25 to 2020-01-20 (66 months). About 426 TB, mostly epoch data. [DR4 docs](https://gea.esac.esa.int/archive/documentation/GDR4/)
- Epoch photometry, astrometry, RVS RVs, XP and RVS epoch spectra, and epoch images are available for all sources through DataLink. Anonymous users get 50 sources per DataLink call; registered users get 5000. [DataLink tutorial](https://www.cosmos.esa.int/web/gaia-users/archive/datalink-products)
- There are 120+ TAP tables. I saved the list at `scratch/tap_dr4_tables.csv` (queried live 2026-12-06). Columns of key tables are in `scratch/tap_cols.csv`.
- Variability: 281M variable sources (GVD), 27M classified into 36 types, 48 class scores in `vari_classifier_result`. There are dedicated tables for AGN, Cepheids, compact companions (ellipsoidal), EBs, flares, LPVs, microlensing, planetary transits, PMS oscillators, RR Lyrae, short-timescale, rotation, YSOs, and `spurious_signal`. [Variability chapter](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/)
- `vari_unsupervised`: an 18-d VaDE latent space plus a 2-d projection for 101.8M variables (Huijse et al. 2026, [arXiv:2612.03624](https://arxiv.org/abs/2612.03624)). **The paper states that novelty detection in sparse regions of the latent space is left to the community.** They did no outlier search themselves.
- `oa_neuron_information`: a SOM over 139M XP "classification outliers" (Apsis OA). It is published as neurons and prototypes, not as a per-source ranked anomaly list.
- `science_alerts`: all Gaia alerts inside the DR4 window.
- Already done by DPAC in DR4 (so not novel for us): dormant BHs in binaries (`bh_two_body_orbit`), microlensing with lens masses, exoplanet candidates (astrometry and transits), EBs, LPVs, RR Lyrae, Cepheids, symbiotics, YSO variability, the bottom of the main sequence, diffuse light around 7M bright stars, lensed quasars, star clusters. About 60 papers were posted to arXiv on 2026-12-01..03 (list in `scratch/arxiv_topics.txt`). Community papers are already appearing: LB-1 revisited, a stellar stream "Beas", microlensing BHs, AS 386.

## 2. Traps (verified, from the [known issues page](https://www.cosmos.esa.int/web/gaia/dr4-known-issues))

- **Scanning-law and scan-angle signals.** 16% of variables (30% of those with FAP<1%) have periods on scan-law frequencies, so a low FAP gives no protection against them. Huijse et al. calibrated a filter on `spurious_signal`. For G<15, flag a source if `sig24>7.984`, or if `5.469<sig24<=7.984 and sig35>3.715`. For G>=15, flag if `sig24>7.206`. The filter flags 18% (bright) and 45% (faint) of sources. Null significance counts as 1.
- Epoch photometry errors need renormalising (coefficients on the auxiliary data page).
- 118,920 duplicate pairs within 120 mas are in `gaia_source`. 3M NSS sources have null parallax and proper motion in `gaia_source` (recover them from the nss tables).
- The `stetson_mag_X_Y` statistics in `vari_summary` are buggy. Several columns in the vari_* tables are null or zero.
- The `has_epoch_rv` flag is wrong. Real epoch RVs exist only for GRVS<14.

## 3. Discovery case studies (from the repo list)

- Gaia17bpp was found serendipitously from a Gaia alert: a ~4.5 mag, 6.5-year dimming of a giant, thought to be eclipsed by a disk around a companion. It was confirmed with archival multi-survey light curves. [arXiv:2306.12409](https://arxiv.org/abs/2306.12409)
- The pattern in these cases: an automated survey flags something, a human looks at it, and archival data from independent surveys confirm it is astrophysical.

## 4. Statistics (Koen 2026, [ApJS](https://iopscience.iop.org/article/10.3847/1538-4365/ae25eb))

The paper covers multiple testing across many datasets (use FDR instead of tiny alpha), tiny effects becoming "significant" at large N, the winner's curse (top-ranked effects are inflated), post-selection inference, Stein's paradox, LRS/AIC/BIC regularity failures, and the misuse of reduced chi-squared.

Our response: log every trial, rank candidates instead of claiming p-values, validate with held-out labels and independent surveys, and treat anything at the top of a ranked list as suspect until it is checked against an independent source.

## 5. Direction chosen

The best option combines novelty, feasibility and a fast path to verification: **novelty detection in the DR4 `vari_unsupervised` latent space**, filtered for scan-angle artefacts, followed by catalogue novelty checks (SIMBAD, VSX) and an epoch light-curve review.

- Novel: DPAC explicitly did not do it, and it is 3 days old.
- Cheap: the 18 floats per source can be fetched with TAP, and the computation runs on a laptop.
- Testable: rare labelled classes should score as outliers more often than common classes.
- Verifiable: Gaia epoch photometry, SIMBAD and VSX checks, then ZTF/ASAS-SN.

Long-dimming events (Gaia17bpp-like) are a second track. They can be selected server-side from `vari_summary` (skewness, range, outlier statistics) and need no download of light curves.
