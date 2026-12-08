# Candidate catalogue summary (2026-12-08, updated as channels finish)

**Master table for vetting: `results/master_candidates.csv` (`src/build_catalogue.py`), 16,000 unique new candidates
across 12 channels (incl. the loose-quality AMRF tier B: 4,786 WD + 159 NS); 274 sit in two channels (NS candidates are
a subset of the AMRF lists by design).**
Tier A = passed a population test that could fail (AMRF WD FGK 7,819; AMRF WD M-dwarf 335; AMRF NS 111; triples
2,685 not in DPAC's multiple-orbit tables); tier B/C = per-star checks only. The loose-quality AMRF tier (#78f) is
added only if it passes its own eccentricity and specificity tests (queued).

Every count below is read from the listed file and the trial log entry. "New" means: not in SIMBAD within 2"
(positions moved to J2000), not in the catalogues and papers listed for that channel, and passing the
channel's pre-registered test. None of these is a confirmed discovery; each needs spectroscopy or other
follow-up. Known look-alikes are listed per channel.

| Channel | New candidates | Independent support | Main look-alikes not yet excluded | File | Trials |
|---|---|---|---|---|---|
| WD-mass dark companions, our own M2 > M1 rule (superseded by the AMRF rows above) | **184** (22 also exclude an inner twin pair). **#74 tiers: T1 17 (twin-excluded and M2 > M1 with DPAC m1_upper), T2 111 (M2 > M1 at m1_upper), T3 the rest**. **#77b downgrade: the 184 have the eccentricity distribution of ordinary binaries (median 0.30, 8% circular), not of the 1,159 known Shahaf class-III WD companions (median 0.11, 46% circular); the twin-allowed part is probably dominated by hierarchical triples. Only the twin-excluded tier keeps a WD claim;** M2 > M1 is not robust with an M_G-based M1 (selection favours low DPAC m1), but the candidates sit 0.57 mag fainter than ordinary astrometric binaries at fixed colour (no companion light); lower tier: **23 new** of the 35 FDR-5%-only detections (#64h: 10 in SIMBAD, 2 DR3 class III; ADS 0/23; 1 twin-excluded, 3164984700622135168; ~19 false expected over the whole FDR set, mostly here) | phase-locked RV test, 200k-permutation null with Bonferroni over 2,922; 22 DR3 class-III recovered as a check; second mass from RV agrees (median 1.05); ADS 0/184; GALEX: 1 UV excess (4121262398955539840, a hot WD candidate), 81 no excess (cool WDs), 80 no GALEX | hierarchical triples with unequal inner pairs | `results/wd_dark_final.csv` | #64, #64b-d |
| NS-mass dark companions (1.3-2.2 Msun) | **582** unique (584 minus 2 in arXiv 2608.06453, #71), of which **27** are phase-locked (28 minus 1 in Zhao+2026); the 27 are a subset, not additional. With DPAC m1_upper (#74e): 488/584 and 26/28 keep M2 >= 1.3 and > M1 | Gaia RVs; one star also LAMOST + DESI (published by Zhao+2026) | massive WDs; triples (11 of 17 tested excluded) | `results/dark28.csv`, `results/ns_candidates_new.csv` | #54-#63 |
| Hot subdwarfs, variability classifier | **140** (67 sdB + cool-companion composites) | GALEX UV excess; DR4 ESP-HS Teff; 6 catalogues (re-checked after the mirror fix) | reddened single sdBs (50), WDs | `results/sdb_new_candidates.csv` | #48-#49d |
| Hot subdwarfs, XP spectra (ESP-HS box) | **58** (16 with UV excess); the 59th was Gaia BH10's sdB primary (DPAC DR4 BH table, 2 papers, #71) | 6 catalogues, controls 30/30 | the box purity (0.75) was measured on catalogued stars | `results/sdb_xp.csv` | #65-#65b |
| Wolf-Rayet stars | **8** | two DR4 modules agree; WR catalogue controls 186/193; IR colours | Be stars, PN nuclei, YSOs | `results/wrcat_match.csv` | #51b-d |
| SB1 binaries with Keplerian orbits, no DR3/DR4 orbit | **83** (unique period, chi2_red < 3, e below the grid bound; 25 with M2,min > 0.6 Msun); 6 are in SB9/SBX/LAMOST/APOGEE, so **77** uncatalogued (a weak check: those catalogues match only 6% of our known-binary controls) | DR3-orbit validation 3/4 | triples, RV jitter, aliases (203 of 360 aliased were excluded) | `results/sb1_new.csv` | #44e-i |
| Dark companions from AstroSpectroSB1 orbits (new population, #73/#75/#75b) | **70** (33 twin-excluded; 15 with M2 >= 1.3 Msun); M2 > M1 with DPAC m1_upper by construction | R = DPAC K / photocentre-predicted K is free (#73); DARK rule 0/203 on luminous controls; 25 published compact-companion candidates recovered blind (13 Shahaf+2023 class III) | triples (37 twin-allowed); RVs are part of DPAC's fit, so no independent RV test; **#77b: more eccentric than ordinary binaries (median 0.36, 4% circular), unlike known WD companions: treat as triple-dominated** | `results/asb1_dark_vet.csv` | #73, #75, #75b |
| **WD companions, Shahaf AMRF method on all DR4 orbits, FGK hosts (#78, #78b)** | **7,819 NEW** (no SIMBAD, in no list); 6,992 of them had no DR3 orbit at all, so they cannot be in any DR3-based list | recall 84% of Shahaf class III; 4.1% false class III among DPAC-luminous binaries; eccentricity WD-like (median 0.156, 34% circular vs 0.284 / 13%); 73 of 370 with an independent SB1 solution flagged luminous and removed (#78c) | triples and luminous companions: about 60% WD purity by mixture, so ~4,700 expected real | `results/amrf_dr4_novelty.csv` | #78-#78c |
| **WD companions, AMRF, M-dwarf hosts (#78d, #78e)** | **335 NEW** (315 with no DR3 orbit) | V1 40/40, V3 0/19, eccentricity strongly WD-like (median 0.077, 66% circular vs 0.323) | few: the cleanest population we have | `results/amrf_dr4_mdw_novelty.csv` | #78d, #78e |
| **Neutron-star candidates, El-Badry+2024 selection on DR4 (#83)** | **111 NEW** of 147 (AMRF class III with M2 lower bound > 1.35 Msun) | 17 El-Badry+2024 DR3 NS recovered blind; eccentric like published NS (median 0.38) while the WD-mass class III are circular (0.15) | massive WDs (1.35-1.4) | `results/ns_amrf.csv` | #83 |
| Long-period eclipsers with an independent same-period orbit (#81) | 80 sources (5 with edge-on astrometric orbits, P 31-146 d) | 9/14 astrometric inclinations edge-on vs 19% baseline (p 3e-4) | small n; novelty not yet checked | `results/lpeb_dr4.csv` | #81 |
| Hierarchical triples from DR4 two-solution sources (#79, new in DR4) | **2,829** (1,494 eclipsing inner pair + astrometric outer orbit; 1,347 SB1 inner + astrometric outer); ~2,750 with no catalogued tertiary (MSC 78, papers 4); 469 not in SIMBAD at all | Mardling-Aarseth stable; no scanning-law pile-ups; **population: eclipsing-inner triples have outer orbits near edge-on (43% vs 27% baseline, p 1.6e-29; 48% at P_out < 1000 d), the coplanarity signature of physical compact triples (Tokovinin 2017); SB1-inner control shows no excess as expected** | spurious EB classifications; Kepler/TESS eclipse-timing triple catalogues not yet checked | `results/triples_dr4_vet.csv` | #79, #79b, #79c |
| BLAP | **1** (4124383293997895552) | two-band ZTF period | SX Phe stars | `results/blap_2band.csv` | #46d |
| Dark companions of evolved stars (giants; intermediate-mass giants) | **28 new** (18 giant hosts, M2 1.8-3.0; 10 intermediate-mass giant hosts, M2 2.2-4.0) of 49 that passed; Gaia BH2 and one more DPAC BH recovered as controls | phase-locked RVs + null; single-MS and twin-MS companions excluded astrometrically (control 0/18 false exclusions); DPAC flux ratio < 0.2; 2 recovered from DPAC's BH table | M1 from DPAC isochrones for giants; mass loss | `results/giants_dark_final.csv`, `results/massive_dark_final.csv` | #67, #67b, #68 |
| Fading stars (Gaia alerts and DR4 dimmers) | tier A **26**, B **22**, C 148 (NSC DECam now counted) | 1-3 other instruments per star | YSOs, LPVs, CVs (DR4 classes flagged) | `docs/candidates.md` | #23-#47b |

Channels that gave no new objects (recorded so they are not repeated): VIMs (#45), raw short-timescale search
(#46a), ellipsoidal compact companions (#53), UCD H-alpha flares (#21b, method works, all 6 stars known),
LAMOST second-spectrograph test (#66, 4 of 3,427 testable), "luminous M2 > M1" triples (#64e, check failed).

Novelty checks applied to every list (#71): SIMBAD at J2000, arXiv HTML ids of 155 papers since 2026-06
(control Zhao+2026 recovered), DPAC's DR4 BH table (126 rows). ADS full text: done for the WD lists; running for
the other lists (`results/ads_rest.csv`).

Running: ATLAS for the fading pool (queue-bound), then `atlas2` re-scores it with the #70 stability rule and
rebuilds the tiers.
