# Retrospective against the 11 principles (2026-12-07, end of day 2)

Sources for every number: `docs/trial_log.md` (#1-#43), `docs/candidates.md`, `docs/vetting_log.md`.

## Where we are
- 43 logged trials; 860 alerts in the evidence pool; tiers A 6, B 25, C 143. Tier A = not in SIMBAD/ADS, no bright neighbour, >= 2 other instruments confirm.
- Best leads: Gaia20dhm (G dwarf, 4-yr chromatic-then-grey event, 4 instruments), Gaia20emj (M dwarf, 3 instruments), Gaia23btd (luminous reddened star, 3-yr eclipse-like event, 3 instruments), Gaia19dpn (K/M dwarf, 4 instruments), Gaia19bis, Gaia20bwc.
- **Every candidate so far is a fading star.** The mission is wider: "anomalies, patterns, relationships and phenomena" in Gaia DR4.

## What worked (keep doing)
| Practice | Evidence |
|---|---|
| Choosing the population by where humans already looked (alerts) | Alert census: 3 leads from 11 shortlisted vs ~1/120 for the all-sky summary-statistic search (#23-#26). Red-dwarf all-sky v5 channel: 3 tier B from 372 (0.008) vs 0.03 for alerts (#37 R1). |
| Pre-registration, null windows, fixed thresholds | Caught SkyMapper's 12% false-confirmation rate (#27-#33) and kept every survey's null rate <= 0.05 (#34, #39, #40). |
| Positive controls in every test | Found the "Gaia" regex bug (#23c), the bulk-route validation (#42), the ADS table check (Gaia21bcv found). |
| Root-causing service failures instead of waiting | SIMBAD mirror, ARI failover, ASAS-SN V3, **bulk CDN for DR4 epoch photometry** (#42). The red-dwarf channel was unblocked within the day. |
| Batch automation (Principle 10) | `evidence.py` checks 860 stars against 7 services in ~30 s from cache; per-lead manual vetting is gone. |
| Copying published methods | Cody+2014 asymmetry (#36), Baron & Poznanski 2017 RF weirdness (#41, controls at the 95th percentile), Stern+2012 W1-W2 AGN cut (#38). |
| Killing our own claims with better data | Gaia20dhm "grey" was wrong (DR4 BP/RP slope 0.77); its W3 "excess" was background (image check). Both were corrected the same day. |

## What went wrong (stop doing)
| Problem | Cost | Fix / rule from now on |
|---|---|---|
| **Single-phenomenon tunnel vision** (Principles 2, 9) | Two days, all on fading stars, while DR4 products that "DPAC left to the community" (kb/03 §3) went untouched. | Run at least 3 independent anomaly channels in parallel (below). |
| Labels claimed before the decisive data (Principle 5) | "Grey" for Gaia20dhm stood for half a day. | A physical label (grey, dusty, eclipse) needs the colour test to be logged first. |
| Tests whose verdicts depend on window edges | Gaia23btd WEAK because the event outlasted Gaia (#43); Gaia19dpn NO_COVERAGE (#34). | Windows must handle open-ended and shallow-onset events (#35 v2, #43). |
| Launching jobs in the same step as editing the code they run | 3 stale runs, ~30 min lost. | Edit, then launch, in separate steps (kb/10). |
| Waiting on one slow service | Hours on DataLink, ATLAS, gsaweb. | Look for a second copy of the data first (kb/10). |
| Low purity of summary-statistic rules | 315/372 red-dwarf v5 hits show no real fade (#37 R1). | Summary statistics only pre-select; the light curve decides (progressive filtering, Principle 3). |
| Unsupervised anomaly ranking misses slow events | Gaia20dhm at the 67th weirdness percentile (#41). | Use RF weirdness as one channel among several, not as the gate. |

## Principle by principle
| # | Principle | Grade | Main gap | Action |
|---|---|---|---|---|
| 1 | Unexplored first | B | Fading-alert census is new, but DR4's least-studied products are unused. | Open VIM, RV-variability and UCD-flare channels (kb/03 §3.1, §3.3, Track D). |
| 2 | Maximise discovery probability | C | One phenomenon only. | Spread effort over 3+ channels; rank them by yield per hour, measured. |
| 3 | Work within resources | A | Bulk CDN with range reads: 15 MB per star instead of 220 MB. | Keep. |
| 4 | Learn from others | B | Good for dimming (kb/06-09, ADS checks); thin for the new channels. | Read the DPAC paper for each new product before querying (kb/03 has the quotes). |
| 5 | Rigor | A- | One premature label (grey). | Colour test before labels. |
| 6 | AI/ML central | C | RF weirdness only on alert light curves; ML not yet used to *find* new objects. | Use RF weirdness across a whole DR4 table (RV statistics). |
| 7 | Question assumptions | B | #36 (alerts called "rise" can be fades), #43. | Look at sources DR4 classifiers disagree on. |
| 8 | Biases, look-elsewhere | B | Null windows per survey; no FDR on the summary-statistic channel. | Report expected false counts per channel. |
| 9 | Curiosity | D | Non-dimming anomalies never looked at. | New channels below. |
| 10 | Eliminate repetition | A | evidence/survey_batch/chain/bg. | Keep. |
| 11 | Timeframe | B | Day 2 of ~14. A shortlist of 6 strong leads exists. | Write up the dimming leads in parallel with new channels. |

## New channels (ranked by kb/03 §3: low attention × real-object chance × feasibility)
1. **Variability-induced movers** (`nss_vim_fl`, ~4.1k rows): which star of an unresolved pair varies. Only the DPAC pipeline paper uses them. TAP on ARI. *Hours.*
2. **Unexplained RV variability** (`vari_rad_vel_statistics`, 8.6M RV-variable stars, only 1.4M in NSS tables; one descriptive paper). Large-amplitude, photometrically quiet, no NSS solution: hidden companions, or stars whose RVs nobody can explain. TAP on ARI; RF weirdness on the 47 statistics. *Hours to a day.*
3. **UCD flares in two channels** (Track D4, pre-registered as #21, frozen only for lack of DataLink): now possible through the bulk route. *Hours.*
4. The dimming leads continue in the background (ATLAS, ZTF, write-up).
