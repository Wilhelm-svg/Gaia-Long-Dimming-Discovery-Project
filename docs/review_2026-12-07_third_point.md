# One-third review (2026-12-07): what the evidence says, principle by principle, and what we build next

Inputs: a full re-read of `Gaia Discovery Project.txt`; the steering files; `docs/trial_log.md` (#1-#33);
`docs/vetting_log.md`; `docs/census_results_2026-12-06.md`; kb/00-09.

## What we have learned (measured, not assumed)

| Lesson | Evidence |
|---|---|
| Human-vetted alerts give far more leads per hour than an all-sky statistical search | Alerts: 3 open leads from 11 shortlisted (27%). All-sky v5: 1 low-value object from ~120 vetted (~1%). |
| The open gap is real: south of dec -30, before 2020, and M dwarfs | All open leads sit there. Gaia19dpn and Gaia20emj are M dwarfs, outside Tzanidakis+2025 (FGK only, Teff 4000-7220 K). |
| The pattern recurs: isolated field red dwarfs with grey, year-long single dimmings | Gaia19dpn (4 instruments) and Gaia20emj (3 instruments): both grey from optical to 3.4 µm, both missing from SIMBAD and ADS. Two examples are a pattern worth a systematic search (Principle 9). |
| Most failures were our own silent errors, caught by tests on known objects | Float-corrupted ids, the class veto, the "Gaia" regex, the "year" ADQL word, the import-time argv parse, ATLAS reference flux. |
| Verification is the bottleneck, not detection | 30-60 min per lead by hand; ~250 alerts with no SIMBAD entry are still unchecked. |
| Our detection filters removed real objects | The fade-word filter missed Gaia17bpp (alerted as a *rise*); the all-sky skew cut misses slow fades. Principle 7 says check what filters remove. |
| Archives are unreliable; mirrors and caches are the fix | CDS offline (cyber incident); ESA Gaia TAP 503s; DataLink ~1 source/min. Fixed with IDIA, ARI and alert light curves. |
| A single-survey confirmation needs a measured false-alarm rate | SkyMapper: 9-12% false confirmations against variable-star nulls (#27-#33). |

## Principle by principle: status and the change it implies

| Principle | Status | Change now |
|---|---|---|
| 1 Unexplored first | Good: fading-alert population unstudied; the south, pre-2020 and M dwarfs are open | Extend to **all ~13,000 stellar alerts**, not just those with fade words |
| 2 Max discovery probability | The alert route works | Spend the next third on throughput there |
| 3 Realistic scale | Good: everything is cached and incremental | Batch, parallel, cache-first verification |
| 4 Learn from others | kb/00-09 | Copy SNAD's reporting (bogus/known/new fractions) and Hedges+2018's random forest ranking |
| 5 Rigour | Good per lead, too slow | Encode the evidence package as code that runs on every lead |
| 6 ML | Not yet used, by design (no labels) | The evidence table gives labels (n instruments confirming); then train a random forest ranker |
| 7 Question assumptions | Fade-word and skew filters drop real events | Light-curve-based selection over all alerts; Gaia17bpp as a positive control |
| 8 Biases/statistics | Per-survey false-alarm rates measured only for SkyMapper | Every survey test runs a time-shifted null window on the same star, so each survey reports its own false-confirmation rate in every batch |
| 9 Curiosity | Red-dwarf grey dimmers found by accident | Make "isolated low-mass star, grey dimming" an explicit search class |
| 10 Automate | **Weakest point** | `src/evidence.py`: one batch job, all instruments, ranked table |
| 11 Timeframe | One third used | No new tracks; scale the one that works |

## What gets built, in order
1. `src/evidence.py`: a batch evidence chain with one common window test for ZTF, SkyMapper, NEOWISE and ATLAS (per-camera reference correction for ATLAS), plus neighbours, SIMBAD, VSX and ADS. Each survey has a null window. Unit-tested on synthetic data and checked against our hand-vetted leads.
2. `src/atlas_batch.py`: submits ATLAS tasks for the whole pool and collects them in the background (the queue takes hours).
3. `src/alert_scan.py`: event features for every stellar alert light curve (~13k), selected by light-curve shape, not by comment words.
4. Then a ranked candidate table, SNAD-style yield fractions, and the random forest ranker once labels exist.
