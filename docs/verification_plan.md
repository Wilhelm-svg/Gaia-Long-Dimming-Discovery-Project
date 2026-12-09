# Verification plan and status (started 2026-12-09; no new candidates are searched from here on)

Each claim we may make later is listed with the checks that support it and the checks still open. Trial rows V1-V18
in `docs/trial_log.md` hold the numbers. A claim enters the report only when its open checks are closed.

## Checks every channel must pass (copied from the DR3 compact-object literature and our own failures)
| # | Check | Why (source) |
|---|---|---|
| C1 | Code reads the inputs correctly (duplicate rows, units, epochs, NaN, id dtype) | 13 own-code incidents (lessons_learned; V15c float ids) |
| C2 | Population signature of the claimed class, at fixed confounders | #77b, V2, V5, V7 |
| C3 | Independent evidence per star where possible (RV, UV, spectra) | El-Badry+2026 (2608.06453): ~60% of DR3 astrometric compact candidates confirmed by RVs; spurious orbits and triples are the failures |
| C4 | Artefact screens (scanning-law periods, #54b signature, crowding) | V14 |
| C5 | Novelty: SIMBAD J2000; DPAC archive tables (BH table, k1_a0 WD flag, k2_a0, nss_multiple_orbits); published WD+MS catalogues; ids named in any cached paper | #71, V12, V13b, V16d |
| C6 | Expected purity and look-elsewhere stated | Koen 2026; Bonferroni / FDR |

## Channel status (2026-12-09 evening)
| Channel | C1 | C2 | C3 | C4 | C5 | Status / open items |
|---|---|---|---|---|---|---|
| WD companions, AMRF tier A (host m1 < 0.8), ~8,000 | V1, V4 | V2, V5, V7 (purity 0.64-1.0 by bin) | V11/V11c: 53 bright stars have phase-locked Gaia RVs (orbits real); V15: M-dwarf hosts 59/287 NUV-detected vs 4/287 matched baseline (p 4e-15) | V14 | DPAC WD flag (194 removed), RM+2013/2016/2025 + Ren+2018 WD+MS catalogues (V16d: ~50 tier-A stars are published WD+MS, removed; also an independent confirmation that tier A selects real WD+MS) | Open: Shahaf+2024 / Li+2026 lists for the ~830 NEW stars that have a DR3 orbit (not machine-readable here); Li+2025 XP WD+MS (30k) list not on VizieR |
| WD companions, AMRF tier C (m1 >= 0.8), 4,497 | V1 | **failed V7** | V3: companion light in bright ones | - | as above (3 in RM+2025) | do not claim; report as a negative result of the method |
| NS candidates (#83, #83b), 270 | V1 | **uninformative (V8)** | 6 with DPAC flux ratio ~0 | - | arXiv, BH table, DPAC flag | open: alternatives (tight WD+WD inner pair, El-Badry+2026; massive WD); per-star RVs |
| 28 phase-locked dark companions (+23 new phase-confirmed tier-A WD companions, V11c) | #61 | - | Gaia RVs phase-locked + permutation null; DPAC flux ratio 23/23 dark (V6) | - | SIMBAD, ADS, arXiv (incl. El-Badry+2026), BH table, k1_a0 (0) | open: V17 dossier, GALEX for FGK hosts |
| UV-strong M-dwarf tier A (36 with NUV-G < 4) | V15c (ids fixed) | - | GALEX NUV (19 also FUV) | - | **13 of 36 are in RM+2013/RM+2025 WD+MS catalogues** | remaining ~23 are the strongest new WD+M candidates; WD temperature fit (SED) open |
| Triples (two-solution sources), 2,683 | - | coplanarity (#79c); the same trend is published by DPAC (2612.06171) | 253 with flux ratio, luminous as expected | #79 C1 | MSC, SIMBAD, DPAC multiple orbits, k2_a0 | open: Kepler/TESS eclipse-timing catalogues; claim only "new tertiaries", not a new population result |
| Hot-subdwarf wide orbits, 436 | - | circular (#89b) | - | - | 1 named in El-Badry+2026 (removed); no DR4 sdB-orbit paper found | open: Vos+ orbit compilations |
| Orbits of known WDs, 408 (+12, 8, 3) | - | circular (#88c) | - | #54b flag | papers, BH table; 2 in RM+2013 SDSS WD+MS | open: Nelemans+2026 (DR3, ids checked: 0) |
| Fading stars A/B, 48 | - | - | 1-3 instruments | - | SIMBAD, ADS | **5 have a VSX type (known variables) and 2 are brightenings: must be removed from A/B** |
| Others (sdB 140 + 58, WR 8, SB1 83, LPEB 80 (1 in El-Badry+2026), pulsators 19, giants 28, BLAP 1) | | | | | | to audit one by one |

## Update after V16d-V20b (master table 15,069 unique, from 16,858 at the start of verification)
- Spurious-orbit screen (El-Badry+2026 gof rule) applied to every orbit channel; population results of triples and
  hot-subdwarf orbits survive on screen-passing orbits (V20b).
- WD+MS catalogues checked (V16d): 54 published systems removed.
- Strongest per-star list (V17): 50 new stars whose Gaia RVs follow the astrometric orbit (28 dark28 incl. NS-mass,
  ~22 WD-mass tier A), each with a permutation null; flux ratio where DPAC has one.
- Tier-A stars with a DR3 orbit (350) stay 'novelty unverified' until Shahaf+2024 / Li+2026 tables are obtained.

## Claim ladder after V21-V23c (master table 14,842)
| Level | Meaning | Members now |
|---|---|---|
| L3 per-star confirmed by an independent measurement | new, gof/blend/artefact clean, Gaia RVs phase-locked with permutation null (and DPAC flux ratio ~0 where present) | 50 (dark28 minus Zhao+2026, plus ~22 tier-A WD companions) (V11c, V17) |
| L2 per-star supported by a second instrument | GALEX NUV/FUV excess, not in any WD+MS catalogue | ~23 M-dwarf hosts (V15b, V16d) |
| L1 population-validated, per-star unconfirmed | belongs to a population whose signature passed at fixed confounders | tier A WD companions (~7,600, purity 0.64-1.0 by host-mass bin), triples (~1,790 gof-clean; alignment published by DPAC as a trend), sdB wide orbits (348) |
| L0 candidate only | per-star checks only, or a population test that failed / is uninformative | NS (235: 'compact companion > 1.35-1.5 Msun, NS or WD+WD'), tier C (~4,300: method fails), SB1 orbits, LPEB, fading, sdB variability, pulsators, WR, BLAP |

## Update after V29 (hierarchical-triple gate on every L3 star)
- New L3 requirement: a luminous companion (single MS star or an inner twin MS pair) must be excluded astrometrically
  at alpha - 2 sigma with the full dust column (#57 rule that passed validation; positive controls Gaia BH1, BH2,
  NS1 pass, V29c). The RV-based exclusion is not used (failed #57 validation).
- **L3_FINAL 31 -> 8, all NS/massive dark28**: 5190216502588253568, 3091265538355830144, 3482386700806834304,
  4544483906394740864, 3296421282678681344, 4481997904678998912, 6175206194670145024, 6125227275168177792.
- 6 more pass only with the star's own GSP-Phot extinction (full-column A_G up to 4.4 mag vs 0.1-0.9): L2,
  "triple excluded if the dust is in front of the star as GSP-Phot says".
- **Tier-A WD companions drop out of L3 (0 of 16)**: our M-L + dust model cannot exclude a single MS companion for
  0.6-0.8 Msun hosts; three constraints that would (V29e, V29h, V29i) failed validation on ordinary luminous
  binaries and are not used. These stars keep phase-locked RVs (orbit real) and AMRF tier-A class (population
  purity 0.64-1.0, V7): they move to L2 "orbit confirmed, companion class from AMRF only".

## Running when this was written (2026-12-09 late)
- V24 deep per-star vetting of the 50 L3 stars (`scratch/_v24_l3_deep.py`): D1 done (37 on the MS, 12 brighter than
  the zero-age MS by > 0.5 mag, 1 below); D2 bright-neighbour cones, D3 RV chi2, D4 ADS, D5 DR4 variability running.
  D1 caveat: brighter-than-ZAMS can mean a slightly evolved host as well as companion light; El-Badry+2026 deprioritised
  such sources for the same reason. For these 12 the phase-locked K/K_pred ~ 1 argues against a luminous companion of
  the required mass, but they drop to L2 until D2-D5 are in.
- V22 fading A/B (26 left) against ZTF periodic, ATLAS, Gaia DR3 variability and LPV catalogues (ASAS-SN and the
  Marton+2023 YSO table are not reachable on the mirrors: 'not checked').

## Code and data incidents found during verification
- V6: #78c LUMINOUS exclusions documented as applied but never applied in build_catalogue.py (fixed).
- V12: DPAC's own DR4 WD-companion list lives in an archive table, so the arXiv-id sweep could not see it (fixed).
- V15c: float64 Gaia ids in the UV files (ids rounded; photometry unaffected; fixed). V18 scan: 9 older track files
  (early dimming/latent-space tracks, `dr3_source_id` column) also hold float ids; none feeds the master table.
- V16d: published WD+MS binaries passed our SIMBAD novelty check (SIMBAD does not ingest every catalogue row).
