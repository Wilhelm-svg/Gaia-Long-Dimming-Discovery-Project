# Competition update for the dimming/alert track (2026-12-06)

This note updates `03-dr4-landscape.md` for our long-dimming and fading-alert work. It answers four questions: new DR4 papers since 2026-12-03, population studies of fading Gaia alerts, a novelty check on six target alerts, and systematic dimming searches in Gaia photometry.

## Method and limits

- **arXiv API.** I ran 13 phrase and abstract searches (`all:"Gaia DR4"`, `all:"Gaia Data Release 4"`, `all:"fourth Gaia data release"`, `abs:"DR4" AND abs:Gaia`, `abs:Gaia AND abs:"epoch photometry"`, `abs:Gaia AND abs:"science alerts"`, `abs:Gaia AND abs:dimming`, `fading`, `dipper`, `abs:"Gaia alerts"` and others), sorted by submission date, 100 results each. I then ran about 40 literature queries for questions 2 and 4. The scripts are `scratch/dr4_update_fetch.py`, `scratch/arxiv_batch.py` and the query lists `scratch/q_lit*.txt`. The outputs are in `scratch/q_lit_out.txt`, `q_lit2_out.txt`, `q_lit3_out.txt` and `q_lit4_out.txt`.
- **Listing scan.** I downloaded the full astro-ph past-week listing ([arxiv.org/list/astro-ph/pastweek](https://arxiv.org/list/astro-ph/pastweek?skip=0&show=2000)), which held 872 IDs over Mon 30 Nov to Fri 4 Dec 2026. I fetched every abstract and flagged papers that mention Gaia (`scratch/dr4_pastweek_scan.py`, output in `scratch/dr4_pastweek_gaia.json` and `scratch/dr4_pastweek_log.txt`).
- **Full-text grep.** I downloaded the arXiv HTML of 28 alert, dipper and R CrB papers (`scratch/fulltext_update/`). I searched them, plus our 69 DR4 full texts in `scratch/dr4_fulltext/`, for the six alert names, their TNS names and their source IDs (`scratch/grep_fulltext.py`, output in `scratch/grep_fulltext_out.txt`).
- **Catalogues.** I took the Gaia Science Alerts (GSA) index from [alerts.csv](https://gsaweb.ast.cam.ac.uk/alerts/alerts.csv) (27,076 alerts; `scratch/gsa_six.py`). I read the public TNS object pages, and ran 3-arcsec cone searches of 16 VizieR catalogues on the CfA mirror (`scratch/vizier_six.py`, output in `scratch/vizier_six_out.txt`).
- **What failed.**
  - SIMBAD returned HTTP 404 at Strasbourg and timed out at the CfA mirror. I therefore make no SIMBAD statement.
  - The VizieR all-catalogue cone search timed out, so only the 16 named catalogues were checked.
  - I had no ADS API token, so I did no ADS full-text search.
  - Google Scholar was not reachable.
  - Web search (the built-in engine) found nothing for the exact alert names or source IDs.
- **Record count.** The brief says `scratch/dr4_arxiv.json` has 264 records. It actually has **289**.

---

## 1. New DR4 papers since 2026-12-03

**There are none on arXiv.**

- The most recent arXiv announcement is the Friday 4 December 2026 listing ([astro-ph.SR/new](https://arxiv.org/list/astro-ph.SR/new)). It contains submissions up to Thursday 3 December. arXiv has made no announcement since. The next listing should appear on Sunday evening US Eastern time ([arXiv schedule](https://info.arxiv.org/help/availability.html), [UNVERIFIED]: I did not fetch that page today).
- In the arXiv API, the newest hit for every DR4 phrase search was published on 2026-12-03, and every one of those hits is already in `scratch/dr4_arxiv.json` (`scratch/dr4_update_log.txt`).
- The past-week listing holds 135 papers that mention Gaia. Of these, 77 use DR4 wording, and **all 77 are already in our file**.
- The 27 Gaia papers that are not in our file make no DR4 claim in their abstracts. They are DR3-based or only cite Gaia, for example [2611.41608](https://arxiv.org/abs/2611.41608) (eclipses switched off in a triple) and [2611.40093](https://arxiv.org/abs/2611.40093) (beta Cep catalogue). None is about dimming, alerts or aperiodic variability.

The ~21 Special Issue papers that the DR4 overview cites but that are not on arXiv (kb/03 §1.3) are still not on arXiv.

### Which existing DR4 papers touch our topics

There are no new papers to classify, so this table covers papers already in our file. It is built from keyword counts in our 69 DR4 full texts (`scratch/topic_matrix.py`, output in `scratch/topic_matrix_out.txt`) and from the context I read.

| Topic | DR4 paper(s) | What they did |
|---|---|---|
| YSO dippers, long-trend variability | [2612.03491](https://arxiv.org/abs/2612.03491) (Audard+) | Classify `vari_yso` light curves with the periodicity (Q) and asymmetry (M) indices into morphology classes that include **aperiodic dipper (APD)**, quasi-periodic dipper (QPD), burster and **long-trend (L)**. They report dipper amplitudes from about 0.3 to 4 mag. |
| R CrB | [2612.02893](https://arxiv.org/abs/2612.02893) (Chornay+); [2612.05842](https://arxiv.org/abs/2612.05842) (Gavras+) | The supervised classifier has an **RCB class**. A table in the GVD paper lists 478 sources whose best class is RCB. |
| Symbiotic stars | [2612.03528](https://arxiv.org/abs/2612.03528) (Merc+) | 468 candidates. Scientific exploitation is left to the community (kb/03). |
| Dimming / transits | [2612.03385](https://arxiv.org/abs/2612.03385) (Binnenfeld+) | Suggest statistics for recurring dimming without brightening as community work (§6.4, kb/03). |
| `vari_unsupervised` outliers | [2612.03624](https://arxiv.org/abs/2612.03624) (Huijse+) | Leave the outlier search to the community. |
| `vari_summary` statistics | 2612.05842, [2612.06074](https://arxiv.org/abs/2612.06074) (LPVs) | Use the statistics as pipeline inputs only. |
| Gaia Science Alerts | [2611.24561](https://arxiv.org/abs/2611.24561) (Wicker+), [2612.04044](https://arxiv.org/abs/2612.04044) | Microlensing alerts only. |
| VY Scl / nova-like low states, disk occultations, epoch-photometry anomaly searches | none found | No DR4 paper on arXiv covers these. |

---

## 2. Population studies of fading Gaia alerts

**Result:** my arXiv abstract searches found no classification or follow-up study of the **fading** GSA population as such. The searches covered "Gaia alert(s)/alerted" combined with fading, dimming, dip, YSO, classification and machine learning, plus author searches for Hodgkin, Marton, Kun, Hillenbrand, Contreras Peña and Tisserand. Lists are in `scratch/q_lit*.txt`. The closest work classifies **all** alerts, or one class across all alerts:

| Paper | Coverage | Sample | Left open |
|---|---|---|---|
| Hodgkin+ 2021, [arXiv:2106.01394](https://arxiv.org/abs/2106.01394) (A&A 652, A76) | GSA system paper: detectors, purity, completeness. Notes that GSA alerts on sources that fade, and that this has found YSOs and VY Scl-type "dipping" sources. | Alerts to end 2019. About 25% of them were classified, mostly as SNe. | No analysis of the fading population. |
| Marton+ 2019, [arXiv:1905.03063](https://arxiv.org/abs/1905.03063) (MNRAS 487, 2522) | All-sky machine-learning YSO probabilities (Gaia DR2 × AllWISE), cross-matched with published alerts. | More than 7,500 alerts at the time, of which only about 120 had been flagged as YSOs by the alerts team. The catalogue attributes about 30% more alerts to YSO activity. | Assigns YSO probabilities only: no light-curve or event-level analysis and no follow-up. None of our six alerts appears in the paper's text (grep). |
| Mistry+ 2022, [arXiv:2210.01431](https://arxiv.org/abs/2210.01431) (MNRAS) | Random-forest classifier for CVs among GSA alerts, trained on CV, SN, AGN and YSO. | 13,280 unclassified alerts, of which about 2,833 are predicted to be CVs. Pilot spectroscopy with Liverpool Telescope SPRAT. | Spectroscopic validation was only a pilot. Minority classes such as microlensing and TDEs are missing from the training set, and there is no fading-specific class. |
| Huo+ 2020, [arXiv:2005.09911](https://arxiv.org/abs/2005.09911) (Ap&SS) | Archival LAMOST and SDSS spectra of alerts up to 2018-11-01. | 26 alerts with spectra labelled as stars (most are CVs), 206 with galaxy spectra and 30 with QSO spectra. | Only covers sources that happen to have archival spectra. |
| Dennefeld+ 2026, [arXiv:2601.14932](https://arxiv.org/abs/2601.14932) | Spectroscopic follow-up of AGN and QSO alerts. | Of more than 22,000 alerts to end 2022, about 13% are AGN/QSO. 64 new AGN were confirmed and 56 secure changing-look quasars found. | Extragalactic only. |
| Giannini+ 2026, [arXiv:2601.10404](https://arxiv.org/abs/2601.10404) (ApJ) | LBT spectra of YSO alerts. | 16 sources alerted 2021-2024. All are accreting YSOs, and only two vary mainly because of extinction. | Alerts before 2021 are not covered, and our six do not appear (grep). |

**Single-object papers on fading or dipping alerts.** These are the existing "prior art" for event-level work:
- **YSOs:** Gaia21elv, an FUor that faded ([2307.01629](https://arxiv.org/abs/2307.01629)); V555 Ori, a dipper ([2103.10313](https://arxiv.org/abs/2103.10313)).
- **Occultations and dust:** Gaia21bcv, an episode of occultations ([2312.16367](https://arxiv.org/abs/2312.16367)); Gaia17bpp, a 4.5 mag dimming lasting more than 6.5 years ([2306.12409](https://arxiv.org/abs/2306.12409)); Gaia20ehk/Gaia-GIC-1, a dipper interpreted as debris from a planetesimal collision ([2603.10952](https://arxiv.org/abs/2603.10952)).
- **Symbiotics:** Gaia22eor, a symbiotic star in eclipse ([2212.03919](https://arxiv.org/abs/2212.03919)); Gaia18aen, the first symbiotic star discovered by Gaia ([2009.14709](https://arxiv.org/abs/2009.14709)).
- **CVs:** Gaia19bxc, a polar with high and low states ([2204.04603](https://arxiv.org/abs/2204.04603)).

The Gaia17bpp and Gaia20ehk papers both come from Tzanidakis and Davenport (UW), who also ran a systematic dipper search (section 4). They are the most direct competitors for "unexplained long dimming in Gaia alerts".

**R CrB.** Tisserand's recent Gaia papers use Gaia DR3/eDR3 to study the properties of HdC and RCB stars, not alerts: [2309.10148](https://arxiv.org/abs/2309.10148), [2309.10139](https://arxiv.org/abs/2309.10139), [2112.07693](https://arxiv.org/abs/2112.07693) and [2610.37404](https://arxiv.org/abs/2610.37404). Crawford+ 2024 ([2412.16393](https://arxiv.org/abs/2412.16393)) studies the declines of 162 known RCB stars using survey light curves. I found no RCB study built on the alert stream.

**CV low states.** Beyond Mistry+ 2022, I found only single objects and a dwarf-nova period paper ([2411.09566](https://arxiv.org/abs/2411.09566)). I found no population study of VY Scl low states among alerts.

**Our count from the GSA index** ([alerts.csv](https://gsaweb.ast.cam.ac.uk/alerts/alerts.csv)):
- 669 of 27,076 alerts have "fade", "fading", "dimm" or "dip" in the published comment.
- Of those, 517 are class `unknown`, 73 YSO, 27 QSO, 16 CV, 16 AGN, 7 RCrB and 1 symbiotic star.
- The keyword match is crude: some comments describe SN or AGN declines.

---

## 3. Novelty check on the six target alerts

**Searches run for every alert:**
- the GSA index;
- the TNS object page;
- VSX (via VizieR B/vsx);
- 15 further VizieR catalogues, 3 arcsec cones;
- exact-string grep of 28 alert, dipper and R CrB full texts and 69 DR4 full texts, for alert name, TNS name and source ID;
- built-in web search for names and IDs.

**Searches not run:** SIMBAD, ADS full text and Google Scholar (see Method).

**Results that apply to all six:**
- Every alert has GSA class `unknown`.
- The TNS page shows only the GaiaAlerts discovery report and **"Classification Reports: No Data"**.
- Grep found no mention in any of the 97 full texts.
- Web search returned no hits.

Only the per-alert differences are listed below.

| Alert / DR4 id | GSA comment and TNS name | VSX type | Other catalogue matches (3") |
|---|---|---|---|
| **Gaia17akq** / 5959498364248569088 | "nearly 2 mag smooth 200 d long drop", [AT2017ayg](https://www.wis-tns.org/object/2017ayg) | [VAR](https://vsx.aavso.org/index.php?view=detail.top&oid=477382) (G 17.9-19.5). The only reference is Gaia alerts. | Not found in the 15 other catalogues, including Gaia DR3 vari_summary and vari_classifier_result, SPICY, Marton+19 YSOs, Ritter-Kolb CVs, Tisserand+20 RCBs, Akras+19 symbiotics and the ZTF periodic variables. |
| **Gaia19apf** / 6129723521808742656 | "blue source fades by 1.7 mag over 7 months", [AT2019ayf](https://www.wis-tns.org/object/2019ayf) | [VAR](https://vsx.aavso.org/index.php?view=detail.top&oid=686546) | **Gaia DR3 `vari_classifier_result`: best class "S" (short timescale), score 0.498** ([VizieR I/358/vclassre](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/358/vclassre&-c=181.04791%20-49.82992&-c.rs=3&-out.all)). It also has a DR3 vari_summary row. The DR3 source_id matches the DR4 id. The meaning of the "S" label is taken from [2612.02893](https://arxiv.org/abs/2612.02893). |
| **Gaia19dss** / 4268452092069152000 | "long-term decline of ~1.6 mags", [AT2019ory](https://www.wis-tns.org/object/2019ory) | [NL/VY:](https://vsx.aavso.org/index.php?view=detail.top&oid=844620) (tentative) | **Chen+ 2020 ZTF "suspected variables" table: ZTFJ190408.32+020833.0, with g-band period 0.4989 d and r-band period 1.0022 d** ([VizieR J/ApJS/249/18](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/249/18&-c=286.03471%202.14247&-c.rs=3&-out.all)). The suspected-variables table carries no type. I did not check whether these periods are sampling aliases. |
| **Gaia19cvt** / 5858401671681943552 | "bright Galactic plane star fades by 4 mag over 2 years", [AT2019krh](https://www.wis-tns.org/object/2019krh) | [NL/VY:](https://vsx.aavso.org/index.php?view=detail.top&oid=838167) (tentative). VSX notes a crowded field (per `docs/manual_alert_vetting.md`). | Not found in the 15 other catalogues. |
| **Gaia18dhi** / 5862467184652460032 | "slow 4months >1mag decline in a red star", [AT2018hyd](https://www.wis-tns.org/object/2018hyd) | [YSO:](https://vsx.aavso.org/index.php?view=detail.top&oid=625195) (tentative) | **SPICY (Kuhn+ 2021, J/ApJS/254/33) source 16908: Spitzer Class II YSO candidate.** The match is by Gaia DR3 id, which equals the DR4 id. This is an independent infrared YSO classification of the counterpart, not a study of the fade. |
| **Gaia19axx** / 4118887075850945280 | "blue Galactic plane object fades by 1 mag over a year", [AT2019bry](https://www.wis-tns.org/object/2019bry) | [VAR](https://vsx.aavso.org/index.php?view=detail.top&oid=686765). VSX notes a crowded field (per `docs/manual_alert_vetting.md`). | Not found in the 15 other catalogues. |

**Coverage caveats:**
- No ATel was found by web search. I did not search the ATel site directly.
- Marton+ 2019 (J/MNRAS/487/2522) returned no row for any of the six. [UNVERIFIED] I did not confirm whether that VizieR table holds all 103M classified sources or only the YSO candidates.
- These findings add to `docs/manual_alert_vetting.md`: the SPICY and ZTF matches, the DR3 class and the confirmed absence of TNS classifications are new. The verdicts in that file still stand.

---

## 4. Systematic dimming or fading searches in Gaia photometry

I found no arXiv paper that searches Gaia DR3 or DR4 epoch photometry for long dimming events across all stellar types. The searches covered "Gaia DR3" or "Gaia" combined with dimming, dippers, fading, "long-duration dimming", anomaly, "systematic search", Boyajian and disk eclipse. The nearest work is either restricted to YSOs, or uses Gaia only to select targets:

| Work | Data | Method | Finding |
|---|---|---|---|
| Contreras Peña+ 2019, [1904.04068](https://arxiv.org/abs/1904.04068) | SuperCOSMOS plates vs Gaia DR2, about 15,000 Class II YSOs | Compare two epochs over a 55-year baseline | 139 YSOs with ΔR ≥ 1 mag, most showing irregular variability or long fading events. 6 long outbursts, giving an outburst recurrence time of about 112 kyr. |
| Mowlavi+ 2021, [2009.07746](https://arxiv.org/abs/2009.07746) | Gaia DR2 mean photometry | Amplitude proxies from magnitude uncertainties | 23.3M large-amplitude variable candidates (more than about 0.2 mag in G). The census does not separate dimming from other variability. |
| Marton+ 2023, [2206.05796](https://arxiv.org/abs/2206.05796) | Gaia DR3 `vari_yso` | Validation by cross-match | 79,375 YSO candidates. Purity and completeness only. |
| Roquette+ 2025, [2503.23530](https://arxiv.org/abs/2503.23530) (A&A 705, A172) | Gaia DR3 YSO light curves | Q and M indices adapted to sparse Gaia sampling | About 23,000 YSOs placed in eight morphology classes (dippers among them). The long baseline shows more variability mechanisms than short-cadence studies. |
| Audard+ 2026, [2612.03491](https://arxiv.org/abs/2612.03491) | DR4 `vari_yso` | Q and M indices plus colour-magnitude slopes | APD, QPD and L classes are published in DR4. |
| Ranaivomanana+ 2025, [2510.23776](https://arxiv.org/abs/2510.23776) (A&A 704, A70) | DR3 epoch photometry, 13,405 sources in the main-sequence/white-dwarf valley | Clustering with t-SNE | Recovers hot subdwarfs, CVs and EBs. Not aimed at dimming. |
| Tzanidakis+ 2025, [2508.03964](https://arxiv.org/abs/2508.03964) (ApJ) | Gaia eDR3 used to select 63M FGK main-sequence stars; **ZTF light curves** | Light-curve dip-scoring algorithm | 81 new main-sequence dipper candidates, with dimmings lasting days to years. The photometry is ZTF only, but this is the closest competitor in method. |

**Other DR4 hooks already noted in kb/03:**
- The transit paper proposes per-CCD and asymmetric-dimming statistics as community work (2612.03385 §6.4).
- The latent-space outlier search is left to the community (2612.03624).

---

## Implications for our dimming/alert work

- No new DR4 competitor appeared after 3 December. arXiv's next announcement (expected Sunday evening ET) is the first real test, so re-run `scratch/dr4_pastweek_scan.py` on Monday and before any novelty claim.
- A population study of fading GSA alerts remains open. Marton+19 and Mistry+22 assigned class probabilities but did no event-level analysis, and no group has used DR4 epoch data on the 517 `unknown` alerts whose comments mention fading.
- Treat Tzanidakis and Davenport (UW) as the main competitor: they published Gaia17bpp and Gaia20ehk, both from alerts, plus a systematic dipper search. Our advantage must come from DR4 epoch photometry, XP spectra and astrometry, which their ZTF-based pipeline does not use.
- For YSO dimmers, the DR4 `vari_yso` APD/L classes and Roquette+25 already cover the YSO population. Prioritise faders that are not YSOs: Gaia17akq, Gaia19apf and Gaia19axx, which have no physical class anywhere I searched. Gaia18dhi is now a catalogued Class II YSO in SPICY.
- Before treating Gaia19dss as a new nova-like or low-state object, check the ZTF periods of 0.499 d and 1.002 d listed for it. Check also the DR4 RCB class (478 best-class sources) for any of our faders, to rule out R CrB declines.
