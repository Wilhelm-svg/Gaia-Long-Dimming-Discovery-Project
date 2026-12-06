# Manual vetting results

Date of queries: 2026-12-06 (~10:00 UTC). Brief: `docs/manual_vetting_brief.md`.

## Service status

| Service | Status |
|---|---|
| AAVSO VSX API (r=30") | OK |
| ASAS-SN V3 cone (r=10") | OK |
| SIMBAD CDS (`simbad.cds.unistra.fr/simbad/sim-coo`, also `sim-tap`) | **FAILED**: HTTP 404 "Page unavailable" for every query |
| SIMBAD Harvard mirror (`simbad.harvard.edu/simbad/sim-coo`) | **FAILED**: read timeout (40 s script, 30 s fetch) for every query |
| VizieR CDS (`vizier.cds.unistra.fr`) | FAILED: HTTP 404. VizieR IUCAA mirror: timeout |
| VizieR Harvard mirror (`vizier.cfa.harvard.edu`) | OK. Used as a substitute for SIMBAD name lookup and catalogue cross-match |
| Web search (sexagesimal string, "Gaia DR3 <id>", 2MASS/TYC/TIC/ASASSN-V names) | OK, but returned 0 hits for every exact-string query on every lead |
| ADS full-text search | Not attempted (needs an API token) |

Because SIMBAD was unreachable, no lead can be confirmed as absent from the literature. "NOT FOUND" below means it was absent from every service that responded. SIMBAD is still unchecked for those leads.

## Summary table

| source_id | names found | known type | catalogues/papers with URLs | verdict |
|---|---|---|---|---|
| 423817344029845632 (J005328.34+564020.9) | 2MASS J00532834+5640209 | none found | VSX: empty. ASAS-SN V3: 0 rows. VizieR: no match in ASAS-SN variables (II/366), ATLAS var (J/AJ/156/241), WISE var (J/ApJS/237/28), ZTF periodic (J/ApJS/249/18), Gaia DR3 vari_classifier/vari_eclipsing (I/358). Web: 0 hits | NOT FOUND (SIMBAD UNREACHABLE) |
| 190305847655407872 (J053221.88+374103.3) | 2MASS J05322188+3741034; ASAS-SN V3 AV3_053221.88+374103.3 (photometry only) | none found in any catalogue | VSX: empty. ASAS-SN V3: light-curve entry only (star_id 1716397), no variable classification. VizieR: no match in II/366, ATLAS, WISE var, ZTF periodic, Gaia DR3 vari_eclipsing/vari_classifier. Web: 0 hits | NOT FOUND (SIMBAD UNREACHABLE) |
| 589144993319723520 (J092429.73+091017.7) | ASAS J092430+0910.3; TYC 820-259-1; 2MASS J09242971+0910180; WISE J092429.7+091017; ASASSN-V J092429.72+091017.8; TIC 312186518 | Eclipsing binary: EC (VSX, ASAS), EW (ASAS-SN, WISE), P = 0.63351 d | VSX OID 89339 [link](https://vsx.aavso.org/index.php?view=detail.top&oid=89339); ASAS ACVS (II/264) P=0.633510 d, Vamp 0.30; ASAS-SN variables (II/366) EW, P=0.6335 d, prob 1.000, Gaia EDR3 id = 589144993319723520; WISE periodic var (Chen+2018, J/ApJS/237/28) EW, P=0.6335095 d. **Not** in Gaia DR3 vari_eclipsing_binary, DR3 NSS (I/357), TESS EB cat. S1-26 (Prsa+2022), ZTF periodic. No paper on third light/triple found | KNOWN |
| 984455913547030656 (J074229.51+532355.5) | WISE J074229.5+532355; TYC 3782-597-1; 2MASS J07422948+5323556; ZTFJ074229.50+532355.6; ASASSN-V J074229.50+532355.6; ATLAS J115.6229+53.3987; TIC 409294809 | Contact binary EW, P = 0.3885378 d, spectral type F5 | VSX OID 631273 [link](https://vsx.aavso.org/index.php?view=detail.top&oid=631273); ZTF periodic (Chen+2020, J/ApJS/249/18) EW; WISE periodic (Chen+2018) EW; ASAS-SN variables (II/366) EW; ATLAS (Heinze+2018) class CBF; Gaia DR3 vari_eclipsing_binary (same source_id, freq 2.57371 d⁻¹); Gaia DR3 NSS EclipsingBinary solution; LAMOST contact-binary catalogue Qian+2020 [RAA 20, 163](https://ui.adsabs.harvard.edu/abs/2020RAA....20..163Q/abstract) (Teff 6333 K, logg 4.15, [Fe/H] −0.37, one LRS RV −48 ± 14.5 km/s). Not in TESS EB cat. S1-26. No paper on third light/triple found | KNOWN |
| 5876039904137191040 (J152639.71-592930.9) | none confirmed. Nearest 2MASS is J15263993-5929288 at 2.73", probably the G=17.2 Gaia neighbour at 2.69" | none found | VSX: empty. ASAS-SN V3: 0 rows. VizieR: no match in II/366, ATLAS, WISE var, Gaia DR3 vari_classifier/vari_eclipsing within 3-10". Web: 0 hits | NOT FOUND (SIMBAD UNREACHABLE) |

## Query URLs used (reproducible)

- VSX: `https://vsx.aavso.org/index.php?view=api.list&ra=<RA>&dec=<DEC>&radius=0.0083&format=json`
- ASAS-SN V3: `https://asassn-v3.ifa.hawaii.edu/v3/stars/cone?ra=<RA>&dec=<DEC>&r=10`
- SIMBAD: `https://simbad.cds.unistra.fr/simbad/sim-coo?Coord=<RA>+<DEC>&Radius=10&Radius.unit=arcsec` (404), and the same path on `simbad.harvard.edu` (timeout)
- VizieR (Harvard mirror): `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=<cat>&-c=<RA>%2B<DEC>&-c.rs=<r>&-out.add=_r`
  Catalogues: I/259 (Tycho-2), II/246 (2MASS), I/358 veb + vclassre (Gaia DR3 variability), I/357 (Gaia DR3 NSS), II/264 (ASAS ACVS), II/366 (ASAS-SN variables), J/AJ/156/241 (ATLAS var), J/ApJS/237/28 (WISE var), J/ApJS/249/18 (ZTF periodic), J/ApJS/258/16 (TESS EBs S1-26), J/other/RAA/20.163 (Qian+2020 LAMOST EWs)
- Raw script output: `scratch/vet_services.py`, `scratch/vet_services_out.txt`

## Notes per lead

**1. 423817344029845632.** The only name found is the 2MASS designation. No variability catalogue lists this star, and ASAS-SN V3 has no light curve within 10" (the star is probably too faint at G≈17.9). No web hits. Novelty cannot be claimed until SIMBAD is checked. The star lies at b = −6.2°, so a YSO or dipper catalogue entry is plausible and SIMBAD would show it.

**2. 190305847655407872.** ASAS-SN V3 has a light curve for this star (4778 g epochs, 933 V epochs), but the ASAS-SN variable catalogue does not classify it as variable. VSX, ZTF, WISE and ATLAS have no entry. It is also absent from Gaia DR3 `vari_eclipsing_binary` and `vari_classifier_result`, so the ECL class and the 95.4 d EB model come from DR4 only. I found no prior report of an eclipse. SIMBAD is still unchecked.

**3. 589144993319723520.** This star is a known eclipsing binary. VSX has listed it since 2005 as ASAS J092430+0910.3 (type EC, P = 0.63351 d, amplitude 0.3 V), and ASAS-SN and WISE list it as EW with the same period. All of these match the lead's period and depth. It has no Gaia DR3 EB or NSS solution and no entry in the TESS EB sectors 1-26 catalogue. Searches for "TYC 820-259-1", "2MASS J09242971+0910180", "TIC 312186518" and "ASASSN-V J092429.72+091017.8" returned no papers. I found no third-light, triple or blend publication. The low RV scatter for its vbroad has not been reported anywhere I could reach. ADS full text and SIMBAD bibliography were not checked.

**4. 984455913547030656.** This star is a known contact binary, listed in at least six catalogues (VSX, ZTF, WISE, ASAS-SN, ATLAS and Gaia DR3 EB plus NSS) and in the LAMOST contact-binary catalogue of Qian et al. 2020. That catalogue has a single LAMOST LRS RV (−48 ± 14.5 km/s), which is not enough to say anything about RV scatter. Searches on its names returned no papers on a third body, triple or blend. The RUWE 3.19 plus low RV scatter signal is not documented anywhere I could reach. ADS and SIMBAD were not checked.

**5. 5876039904137191040.** Nothing is found within 3-10" in VSX, ASAS-SN V3, the ASAS-SN variable catalogue, ATLAS, WISE variables or Gaia DR3 variability. The field is crowded: the 2MASS source 2.7" away probably belongs to the G = 17.2 neighbour, so the 2019 dip may be a blending or scan-angle artefact. Our own cached vetting (`scratch/vet_one.txt`) gives `phot_g_scanangle_sig24` = 5.25. SIMBAD is still unchecked.
