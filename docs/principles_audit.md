# Prototype vs. our principles (audit, 2026-12-06)

Source: `Gaia Discovery Project.txt` and the steering files (golden rules, Magic Safari principles).

| # | Principle | Status | Gap, and the action taken or planned |
|---|---|---|---|
| 1 | Explore the unexplored first | Partly met | Track A targets a 3-day-old DR4 product that DPAC left open. Track B was not yet placed against prior searches. **Action:** the round-2 novelty map (kb/01) puts track B on giants, dec<-30 and the pre-ZTF window. |
| 2 | Maximise probability of discovery | Partly met | Global outliers are dominated by known rare classes (14/15). **Action:** score within populations; exclude known classes before ranking; prioritise uncatalogued candidates. |
| 3 | Realistic scale | Met | About 30 MB downloaded; indexed per-pixel queries; everything cached with its ADQL text. |
| 4 | Learn from others | Ongoing | Round 2 research done (kb/01). Each new direction gets a literature check first. |
| 5 | Rigour and verification | **Gap** | No candidate has independent light curves yet (DataLink outage). **Action:** ZTF, plus planned ASAS-SN and WISE; DR4 epoch photometry when DataLink recovers; colour diagnostic. |
| 6 | Exploit ML | Met (v0) | kNN + IsoForest on the latent space, pre-registered AUC test passed (0.84). Next: model agreement, per-population scoring, clustering anomalies into families. |
| 7 | Question assumptions | Partly met | We distrust DR4 labels (prob_other analysed and rejected). Next: look at sources where the latent space and the supervised class disagree. |
| 8 | Biases and statistical traps | Partly met | Scan-angle filter, trial log, pre-registered test. **Gaps:** no holdout sample yet; no injection-recovery test for track B; crowded bulge fields not yet cut. **Action:** quality cuts plus a seed-2 holdout. |
| 9 | Curiosity | Met | The AGN-heavy dimming hits are logged; anomalies outside scope are kept. |
| 10 | Remove repetitive work | Met | A reusable fetch -> score -> review pipeline with a cache. |
| 11 | Two-week timeframe | Met | Prototype working on day 1. |
| Golden | Simple, surgical, root cause, verify | Met | Bugs fixed at the root (sampling, string NaN, relative paths); trial log kept. |
