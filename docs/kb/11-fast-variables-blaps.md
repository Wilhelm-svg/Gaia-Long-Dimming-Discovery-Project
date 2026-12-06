# Fast large-amplitude variables and BLAPs (2026-12-07)

Why this file: trial #46 moved the project's first non-dimming photometric channel onto blue large-amplitude
pulsators (BLAPs). This is what we learned before and during it, with sources.

## What BLAPs are
- Hot (Teff ~25-35 kK), subluminous, helium-enriched pulsators; periods ~3-75 min; amplitudes 0.2-0.4 mag
  (I band 0.19-0.36, V 0.22-0.43); sawtooth light curves like fundamental-mode Cepheids. First found by OGLE
  (Pietrukowicz+2017); high-gravity BLAPs found with ZTF (Kupfer+2019).
- Thought to be pre-white dwarfs or hot subdwarfs formed in interacting binaries. Population synthesis
  (Byrne+2021) predicts ~12,000 visible in the Milky Way; ~100 are known (94 SIMBAD objects carry a BLAP
  identifier on 2026-12-07, nearly all OGLE, in the bulge and southern disc).
- Sources: McWhirter & Lam 2022 (MNRAS 511, 4971; arXiv 2201.11862); Pietrukowicz+2024 (arXiv 2404.16089).

## Known traps
- **Halo SX Phe stars mimic BLAPs.** Pietrukowicz+2025 (arXiv 2507.08372) took spectra of four ZTF/Gaia
  "BLAP" candidates with periods 46-56 min: the three at |b| > 30 deg are metal-poor F/A-type SX Phe stars;
  only the low-latitude one has helium lines like a BLAP. "BLAPs are absent in metal-poor environments."
- **Extinction hides the blue colour** in the plane. McWhirter & Lam dereddened with Bayestar 3D dust and
  required (BP-RP)0 < 0.2 and M_G > 0, and removed stars with bright neighbours (50" if < 12 mag, 10" if
  12-15 mag).
- **Gaia short-timescale frequencies alias.** 21 of 62 SIMBAD BLAPs with a DR4 `vari_short_timescale` row
  have a tabulated frequency of 1-25 /d instead of 20-70 /d (BLAP-009: 5.09 against 45.1 /d).
- **The raw short-timescale table is mostly artefacts** at frequency > 25 /d and amplitude > 0.14 mag: ~470k
  sources, a pile-up at 67-68 /d, 40% blended (#46a). Chornay+2026 (arXiv 2612.02893 §3.2) explain why
  noise and scan-angle signals mimic pulsators.

## Tools we have
- DR4 supervised classifier (`gaiadr4.vari_classifier_result`, column `classifier_best_class_name`) has a new
  BLAP class (Chornay+2026 §3.3), plus SDB, WD and ZZLEP classes; it labels 30 of 41 known BLAPs BLAP.
  Literature BLAPs were in its training set, so that is recall on training-like objects, not purity.
- Independent period: ZTF light curves (IRSA API, `deep_vet.ztf_lc`), barycentric times, Lomb-Scargle over
  10-75 min (`src/blap_ztf.py`). ZTF covers Dec > -30 (bulge fields at the southern edge are often empty).
