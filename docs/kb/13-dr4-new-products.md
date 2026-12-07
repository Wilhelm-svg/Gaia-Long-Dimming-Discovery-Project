# New-in-DR4 bulk products and who is already working on them (checked 2026-12-07)

Sources: S3 listing of `gaia-dr4.eu-1.cdn77-storage.com` (`?list-type=2&prefix=Gaia/gdr4/<Folder>/&delimiter=/`),
`scratch/cdn_sizes.py` (sizes from each product's `_data_file_sizes.txt`), `scratch/schema.py` (parquet schema of
the first file), arXiv API searches (`scratch/arxiv_q.py --file scratch/arxiv_q1.txt`, `arxiv_q2.txt`).

## Variability folder (20 products)
| Product | Size | Files | Rows | DR4 paper on arXiv? | Our read |
|---|---|---|---|---|---|
| VariCompactCompanion | 22 MB | 1,258 | 6,224 | none found | **open: #53** (ellipsoidal, P, t0, photometric min. mass ratio) |
| VariPlanetaryTransit | 4 MB | 585 | (downloading) | yes, 2612.03385 "New transiting planet candidates" | competition high |
| VariMicrolensing | 23 MB | 578 | (downloading) | yes, 2612.04044 (events + lens masses), 2612.06217 (microlensing black holes) | skip: covered |
| VariFlaringStar | 94 MB | 1,770 | (downloading) | 2612.02744 (magnetic activity census) | partly covered |
| VariUnsupervised | 15 GB | 1,788 | | 2612.03624 (neural-network organisation of 100M variables) | covered at population level |
| VariRadVelStatistics | 1.1 GB | 1,788 | | | used via all_source_rvs (#44) |
| VariEclipsingBinary | 0.4 GB | 1,788 | | | not yet used |
| VariAgn, VariYso, VariPmsOscillator, VariLongPeriodVariable, VariCepheid, VariRrlyrae | small | | | DR4 papers on YSOs, PMS oscillators, LPVs, pulsators | covered |

## Non-single_stars folder (15 products)
NssTwoBodyOrbit (2.6 GB), NssMultiplicity (2.2 GB), NssMasses (155 MB), NssMultipleOrbits (115 MB),
NssNonLinearSpectro (51 MB), NssAccelerationAstro, NssResolvedPair, OpticalPair, NssVimFl, supplements.
DR4 papers: SB1 and multiple systems (2612.07386), astrometric binary processing (2612.04623), brown-dwarf
desert (2612.06171), 14 proposed black-hole binaries (2612.06390), blue-straggler orbits (2612.07958).
**Our RV channel must check NssTwoBodyOrbit before calling an SB1 "new".** Done: `data/dr4_nss_orbits.parquet`
(5.9M rows), `data/dr4_nss_astro.parquet` (3.66M astrometric orbits with a, parallax), `data/dr4_nss_masses.parquet`.
DR4 dormant BHs: Gaia Collaboration 2612.04279 (26 systems; criteria M2 > 5 Msun and > 2 M1). Its source_ids are
in the arXiv HTML, so `src/astro_vet.py` extracts them for novelty checks.
DR4 traps: `ref_flux_g` is empty for Orbital/AstroSpectroSB1 solutions (get G from gaia_source); short-period
(85-89 d) high-mass astrometric solutions near the ecliptic poles at significance ~20 look like artefacts.

## Lessons from the DR3 versions (copy what worked, avoid what failed)
- Ellipsoidal compact-companion candidates (Gomel+2023, DR3, 6,306 sources): spectroscopic follow-up of the 14
  best (Nagarajan+2023) gave M2,min <= 0.5 Msun in every case; unequal-mass contact binaries with spots
  explain them. A contact binary can also be mis-classified as ellipsoidal (2405.17772). High-f(M) ellipsoidal
  giants are often stripped-star impostors (Rowan+2024, Gaia FPR RVs). So photometry alone does not find
  compact objects; an RV semi-amplitude is the deciding measurement.
- Gaia's own epoch RVs (FPR for LPVs, DR4 for all bright stars) are enough for a first K measurement
  (Rowan+2024 fitted orbits to FPR RVs alone).
