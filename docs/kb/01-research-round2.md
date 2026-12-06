# Research round 2 (2026-12-06): what changes our next steps

Sources come from the titles listed in `Machine Learning resources.txt` and `Astronomy Theory.txt`, plus papers found by following those up. I read only abstracts and key sections, and everything below is checked against the linked pages.

## A. Who has already searched for dimming events (novelty map)

| Work | Data | Population | Result | What it leaves open |
|---|---|---|---|---|
| Tzanidakis et al. 2025, [arXiv:2508.03964](https://arxiv.org/abs/2508.03964) | Gaia eDR3 + **ZTF** | 63M FGK **main-sequence** stars | 81 new dippers (single and multiple events, days to years) | **Giants** (excluded); **dec < -30** (outside ZTF); **2014-2018** (before ZTF) |
| Hu et al. 2026, [arXiv:2601.16828](https://arxiv.org/abs/2601.16828) | ZTF | periodic deep dimmers | 6 circumbinary-disk occultation candidates (about doubling the known sample) | southern sky; single non-periodic events |
| Gaia17bpp, [arXiv:2306.12409](https://arxiv.org/abs/2306.12409) | Gaia alert + archival | 1 giant | 4.5 mag, 6.5 yr dimming; disk around a companion | found by chance, not by a systematic search |
| VVV-WIT-08, [arXiv:2106.05300](https://arxiv.org/abs/2106.05300) | VVV (near-IR) + OGLE | bulge giant | 97% drop for a few hundred days; "blinking giant" class proposed | the class needs more members |
| ASASSN-21co, [arXiv:2107.00662](https://arxiv.org/abs/2107.00662) | ASAS + ASAS-SN | 1 EB | 11.9 yr period, 0.6 mag eclipse | |
| Gaia21bcv, [arXiv:2312.16367](https://arxiv.org/abs/2312.16367) | Gaia + ZTF + NEOWISE | 1 K star | ~800-day episode of dips up to 3 mag, compared with eps Aur | |
| Gaia-GIC-1, [arXiv:2603.10952](https://arxiv.org/abs/2603.10952) | Gaia alert + WISE + SPHEREx | 1 F star | dips plus IR brightening: planetesimal-collision debris | |
| ASASSN-21qj, [arXiv:2309.16969](https://arxiv.org/abs/2309.16969) | ASAS-SN + NEOWISE | Sun-like | IR brightening about 2.5 yr *before* the optical dimming: collision afterglow (Nature 2023) | |
| DPAC YSO paper, [arXiv:2612.03491](https://arxiv.org/abs/2612.03491) | Gaia DR4 | 218k classified YSOs only | morphology classes | non-YSO dimmers are not characterised |

**Conclusion (novelty, Principle 1).** For one-off dimming events, the least explored space is **Gaia DR4 epoch photometry of (a) giants, (b) the southern sky below dec -30, and (c) 2014-2018, which predates ZTF.** Only Gaia covers the whole sky over those years at this depth. Our first dimming run already lands mostly in the south.

## B. How the discoveries were confirmed (verification pathway, Principle 5)

- Every confirmed case used **independent survey light curves** (ASAS-SN, ZTF, OGLE, VVV) and usually **WISE/NEOWISE infrared**. IR excess or IR brightening separates dust and debris from intrinsic stellar variability, and it is cheap to query through IRSA.
- **Colour during the dip** is the key physical diagnostic. Grey (achromatic) dimming means large grains or an opaque disk, as in Gaia17bpp and eps Aur. Reddening means small dust (ISM-like A_BP/A_RP ~ 1.7). Gaia gives this almost for free: `range_mag_bp / range_mag_rp` in `vari_summary`, and BP/RP epoch light curves.
- **Independent light-curve sources we can reach from here:** ASAS-SN Sky Patrol v2 (all-sky including the south, g<~18.5, 2013 onwards; `pyasassn`), ZTF (dec>-30, 2018 onwards; the IRSA API is slow), and IRSA TAP for AllWISE and NEOWISE (works). The Gaia DataLink is unreliable this week.
- **R CrB contaminants** can be picked out by WISE colours (warm circumstellar dust shell; Tisserand et al. 2012 [arXiv:1110.6579](https://arxiv.org/abs/1110.6579), 2018 [arXiv:1809.01474](https://arxiv.org/abs/1809.01474)). DR4 also provides `prob_rcb`.
- **Known look-alikes to exclude:** R CrB stars (carbon dust, fast decline and slow recovery, H-poor), YSO dippers (star-forming regions, IR excess), microlensing (brightening, not dimming), AGN (stochastic), Miras and long secondary periods (periodic), eclipsing binaries with periods shorter than the baseline.

## C. Anomaly-detection methods: what actually produced results (Principle 6)

- **Systematic Serendipity** (Giles & Walkowicz 2019, [arXiv:1812.07156](https://arxiv.org/abs/1812.07156)): density clustering on Kepler; Boyajian's star used as ground truth; flagged under 4% of data. *Lesson:* use a known anomaly as a recovery test. We do this with Gaia17bpp in the novelty test, and should do the same with an injection test for the dimming search.
- **Martínez-Galarza et al. 2021** ([arXiv:2009.06760](https://arxiv.org/abs/2009.06760)): an Unsupervised Random Forest plus a manifold, where **several models combined** work best and analogues are found by clustering the anomalies. *Lesson:* rank by agreement between kNN and Isolation Forest, and cluster the top anomalies into families.
- **Crake & Martínez-Galarza 2023** ([arXiv:2301.10264](https://arxiv.org/abs/2301.10264)): the anomalies found depend on the parent population (Kepler and TESS gave different ones); many anomalies are known classes in extreme configurations. *Lesson:* score within physically similar groups (for example per CMD region or magnitude bin), not only globally. This matches what we saw: 14 of the top 15 global outliers are known rare classes.
- **Astronomaly** (Lochner & Bassett 2021, [arXiv:2010.11202](https://arxiv.org/abs/2010.11202)): active learning with human feedback roughly doubles the interesting anomalies found in the first 100 inspected. *Lesson:* add a feedback loop that down-weights the regions of known "boring" types (LPV, ECL) once they have been labelled.

## D. Statistics (Principle 8; Koen 2026; López de Prado and Bailey)

- **Multiple testing.** With about 10^8 sources, p-values per source are meaningless without correction. Use Benjamini-Hochberg FDR where p-values exist. Otherwise *rank*, and validate the ranking on labelled or injected data, as our AUC test does.
- **False Strategy Theorem / Deflated Sharpe.** The expected maximum of N null trials grows as about sqrt(2 ln N). The more configurations we try, the higher the bar. That is why we keep `docs/trial_log.md` and pre-register the test before each run.
- **Winner's curse.** The top-ranked candidates are, on average, the ones where noise added most. They need re-measurement from independent data (ZTF, ASAS-SN, WISE) before any claim.
- **Large-N triviality** (Koen sec. 3): tiny effects become "significant". Require physical effect sizes (for example a depth of 0.5 mag or more, a duration of 30 days or more), not just significance.
- **Holdout** (Being Honest in Backtest Reporting): tune cuts on one set of sky pixels (seed 1) and confirm on a disjoint set (seed 2) before claiming that the method works.
