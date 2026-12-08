# Candidate vetting playbook

An object is called a **lead** when a score flags it. It becomes a **candidate** only when every box below is ticked, and a **discovery claim** needs follow-up beyond this project. Each box maps to a principle.

| # | Check | How | Principle |
|---|---|---|---|
| 1 | Not already catalogued | SIMBAD (typed object), VSX (5", position propagated to J2000), Gaia alerts, DR3 variability; then an ADS/arXiv name and coordinate search | 1 |
| 2 | Not a known Gaia artefact | scan-angle filter (sig24/sig35), spin-harmonic window (11.5-12.5 /d), DR4 known-issues list, duplicate sources, IPD multi-peak or RUWE blend signs, crowding (source density) | 8 |
| 3 | Not a measurement extreme | latent uncertainty below the 90th percentile; enough epochs (>= 40 G, >= 10 RV); flagged by more than one score or feature, not one noisy number | 8 |
| 4 | Seen in independent data | ASAS-SN or ZTF light curve shows the same behaviour; WISE/NEOWISE consistent; Gaia epoch data if DataLink works | 5 |
| 5 | Has a physical explanation we can state | e.g. disk occultation (grey dip), dust (reddened dip), blend (flat RV with large amplitude), binary (RV excess); the alternatives are listed and ruled out | 4, 5 |
| 6 | Survives the trial count | it comes from a logged trial; we note how many objects were searched; the top of a ranked list is re-measured, not trusted (winner's curse) | 8 |
| 7 | Written up honestly | what is known, what is new, what is uncertain; no claim beyond the evidence | 5 |
| 1b | Novelty sources are complete and the checks can fail | Include the last 2-3 weeks of arXiv (source_ids from the HTML, `scratch/_paper_overlap.py`; ADS lags days: Zhao+2026 was missed). Every SIMBAD match moves DR4 J2017.5 positions to J2000 (`sts_channel.simbad` does it since 2026-12-08; without it 5 of 6 nearby UCDs came out "new"). A VizieR "catalogue not found" is an ERROR. Read units from the data, not the label (Shahaf PIII is 0-1, labelled %) | 1, 5 |
| 8 | Cross-instrument times are right | convert external MJDs only with `src/gaia_time.py` (Gaia epoch time = MJD - 55197); a surprising mismatch with another instrument is first checked for a time or unit bug (#58/#60: a 400-d offset produced a false 8-sigma "inconsistency") | 5, 8 |

Expected yield, based on SNAD's ZTF DR3 experience: about 68% of outliers are artefacts, 24% already known, 8% new. A short list of 100 leads should produce a handful of candidates.
